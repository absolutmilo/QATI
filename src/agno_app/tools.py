"""
Agno tools that wrap QATI agent functionality.
"""
from typing import Optional
from agno.tools import tool
from src.agent.qati_agent import QATIAgent

# Global agent instance
_agent_instance: Optional[QATIAgent] = None

def get_agent() -> QATIAgent:
    """Get or create the global agent instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = QATIAgent()
    return _agent_instance

@tool
async def process_user_query(query: str, mode: Optional[str] = None) -> dict:
    """
    Process a user query through the QATI cognitive loop.
    
    Args:
        query: The user's question or request
        mode: Optional operation mode (development, support, infrastructure, general)
    
    Returns:
        Dictionary with response, mode, session_id, tokens_saved, kb_used, and latency_ms
    """
    agent = get_agent()
    result = await agent.process_query(query, mode)
    return result

@tool
async def log_user_feedback(
    original_query: str,
    final_prompt: str,
    response: str,
    feedback_type: str,
    feedback_text: Optional[str] = None
) -> dict:
    """
    Log user feedback for a query response.
    
    Args:
        original_query: The original user query
        final_prompt: The final optimized prompt used
        response: The agent's response
        feedback_type: Type of feedback (thumbs_up, thumbs_down, edited, regenerated, accepted)
        feedback_text: Optional text feedback from user
    
    Returns:
        Success status
    """
    agent = get_agent()
    await agent.log_feedback(
        original_query=original_query,
        final_prompt=final_prompt,
        response=response,
        feedback_type=feedback_type,
        feedback_text=feedback_text
    )
    return {"success": True, "message": "Feedback logged successfully"}

@tool
async def get_system_health() -> dict:
    """
    Check the health of QATI subsystems.
    
    Returns:
        Dictionary with database and Ollama health status
    """
    from sqlalchemy import text
    from src.database.session import get_db_context
    from src.core.config import settings
    import httpx
    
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
    
    return {
        "status": overall_status,
        "database": db_status,
        "ollama": ollama_status
    }
