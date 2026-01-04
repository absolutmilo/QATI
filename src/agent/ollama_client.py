from typing import List, Optional
from ollama import AsyncClient
from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger('agent')

class OllamaClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or settings.ollama_base_url
        
        # Security/Stability Check: Enforce local Ollama if weird port detected
        if "40831" in self.base_url:
             logger.warning(f"Detected suspicious Ollama port in {self.base_url}. Reverting to defaults.")
             self.base_url = "http://127.0.0.1:11434"

        # Validar si base_url viene vacía
        if not self.base_url:
            self.base_url = "http://127.0.0.1:11434"

        # Use official Ollama client
        self.client = AsyncClient(host=self.base_url)
        logger.info(f"Ollama client initialized with host: {self.base_url}")
    
    async def generate(
        self, 
        prompt: str, 
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """Generate text using Ollama."""
        model = model or settings.ollama_model
        logger.debug(f"Generating with model: {model}")
        
        try:
            response = await self.client.generate(
                model=model,
                prompt=prompt,
                options={
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            )
            return response.get("response", "")
        except Exception as e:
            logger.error(f"Generation failed: {e}", exc_info=True)
            raise
    
    async def embed(self, text: str, model: Optional[str] = None) -> List[float]:
        """Generate embeddings using Ollama."""
        model = model or settings.embedding_model
        logger.debug(f"Generating embedding with model: {model}")
        
        # Custom implementation using httpx to bypass library issues
        import httpx
        
        max_retries = 5
        base_delay = 2.0
        
        for attempt in range(max_retries):
            try:
                # Direct HTTP call to bypass any library/environment interference
                async with httpx.AsyncClient(timeout=60.0) as client:
                    response = await client.post(
                        "http://127.0.0.1:11434/api/embeddings",
                        json={
                            "model": model,
                            "prompt": text,
                            "options": {
                                "num_ctx": 8192 # Ensure sufficient context
                            }
                        }
                    )
                    
                    if response.status_code == 500 and "EOF" in response.text:
                        # Specific handling for the "model swapping crash" scenario
                        logger.warning(f"Ollama EOF error detected (attempt {attempt+1}). Model likely swapping/crashing. Waiting longer...")
                        import asyncio
                        await asyncio.sleep(base_delay * (attempt + 1) * 2) # Wait 4s, 8s, 12s...
                        continue
                        
                    if response.status_code != 200:
                        raise Exception(f"Ollama API error: {response.status_code} - {response.text}")
                        
                    data = response.json()
                    embedding = data.get("embedding", [])
                    if not embedding:
                         raise Exception("Ollama returned empty embedding")
                         
                    logger.debug(f"Embedding generated: {len(embedding)} dimensions")
                    return embedding
                    
            except Exception as e:
                logger.warning(f"Embedding attempt {attempt+1}/{max_retries} failed: {e}")
                if attempt == max_retries - 1:
                    logger.error(f"All embedding attempts failed.", exc_info=True)
                    raise
                
                if attempt == max_retries - 1:
                    logger.error(f"All embedding attempts failed.", exc_info=True)
                    raise Exception("Failed to generate embedding after multiple retries")
                
                import asyncio
                # Exponential backoff
                await asyncio.sleep(base_delay * (2 ** attempt))

        # If we exit the loop via continue (EOF), we must raise
        raise Exception("Failed to generate embedding (Persistent EOF)")

    
    async def close(self):
        """Close the Ollama client."""
        # Official client doesn't need explicit closing
        pass
