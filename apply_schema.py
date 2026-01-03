import asyncio
import os
import sys
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

# Path to BD0_1
SCHEMA_PATH = os.path.join(os.getcwd(), 'BD0_1')
DB_URL = "postgresql+asyncpg://qati_user:qati_password@localhost:5433/qati_db"

async def apply_schema():
    print(f"Applying schema from {SCHEMA_PATH} to {DB_URL}")
    
    # Create engine
    engine = create_async_engine(DB_URL, echo=True)
    
    try:
        async with engine.begin() as conn:
            # Read schema file
            with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            # Execute
            # We split by 'command' vaguely? No, asyncpg execute can handle scripts if passed correctly.
            # But sqlalchemy `execute` runs one statement.
            # Let's try to pass the whole thing. If it fails, we might need to rely on the driver raw connection.
            
            # For pure script execution, accessing the raw driver connection is better.
            raw_conn = await conn.get_raw_connection()
            # asyncpg connection object
            await raw_conn.driver_connection.execute(sql_content)
            
            print("Schema applied successfully!")
            
    except Exception as e:
        print(f"Error applying schema: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(apply_schema())
