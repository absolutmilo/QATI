import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.agent.ollama_client import OllamaClient
from src.agent.embeddings import EmbeddingService
from src.database.session import get_db_context
from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger('agent')

class QATIAgent:
    """
    Core QATI Agent implementing the cognitive loop:
    1. Detect operation mode
    2. Generate embedding
    3. Improve prompt (RAG + optimization)
    4. Generate response
    5. Log reasoning
    """
    
    def __init__(self):
        self.ollama = OllamaClient()
        self.embeddings = EmbeddingService(self.ollama)
        self.session_id = uuid.uuid4()
    
    async def process_query(
        self, 
        user_query: str,
        mode: Optional[str] = None
    ) -> Dict[str, Any]:
        """Process a user query through the full cognitive loop."""
        logger.info(f"Processing query: {user_query[:100]}...")
        start_time = datetime.utcnow()
        
        async with get_db_context() as db:
            # Step 1: Detect mode if not provided
            if not mode:
                logger.debug("Detecting operation mode...")
                result = await db.execute(
                    text("SELECT detect_operation_mode(CAST(:query AS TEXT))"),
                    {"query": user_query}
                )
                mode = result.scalar()
                logger.info(f"Mode detected: {mode}")
            
            # Step 2: Generate embedding
            logger.debug("Generating query embedding...")
            try:
                embedding = await self.embeddings.generate_embedding(user_query)
                logger.debug(f"Embedding generated: {len(embedding)} dimensions")
            except Exception as e:
                logger.error(f"Embedding generation failed: {e}", exc_info=True)
                raise
            
            # Step 3: Improve prompt using DB intelligence
            # Convert embedding to pgvector format
            embedding_str = "[" + ",".join(map(str, embedding)) + "]"
            
            # Use direct SQL with standard CAST to avoid parameter binding issues
            result = await db.execute(
                text("""
                    SELECT * FROM improve_prompt(
                        CAST(:original_prompt AS TEXT),
                        CAST(:mode AS TEXT),
                        CAST('{}' AS JSONB),
                        TRUE,
                        1500,
                        CAST(:embedding_vec AS VECTOR)
                    )
                """),
                {
                    "original_prompt": user_query,
                    "mode": mode,
                    "embedding_vec": embedding_str
                }
            )
            
            improvement = result.fetchone()
            improved_prompt = improvement[0] if improvement else user_query
            mode_used = improvement[1] if improvement else mode
            tokens_saved = improvement[6] if improvement else 0
            kb_used = improvement[7] if improvement else False
            
            # Step 4: Generate response using Ollama
            # Get temperature from operation_modes table
            temp_result = await db.execute(
                text("SELECT temperature FROM operation_modes WHERE mode_name = :mode"),
                {"mode": mode_used}
            )
            temperature = temp_result.scalar() or 0.7
            
            response = await self.ollama.generate(
                prompt=improved_prompt,
                temperature=temperature
            )
            
            # Step 5: Log reasoning
            latency_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            import json
            await db.execute(
                text("""
                    INSERT INTO reasoning_logs (
                        session_id, user_query, agent_thoughts, used_internal_kb,
                        api_used, tokens_saved, tokens_used, outcome, confidence, latency_ms
                    ) VALUES (
                        :session_id, :user_query, :agent_thoughts, :used_kb,
                        :api_used, :tokens_saved, :tokens_used, CAST(:outcome AS JSONB), :confidence, :latency_ms
                    )
                """),
                {
                    "session_id": self.session_id,
                    "user_query": user_query,
                    "agent_thoughts": f"Mode: {mode_used}, KB Used: {kb_used}",
                    "used_kb": kb_used,
                    "api_used": "ollama",
                    "tokens_saved": tokens_saved,
                    "tokens_used": len(improved_prompt.split()),  # Rough estimate
                    "outcome": json.dumps({"response_length": len(response)}),
                    "confidence": 0.8,  # TODO: Implement confidence scoring
                    "latency_ms": latency_ms
                }
            )
            await db.commit()
            
            # Step 6: Store conversation in memory
            await db.execute(
                text("""
                    INSERT INTO conversation_memory (
                        session_id, user_id, role, message, embedding
                    ) VALUES (
                        :session_id, NULL, 'user', :message, CAST(:embedding AS VECTOR)
                    )
                """),
                {
                    "session_id": self.session_id,
                    "message": user_query,
                    "embedding": embedding_str
                }
            )
            
            # Give Ollama a moment to breathe/unload the generation model
            import asyncio
            await asyncio.sleep(2.0)
            
            response_embedding_str = None
            try:
                response_embedding = await self.embeddings.generate_embedding(response)
                response_embedding_str = "[" + ",".join(map(str, response_embedding)) + "]"
            except Exception as e:
                logger.error(f"Failed to generate response embedding: {e}. Saving conversation without embedding.")
                # Fallback: Use NULL or empty vector if DB allows, or a zero vector if strictly required.
                # Assuming schema allows NULL or we can skip. Let's try passing None which becomes NULL in SQL.
                response_embedding_str = None 

            await db.execute(
                text("""
                    INSERT INTO conversation_memory (
                        session_id, user_id, role, message, embedding
                    ) VALUES (
                        :session_id, NULL, 'agent', :message, CAST(:embedding AS VECTOR)
                    )
                """),
                {
                    "session_id": self.session_id,
                    "message": response,
                    "embedding": response_embedding_str
                }
            )
            await db.commit()
        
        return {
            "response": response,
            "mode": mode_used,
            "session_id": str(self.session_id),
            "tokens_saved": tokens_saved,
            "kb_used": kb_used,
            "latency_ms": latency_ms
        }
    
    async def log_feedback(
        self,
        original_query: str,
        final_prompt: str,
        response: str,
        feedback_type: str,
        feedback_text: Optional[str] = None
    ):
        """Log user feedback to the database."""
        async with get_db_context() as db:
            await db.execute(
                text("""
                    CALL log_user_feedback(
                        :session_id, NULL, :original_query, :final_prompt,
                        :response, :feedback_type, NULL, :feedback_text, NULL, NULL
                    )
                """),
                {
                    "session_id": self.session_id,
                    "original_query": original_query,
                    "final_prompt": final_prompt,
                    "response": response,
                    "feedback_type": feedback_type,
                    "feedback_text": feedback_text
                }
            )
            await db.commit()
    
    async def close(self):
        """Cleanup resources."""
        await self.ollama.close()
