"""
Test script for QATI Agno integration
"""
import asyncio

async def test_agno_agent():
    """Test the Agno agent directly."""
    print("=" * 60)
    print("Testing QATI Agno Agent")
    print("=" * 60)
    
    from src.agno_app.qati_agno_agent import qati_agent
    
    try:
        # Test 1: Simple query via Agno agent
        print("\n[Test 1] Running agent with query")
        response = qati_agent.run("Explica qué es async/await en Python")
        print(f"✓ Agent response received")
        print(f"  Preview: {response.content[:200]}...")
        
        # Test 2: Health check tool
        print("\n[Test 2] Testing health check tool")
        response = qati_agent.run("Check system health")
        print(f"✓ Health check completed")
        print(f"  Response: {response.content[:200]}...")
        
        return True
        
    except Exception as e:
        print(f"✗ Agno agent test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    print("\n🚀 QATI Agno Integration Tests\n")
    
    success = await test_agno_agent()
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    print(f"Agno Agent: {'✓ PASS' if success else '✗ FAIL'}")
    print()
    
    if success:
        print("✅ Agno integration is working!")
        print("\nTo use the Agno playground:")
        print("  PYTHONPATH=. python3 src/agno_app/qati_agno_agent.py")
        print("  Then visit: http://localhost:7777")

if __name__ == "__main__":
    asyncio.run(main())
