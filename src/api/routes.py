from fastapi import APIRouter, HTTPException
from sqlalchemy import text
import httpx

from src.api.schemas import (
    QueryRequest, QueryResponse,
    FeedbackRequest, FeedbackResponse,
    HealthResponse
)
from src.agent.qati_agent import QATIAgent
from src.database.session import get_db_context
from src.core.config import settings

router = APIRouter()

# Global agent instance (in production, use dependency injection)
agent = QATIAgent()

@router.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process a user query through the QATI cognitive loop.
    """
    try:
        result = await agent.process_query(
            user_query=request.query,
            mode=request.mode
        )
        return QueryResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/feedback", response_model=FeedbackResponse)
async def log_feedback(request: FeedbackRequest):
    """
    Log user feedback for a query response.
    """
    try:
        await agent.log_feedback(
            original_query=request.original_query,
            final_prompt=request.final_prompt,
            response=request.response,
            feedback_type=request.feedback_type,
            feedback_text=request.feedback_text
        )
        return FeedbackResponse(
            success=True,
            message="Feedback logged successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Check system health (database and Ollama connectivity).
    """
    db_status = "unknown"
    ollama_status = "unknown"
    
    # Check database
    try:
        async with get_db_context() as db:
            await db.execute(text("SELECT 1"))
            db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
    
    # Check Ollama
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{settings.ollama_base_url}/api/tags", timeout=5.0)
            if response.status_code == 200:
                ollama_status = "healthy"
            else:
                ollama_status = f"unhealthy: status {response.status_code}"
    except Exception as e:
        ollama_status = f"unhealthy: {str(e)}"
    
    overall_status = "healthy" if db_status == "healthy" and ollama_status == "healthy" else "degraded"
    
    return HealthResponse(
        status=overall_status,
        database=db_status,
        ollama=ollama_status
    )
