from pydantic import EmailStr, BaseModel, Field
from typing import Optional, Literal
from datetime import datetime
from enum import Enum

class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8)

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    username: Optional[str] = None

class DocumentType(str, Enum):
    INVOICE = "invoice"
    CONTRACT = "contract"
    RECEIPT = "receipt"

class DocumentCreate(BaseModel):
    document_type: DocumentType = Field(..., description="Type of the document")

class DocumentResponse(BaseModel):
    document_id: str
    document_type: DocumentType
    status: str = "pending" # e.g., pending, processing, completed, failed
    submitted_at: datetime
    processed_at: Optional[datetime] = None
    file_size_kb: Optional[float] = None

class DocumentFullResponse(DocumentResponse):
    extracted_data: Optional[dict] = None
    error: Optional[str] = None
