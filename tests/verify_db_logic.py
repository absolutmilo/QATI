import asyncio
import sys
from sqlalchemy import text
from src.database.session import get_db_context

async def verify_logic():
    print("Testing DB Connection and Logic...")
    try:
        async with get_db_context() as session:
            # 1. Test basic connection
            result = await session.execute(text("SELECT 1"))
            print(f"Connection Check: {'OK' if result.scalar() == 1 else 'FAIL'}")

            # 2. Test Function: detect_operation_mode
            # Note: We need to use text() for function calls in async session
            result = await session.execute(
                text("SELECT detect_operation_mode('debug code for python function')")
            )
            mode = result.scalar()
            print(f"Mode Detection (Expected 'development'): {mode}")
            if mode != 'development':
                print("FAIL: Mode detection incorrect")
                sys.exit(1)

            # 3. Test Procedure: log_user_feedback (just to see if it runs)
            # Procedures are called with CALL
            # logical: session_id, improvement_id, original_query, final_prompt, response, feedback_type
            import uuid
            sid = uuid.uuid4()
            await session.execute(
                text("""
                    CALL log_user_feedback(
                        :sid, NULL, 'test query', 'test prompt', 'response', 'thumbs_up'
                    )
                """), 
                {"sid": sid}
            )
            await session.commit()
            print("Feedback Logging: OK")

    except Exception as e:
        print(f"Verification Failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(verify_logic())
