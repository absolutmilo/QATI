"""
QATI Agno Agent - Wraps the QATI cognitive platform as an Agno agent.
"""
from agno.agent import Agent
from agno.models.ollama import Ollama
from agno.os import AgentOS
from src.core.config import settings
from src.agno_app.tools import (
    process_user_query,
    log_user_feedback,
    get_system_health
)

# Create the QATI Agno Agent
qati_agent = Agent(
    name="QATI",
    description="""
    QATI es un sistema de inteligencia artificial agentic, autónomo y evolutivo.
    
    Capacidades:
    - Detección automática de modo de operación (desarrollo, soporte, infraestructura, general)
    - Optimización de prompts con RAG y base de conocimiento vectorial
    - Memoria conversacional persistente
    - Meta-aprendizaje sin reentrenar modelos
    - Logging completo para auditoría y mejora continua
    
    Usa las herramientas disponibles para procesar consultas, registrar feedback y verificar el estado del sistema.
    """,
    model=Ollama(id=settings.ollama_model, host=settings.ollama_base_url),
    tools=[process_user_query, log_user_feedback, get_system_health],
    markdown=True,
)

# Create AgentOS
agent_os = AgentOS(
    agents=[qati_agent],
    name="QATI Platform",
    description="Plataforma Cognitiva QATI con meta-aprendizaje"
)

# Get the FastAPI app
app = agent_os.get_app()

# Add CORS middleware
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import os

static_dir = os.path.join(os.path.dirname(__file__), '../../static')
if os.path.exists(static_dir):
    app.mount("/ui", StaticFiles(directory=static_dir), name="static")

# Force override of the root route by removing existing one and inserting ours at the top
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def serve_ui():
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        with open(index_path, 'r', encoding='utf-8') as f:
            return f.read()
    return HTMLResponse("<h1>QATI UI not found</h1>")

# Re-order routes to put our root first
root_route = app.routes.pop() # Get the one we just added
app.routes.insert(0, root_route)

# Custom chat endpoint
from pydantic import BaseModel

from typing import Optional

class ChatRequest(BaseModel):
    message: str
    mode: Optional[str] = None
    session_id: str = None

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    """Custom chat endpoint that bypasses Agno and uses QATI tools directly"""
    try:
        from src.agno_app.tools import get_agent
        agent = get_agent()
        
        result = await agent.process_query(request.message, request.mode)
        
        return {
            "content": result.get("response", ""),
            "mode": result.get("mode", "general"),
            "tokens_saved": result.get("tokens_saved", 0),
            "kb_used": result.get("kb_used", False),
            "latency_ms": result.get("latency_ms", 0),
            "session_id": result.get("session_id", "")
        }
    except Exception as e:
        return {"error": str(e), "content": f"Error: {str(e)}"}

if __name__ == "__main__":
    # Run AgentOS with playground
    agent_os.serve(
        app="src.agno_app.qati_agno_agent:app",
        reload=True,
        host="0.0.0.0",
        port=7777
    )
