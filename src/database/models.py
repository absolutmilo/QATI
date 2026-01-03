import uuid
from datetime import datetime
from typing import Optional, List, Any
from sqlalchemy import Column, Integer, String, Text, Boolean, Float, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import relationship, Mapped, mapped_column
from pgvector.sqlalchemy import Vector
from src.database.session import Base
from sqlalchemy import text

# EXTENSIONS (Not managed by ORM directly, but assumed present)

class AgentKnowledge(Base):
    __tablename__ = "agent_knowledge"
    
    id = Column(Integer, primary_key=True, index=True)
    content_hash = Column(Text, unique=True)
    content = Column(Text)
    summary = Column(Text)
    embedding = Column(Vector(1536))
    metadata_ = Column("metadata", JSONB, default={})
    confidence = Column(Float, default=0.5)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ConversationMemory(Base):
    __tablename__ = "conversation_memory"
    
    id = Column(Integer, primary_key=True)
    session_id = Column(UUID(as_uuid=True), default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True))
    role = Column(Text) # 'user', 'agent', 'tool', 'system'
    message = Column(Text)
    embedding = Column(Vector(1536))
    metadata_ = Column("metadata", JSONB, default={})
    similarity_threshold = Column(Float, default=0.75)
    created_at = Column(DateTime, default=datetime.utcnow)

class ReasoningLog(Base):
    __tablename__ = "reasoning_logs"
    
    id = Column(Integer, primary_key=True)
    session_id = Column(UUID(as_uuid=True))
    user_query = Column(Text)
    agent_thoughts = Column(Text)
    used_internal_kb = Column(Boolean, default=False)
    api_used = Column(Text)
    tokens_saved = Column(Integer, default=0)
    tokens_used = Column(Integer, default=0)
    outcome = Column(JSONB)
    confidence = Column(Float, default=0.0)
    latency_ms = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    evaluation = relationship("AgentEvaluation", uselist=False, back_populates="log")

class AgentTool(Base):
    __tablename__ = "agent_tools"
    
    id = Column(Integer, primary_key=True)
    tool_name = Column(Text, unique=True, nullable=False)
    description = Column(Text)
    params_schema = Column(JSONB)
    cost_per_token = Column(Float, default=0.0)
    usage_count = Column(Integer, default=0)
    last_used = Column(DateTime)
    enabled = Column(Boolean, default=True)

class AgentEvaluation(Base):
    __tablename__ = "agent_evaluations"
    
    id = Column(Integer, primary_key=True)
    log_id = Column(Integer, ForeignKey("reasoning_logs.id", ondelete="CASCADE"))
    task_success = Column(Boolean)
    hallucination_score = Column(Float)
    tool_accuracy = Column(Float)
    feedback_text = Column(Text)
    improvement_prompt = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    log = relationship("ReasoningLog", back_populates="evaluation")

class PerformanceMetrics(Base):
    __tablename__ = "performance_metrics"
    
    id = Column(Integer, primary_key=True)
    period = Column(Text, unique=True)
    total_queries = Column(Integer, default=0)
    api_calls = Column(Integer, default=0)
    tokens_saved = Column(Integer, default=0) # Using Integer to map BIGINT is fine in python, usually
    avg_confidence = Column(Float, default=0.0)
    avg_latency_ms = Column(Integer, default=0)
    updated_at = Column(DateTime, default=datetime.utcnow)

class OperationMode(Base):
    __tablename__ = "operation_modes"
    
    id = Column(Integer, primary_key=True)
    mode_name = Column(Text, unique=True, nullable=False)
    display_name = Column(Text, nullable=False)
    description = Column(Text)
    system_prompt = Column(Text, nullable=False)
    optimization_rules = Column(JSONB, default={})
    temperature = Column(Float, default=0.7)
    max_tokens = Column(Integer, default=2000)
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

class PromptTemplate(Base):
    __tablename__ = "prompt_templates"
    
    id = Column(Integer, primary_key=True)
    mode_id = Column(Integer, ForeignKey("operation_modes.id", ondelete="CASCADE"))
    template_name = Column(Text, nullable=False)
    intent_pattern = Column(Text)
    template_structure = Column(Text, nullable=False)
    variables = Column(JSONB, default=[])
    priority = Column(Integer, default=0)
    usage_count = Column(Integer, default=0)
    avg_success_rate = Column(Float, default=0.0)
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class PromptImprovement(Base):
    __tablename__ = "prompt_improvements"
    
    id = Column(Integer, primary_key=True)
    session_id = Column(UUID(as_uuid=True), nullable=False)
    original_prompt = Column(Text, nullable=False)
    improved_prompt = Column(Text, nullable=False)
    mode_used = Column(Text, ForeignKey("operation_modes.mode_name"))
    template_id = Column(Integer, ForeignKey("prompt_templates.id"))
    improvements_applied = Column(JSONB, default=[])
    tokens_original = Column(Integer)
    tokens_improved = Column(Integer)
    confidence_before = Column(Float)
    confidence_after = Column(Float)
    success = Column(Boolean)
    feedback_score = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

class SystemPromptVersion(Base):
    __tablename__ = "system_prompt_versions"
    
    id = Column(Integer, primary_key=True)
    mode_name = Column(Text, ForeignKey("operation_modes.mode_name"))
    version = Column(Integer, nullable=False)
    prompt_text = Column(Text, nullable=False)
    improvements_summary = Column(Text)
    derived_from_analysis = Column(JSONB)
    queries_tested = Column(Integer, default=0)
    success_rate = Column(Float, default=0.0)
    avg_feedback_score = Column(Float, default=0.0)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    activated_at = Column(DateTime)
    deactivated_at = Column(DateTime)
