import asyncio
import sys
import os

sys.path.append(os.getcwd())

from sqlalchemy import text
from src.database.session import get_db_context

async def check_tables():
    print("Checking for agent_knowledge table...")
    try:
        async with get_db_context() as db:
            result = await db.execute(
                text("""
                    SELECT to_regclass('public.agent_knowledge');
                """)
            )
            val = result.scalar()
            print(f"agent_knowledge exists: {val is not None}")
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(check_tables())
