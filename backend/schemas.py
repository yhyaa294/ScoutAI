from pydantic import BaseModel, HttpUrl, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID
from enum import Enum

class SearchQuery(BaseModel):
    query: str

class JobStatus(str, Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"

class ScrapeJobCreate(BaseModel):
    url: HttpUrl
    prompt: str

class ScrapeJobResponse(BaseModel):
    id: UUID
    url: HttpUrl
    prompt: str
    status: JobStatus
    result_data: Optional[Dict[str, Any]] = None
    created_at: datetime

    # Pydantic v2 configuration
    model_config = ConfigDict(from_attributes=True)

class PaymentRequest(BaseModel):
    user_id: UUID
    amount: int

class PaymentResponse(BaseModel):
    token: str
    redirect_url: str
    order_id: str

