#!/usr/bin/env python3
"""
Diagnóstico de conexión a Ollama
"""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

async def test_ollama_connection():
    print("=" * 60)
    print("DIAGNÓSTICO DE CONEXIÓN A OLLAMA")
    print("=" * 60)
    
    # Test 1: Environment variables
    print("\n[1] Variables de entorno:")
    from src.core.config import settings
    print(f"  OLLAMA_BASE_URL: {settings.ollama_base_url}")
    print(f"  OLLAMA_MODEL: {settings.ollama_model}")
    print(f"  EMBEDDING_MODEL: {settings.embedding_model}")
    
    # Test 2: Try with different hosts
    from ollama import AsyncClient
    
    hosts_to_try = [
        "http://127.0.0.1:11434",
        "http://localhost:11434",
        "http://0.0.0.0:11434",
    ]
    
    print("\n[2] Probando conexiones:")
    for host in hosts_to_try:
        try:
            print(f"\n  Probando {host}...")
            client = AsyncClient(host=host)
            
            # Try to list models
            models = await client.list()
            print(f"  ✓ ÉXITO! Modelos disponibles:")
            for model in models.get('models', []):
                print(f"    - {model.get('name', 'unknown')}")
            
            # Try embedding
            print(f"\n  Probando embedding...")
            response = await client.embeddings(
                model="nomic-embed-text",
                prompt="test"
            )
            embedding = response.get("embedding", [])
            print(f"  ✓ Embedding generado: {len(embedding)} dimensiones")
            
            print(f"\n✅ CONEXIÓN EXITOSA CON: {host}")
            return host
            
        except Exception as e:
            print(f"  ✗ Falló: {str(e)}")
    
    print("\n❌ No se pudo conectar a Ollama en ningún host")
    print("\nSugerencias:")
    print("1. Verifica que Ollama esté corriendo: ps aux | grep ollama")
    print("2. Verifica el puerto: netstat -tulpn | grep 11434")
    print("3. Intenta: ollama serve")
    print("4. Verifica que tengas el modelo: ollama list")
    
    return None

if __name__ == "__main__":
    result = asyncio.run(test_ollama_connection())
    if result:
        print(f"\n💡 Usa este host en tu .env: OLLAMA_BASE_URL={result}")
        sys.exit(0)
    else:
        sys.exit(1)
