from typing import Dict, Any, Optional
from datetime import datetime
import random
import asyncio
import uuid
from services.document_service import documents_db, update_document_status

async def process_document_background(doc_id: str):
    if doc_id not in documents_db:
        return
    
    doc = documents_db[doc_id]
    await asyncio.sleep(random.uniform(5, 15))

    update_document_status(doc_id, "processing", datetime.utcnow())

    await asyncio.sleep(random.uniform(2, 6))

    if random.random() < 0.2:
        update_document_status(
            doc_id,
            "failed",
            datetime.utcnow(),
            error=random.choice([
                "OCR failed - poor image quality",
                "Timout from extraction service",
                "Invalid document format",
            ])
        )
    else:
        fake_data = {
            "total_amount": round(random.uniform(50, 5000), 2),
            "date": (datetime.utcnow().strftime("%Y-%m-%d")),
            "vendor": random.choice([
                "Acme Corp",
                "Globex Inc",
                "Soylent Corp",
                "Initech",
                "Umbrella Corp"
            ]),
            "items": random.randint(1, 15)
        }
        update_document_status(
            doc_id,
            "completed",
            datetime.utcnow(),
            extracted_data=fake_data
        )