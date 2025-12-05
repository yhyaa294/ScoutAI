# /backend/app/schemas.py
from pydantic import BaseModel, HttpUrl, Field
from typing import Dict, Any, Optional

class ScrapeRequest(BaseModel):
    url: HttpUrl
    instruction: str = Field(..., description="Describe exactly what data you want to extract from the page.")

class ScrapeResponse(BaseModel):
    status: str
    data: Optional[Dict[str, Any]] = None
    raw_ai_response: Optional[str] = None
    error: Optional[str] = None
