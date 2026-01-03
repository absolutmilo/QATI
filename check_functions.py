import asyncio
import sys
import os

sys.path.append(os.getcwd())

from sqlalchemy import text
from src.database.session import get_db_context

async def check_funcs():
    print("Checking for detect_operation_mode in pg_proc...")
    try:
        async with get_db_context() as db:
            result = await db.execute(
                text("""
                    SELECT proname, proargtypes
                    FROM pg_proc
                    WHERE proname LIKE '%detect_operation_mode%'
                """)
            )
            rows = result.fetchall()
            if not rows:
                print("No function found matching 'detect_operation_mode'.")
            else:
                for row in rows:
                    print(f"Found: {row}")
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(check_funcs())
