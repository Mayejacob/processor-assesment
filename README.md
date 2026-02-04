
# Document Processor (FastAPI)

Lightweight document processing API built with FastAPI. This project demonstrates a small document ingestion and processing pipeline with JWT-based authentication, background processing, and simple in-memory user storage useful for local testing and prototyping.

## Features

- User registration and token issuance (JWT)
- Upload documents (multipart/form-data) with type metadata
- Background processing task for uploaded documents
- Input validation (file type and size limits)

## Quickstart

Prerequisites:

- Python 3.11+ (or compatible)
- Recommended: virtual environment

Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Set environment variables (example `.env`):

```
JWT_SECRET_KEY=your_secret_here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Run the app (development):

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Open the interactive docs at: http://127.0.0.1:8000/docs

## API Endpoints

- POST /auth/register
	- Request body: JSON with `username` (min 3 chars) and `password` (min 8 chars)
	- Returns: JSON with `access_token` and `token_type` (bearer)
	- Example request body:

```json
{
	"username": "alice",
	"password": "s3curePass!"
}
```

- POST /documents
	- Authentication: Bearer token required (use the token returned from `/auth/register`)
	- Request: multipart/form-data with fields:
		- `document_type` (one of `invoice`, `contract`, `receipt`)
		- `file`: file upload (PDF, JPEG, PNG)
	- Validation: allowed content types are `application/pdf`, `image/jpeg`, `image/png`; max file size ~5 MB
	- Returns: `DocumentResponse` (document id, type, status, timestamps, file size)

Example: register and upload (curl):

```bash
# Register (get token)
curl -s -X POST "http://127.0.0.1:8000/auth/register" -H "Content-Type: application/json" \
	-d '{"username":"alice","password":"s3curePass!"}' | jq

# Use the returned access_token as Bearer token for uploads
curl -X POST "http://127.0.0.1:8000/documents" \
	-H "Authorization: Bearer <ACCESS_TOKEN>" \
	-F "document_type=invoice" \
	-F "file=@/path/to/file.pdf"
```

## Project structure

- `main.py` - FastAPI app and route definitions
- `auth.py` - JWT token creation and `get_current_user` dependency
- `models.py` - Pydantic models and enums (UserRegister, Token, Document types/responses)
- `services/` - application logic (user_service, document_service, mock external processing)
- `middleware/` - request/response middleware (e.g., logging)
- `dependencies/` - utilities such as rate limiting
- `requirements.txt` - pinned Python dependencies

## Implementation notes

- Authentication: JWTs are issued by `auth.create_access_token`. The `get_current_user` function uses `OAuth2PasswordBearer` to extract and validate tokens.
- User storage: `services/user_service.py` uses an in-memory dict for users (not persistent). Replace with a real database for production use.
- Document handling: the `/documents` endpoint validates file type and size, creates a document entry via `services.document_service.create_document`, and queues a background task (`services.mock_external.process_document_background`) to simulate processing.

## Development & Testing

- There are no automated tests included in the repository. For local development, unit tests could be added under a `tests/` directory and run with `pytest`.
- If adding persistence, consider using SQLAlchemy or an ORM, and add migrations.

## Next steps / Improvements

- Persist users and documents to a database
- Add proper login endpoint (`/auth/login`) and token refresh
- Add more robust background processing (Celery, RQ) and a task/status endpoint
- Add unit and integration tests for endpoints and services

