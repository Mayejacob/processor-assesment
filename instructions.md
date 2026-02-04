**Assessment 2 – Secure Document Processor API (FastAPI)**

This one raises the difficulty a bit while staying realistic for mid-level backend interviews in 2025–2026.  
It builds on what you already know (FastAPI, Pydantic, background tasks, middleware) but adds:

- JWT-based authentication (instead of simple header)
- File upload handling
- External API simulation (mock third-party service call)
- Pagination with offset + limit
- Rate limiting (basic)
- Better error handling & structured logging

**Time goal**: 90–120 minutes  
**Goal**: Build a small API for uploading documents, processing them asynchronously, authenticating users via JWT, and retrieving paginated results.

**Technologies you must use**  
- Python 3.10+  
- FastAPI  
- Pydantic v2  
- Uvicorn  
- `python-jose[cryptography]` for JWT  
- `passlib[bcrypt]` for password hashing (even if we don't store real users)  
- `slowapi` for rate limiting (or implement a simple one yourself)  
- Built-in `asyncio`, `uuid`, `logging`, `datetime`  
- In-memory storage only (dicts)

### Project Requirements – 5 main features

1. **User Authentication (JWT)**  
   - POST /auth/register  
     Body: `{"username": str (min 3 chars), "password": str (min 8 chars)}`  
     → Create a "user" in memory, hash password (bcrypt), return JWT token (expires in 30 min)  
   - POST /auth/login  
     Body: same as register  
     → Validate credentials, return JWT if correct  
   - All protected endpoints require `Authorization: Bearer <token>` header  
   - Use `OAuth2PasswordBearer` from FastAPI

2. **POST /documents – Upload & Process Document** (protected)  
   - Accept file upload (`UploadFile`) + form field `document_type: "invoice" | "contract" | "receipt"`  
   - Validate: file must be PDF or image (jpg/png), max 5MB  
   - Generate UUID for document  
   - Immediately return 202 Accepted + document_id  
   - Start background task:  
     - "Process" for 5–15 seconds (sleep)  
     - Call a mock external API (just a function that returns fake extraction result)  
     - Store result or error  
   - Response:  
     ```json
     {"document_id": "uuid", "status": "processing", "submitted_at": "ISO"}
     ```

3. **Background processing simulation**  
   - After upload: sleep random 5–15s  
   - Then "extract" fake data (e.g. total_amount, date, vendor)  
   - 20% chance of "extraction_failed"  
   - Update status: pending → processing → completed / failed  
   - Store in memory: document metadata + extracted data or error

4. **GET /documents** – Paginated list (protected)  
   - Query params:  
     - `offset`: int ≥0 (default 0)  
     - `limit`: int 5–50 (default 10)  
     - `status`: optional filter ("pending", "processing", "completed", "failed")  
     - `document_type`: optional filter  
   - Return newest first  
   - Response:  
     ```json
     {
       "documents": [ {id, type, status, submitted_at, processed_at?, size_kb} ],
       "total": 42,
       "offset": 0,
       "limit": 10
     }
     ```

5. **GET /documents/{document_id}** – Detail view (protected)  
   - Return full info including extracted data if completed  
   - 404 if not found or not owned by user (simple ownership check via user_id in JWT)

6. **Global middleware / dependencies**  
   - Logging: every request → `[INFO] 2026-02-04 01:15 | POST /documents | user:maye | 201 | 120ms`  
   - Rate limiting: max 10 requests / minute per IP (use `slowapi` or simple dict-based)  
   - Auth dependency: protect /documents* endpoints

### Bonus (try if time allows)
- Add simple ownership: each document belongs to the user who uploaded it (store `user_id` from JWT)
- Mock external service with configurable delay/failure rate
- Add OpenAPI security scheme for JWT in docs

### Project structure recommendation

```
document-processor/
├── main.py
├── models.py               # Pydantic models: User, Token, DocumentCreate, DocumentResponse...
├── schemas.py              # or combine with models
├── auth.py                 # JWT utils, oauth2_scheme, get_current_user dependency
├── services/
│   ├── document_service.py # business logic, in-memory storage
│   └── mock_external.py    # fake extraction function
├── middleware/
│   └── logging_middleware.py
├── dependencies/
│   └── rate_limit.py       # if implementing custom rate limit
├── .env                    # JWT_SECRET_KEY=super-secret-2026
└── requirements.txt
```

### Install commands

```bash
pip install fastapi uvicorn pydantic python-jose[cryptography] passlib[bcrypt] python-multipart slowapi python-dotenv
```

