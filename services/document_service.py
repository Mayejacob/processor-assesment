from typing import Dict, Optional
from datetime import datetime
import uuid
import random
import asyncio

documents_db: Dict[str, Dict] = {}

def create_document(document_type: str, file_size_bytes: int, user_username: str) -> str:
    doc_id = str(uuid.uuid4())
    now = datetime.utcnow()
    documents_db[doc_id] = {
        "document_id": doc_id,
        "document_type": document_type,
        "status": "pending",
        "submitted_at": now,
        "processed_at": None,
        "file_size_kb": round(file_size_bytes / 1024, 2),
        "user_username": user_username,
        "extracted_data": None,
        "error": None
    }
    return doc_id

def get_document(doc_id: str) -> Optional[dict]:
    return documents_db.get(doc_id)

def update_document_status(doc_id: str, status: str, processed_at: Optional[datetime] = None, extracted_data=None, error=None):
    if doc_id in documents_db:
        doc = documents_db[doc_id]
        doc["status"] = status
        if processed_at:
            doc["processed_at"] = processed_at
        if extracted_data is not None:
            doc["extracted_data"] = extracted_data
        if error is not None:
            doc["error"] = error