import asyncio
import sys
import os

sys.path.append(os.getcwd())

from src.agent.ollama_client import OllamaClient
from src.core.config import settings

async def diagnose():
    print(f"Settings Base URL: {settings.ollama_base_url}")
    client = OllamaClient()
    print(f"Client Host: {client.base_url}")
    
    try:
        print("Attempting embedding...")
        emb = await client.embed("hello world")
        print(f"Success! Embedding len: {len(emb)}")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(diagnose())
