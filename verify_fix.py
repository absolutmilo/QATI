import asyncio
import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

from sqlalchemy import text
from src.database.session import get_db_context

async def verify():
    print("Verifying fix for detect_operation_mode...")
    try:
        async with get_db_context() as db:
            user_query = "hola, estas?"
            
            # This follows the fix I applied in qati_agent.py
            print(f"Executing query with input: '{user_query}'")
            result = await db.execute(
                text("SELECT detect_operation_mode(CAST(:query AS TEXT))"),
                {"query": user_query}
            )
            mode = result.scalar()
            print(f"Success! Detected mode: {mode}")
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(verify())
