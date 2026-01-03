import asyncio
from src.agent.ollama_client import OllamaClient

async def main():
    client = OllamaClient()
    emb = await client.embed("test")
    print(f"Dimension: {len(emb)}")
    await client.close()

if __name__ == "__main__":
    asyncio.run(main())
