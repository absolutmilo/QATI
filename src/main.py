from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import router
from src.core.config import settings

app = FastAPI(
    title="QATI Cognitive Platform",
    version="0.1.0",
    description="Agentic AI platform with meta-learning and embedded intelligence"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 👇 AQUÍ, una sola vez, y antes de correr
app.include_router(router, prefix="/api/v1", tags=["QATI"])

@app.get("/")
def read_root():
    return {
        "message": "Welcome to QATI Cognitive Platform",
        "version": "0.1.0",
        "docs": "/docs"
    }

