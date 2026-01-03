"""
Test script for QATI Agent and API
"""
import asyncio
import sys

async def test_agent():
    """Test the agent directly (without API)."""
    print("=" * 60)
    print("Testing QATI Agent Core")
    print("=" * 60)
    
    from src.agent.qati_agent import QATIAgent
    
    agent = QATIAgent()
    
    try:
        # Test 1: Simple query
        print("\n[Test 1] Processing query: 'debug my python function'")
        result = await agent.process_query("debug my python function")
        print(f"✓ Mode detected: {result['mode']}")
        print(f"✓ KB used: {result['kb_used']}")
        print(f"✓ Tokens saved: {result['tokens_saved']}")
        print(f"✓ Latency: {result['latency_ms']}ms")
        print(f"✓ Response preview: {result['response'][:100]}...")
        
        # Test 2: Feedback logging
        print("\n[Test 2] Logging feedback")
        await agent.log_feedback(
            original_query="debug my python function",
            final_prompt="test prompt",
            response=result['response'],
            feedback_type="thumbs_up",
            feedback_text="Great response!"
        )
        print("✓ Feedback logged successfully")
        
    except Exception as e:
        print(f"✗ Agent test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        await agent.close()
    
    return True

async def test_api():
    """Test the API endpoints."""
    print("\n" + "=" * 60)
    print("Testing QATI API Endpoints")
    print("=" * 60)
    
    import httpx
    
    base_url = "http://localhost:8000/api/v1"
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Test health endpoint
            print("\n[Test 1] Health check")
            response = await client.get(f"{base_url}/health")
            if response.status_code == 200:
                health = response.json()
                print(f"✓ Status: {health['status']}")
                print(f"✓ Database: {health['database']}")
                print(f"✓ Ollama: {health['ollama']}")
            else:
                print(f"✗ Health check failed: {response.status_code}")
                return False
            
            # Test query endpoint
            print("\n[Test 2] Query endpoint")
            response = await client.post(
                f"{base_url}/query",
                json={"query": "explain async programming in python"}
            )
            if response.status_code == 200:
                result = response.json()
                print(f"✓ Mode: {result['mode']}")
                print(f"✓ Session ID: {result['session_id']}")
                print(f"✓ Response received ({len(result['response'])} chars)")
            else:
                print(f"✗ Query failed: {response.status_code} - {response.text}")
                return False
            
    except httpx.ConnectError:
        print("✗ Could not connect to API. Is the server running?")
        print("  Start it with: PYTHONPATH=. python3 src/main.py")
        return False
    except Exception as e:
        print(f"✗ API test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

async def main():
    print("\n🚀 QATI System Tests\n")
    
    # Test agent core
    agent_ok = await test_agent()
    
    # Test API (only if agent works)
    if agent_ok:
        api_ok = await test_api()
    else:
        api_ok = False
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    print(f"Agent Core: {'✓ PASS' if agent_ok else '✗ FAIL'}")
    print(f"API Layer:  {'✓ PASS' if api_ok else '✗ FAIL (or not running)'}")
    print()
    
    if not agent_ok:
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
