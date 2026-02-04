from fastapi import BackgroundTasks, FastAPI, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.security import OAuth2PasswordBearer
from datetime import datetime, timedelta
from models import UserRegister, UserLogin, Token
from services.user_service import create_user, authenticate_user
from auth import create_access_token
from auth import get_current_user
from services.document_service import create_document
from services.mock_external import process_document_background
from models import DocumentResponse, DocumentType

app = FastAPI(title="document processor API")

@app.post("/auth/register", status_code=status.HTTP_201_CREATED)
async def register(user: UserRegister):
    if not create_user(user.username, user.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=30)
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/documents", response_model=DocumentResponse, status_code=202)
async def upload_document(
    document_type: DocumentType = Form(...),
    file: UploadFile = File(...),
    current_user: str = Depends(get_current_user)
):
    allowed_types = {"application/pdf", "image/jpeg", "image/png"}
    if file.content_type not in allowed_types:
        raise HTTPException(400, detail="Invalid file type. Only PDF, JPEG, PNG allowed.")
    
    file_size = file.size or 0
    if file_size > 5 * 1024 * 1024: # 5MB limit
        raise HTTPException(400, detail="File size exceeds 5MB limit.")
    
    doc_id = create_document(
        document_type=document_type.value,
        file_size_bytes=file_size,
        user_username=current_user.username
    )

    background_tasks.add_task(process_document_background, doc_id)

    return {
        "document_id": doc_id,
        "document_type": document_type,
        "status": "pending",
        "submitted_at": datetime.utcnow(),
        "file_size_kb": round(file_size / 1024, 2)
    }