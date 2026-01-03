from typing import List, Optional
from src.agent.ollama_client import OllamaClient
from src.core.config import settings

class EmbeddingService:
    def __init__(self, ollama_client: Optional[OllamaClient] = None):
        self.ollama = ollama_client or OllamaClient()
    
    async def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text (returns native dimensions from model)."""
        embedding = await self.ollama.embed(text)
        return embedding

