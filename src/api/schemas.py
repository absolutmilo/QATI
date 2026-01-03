from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID

class QueryRequest(BaseModel):
    query: str = Field(..., description="User query text")
    mode: Optional[str] = Field(None, description="Operation mode (development, support, infrastructure, general)")

class QueryResponse(BaseModel):
    response: str
    mode: str
    session_id: str
    tokens_saved: int
    kb_used: bool
    latency_ms: int

class FeedbackRequest(BaseModel):
    session_id: str
    original_query: str
    final_prompt: str
    response: str
    feedback_type: str = Field(..., description="thumbs_up, thumbs_down, edited, regenerated, accepted")
    feedback_text: Optional[str] = None

class FeedbackResponse(BaseModel):
    success: bool
    message: str

class HealthResponse(BaseModel):
    status: str
    database: str
    ollama: str
