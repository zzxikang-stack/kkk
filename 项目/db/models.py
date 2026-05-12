from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    phone = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    conversations = relationship("Conversation", back_populates="user")
    tickets = relationship("Ticket", back_populates="user")

class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String(20), default="active")
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime)
    
    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation")

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    content = Column(Text, nullable=False)
    role = Column(String(20), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    intent = Column(String(50))
    entity = Column(String(100))
    token_count = Column(Integer, default=0)
    
    conversation = relationship("Conversation", back_populates="messages")

class Ticket(Base):
    __tablename__ = "tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String(200), nullable=False)
    description = Column(Text)
    status = Column(String(20), default="open")
    priority = Column(String(20), default="medium")
    category = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    assigned_to = Column(Integer, ForeignKey("users.id"))
    resolved_at = Column(DateTime)
    
    user = relationship("User", back_populates="tickets", foreign_keys=[user_id])
    assignee = relationship("User", foreign_keys=[assigned_to])

class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(50))
    tags = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AgentPerformance(Base):
    __tablename__ = "agent_performance"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_name = Column(String(50), nullable=False)
    requests_handled = Column(Integer, default=0)
    requests_resolved = Column(Integer, default=0)
    avg_response_time = Column(Float)
    token_consumption = Column(Integer, default=0)
    date = Column(DateTime, default=datetime.utcnow)

class SystemMetrics(Base):
    __tablename__ = "system_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    daily_requests = Column(Integer, default=0)
    resolution_rate = Column(Float, default=0.0)
    avg_wait_time = Column(Float, default=0.0)
    total_tokens = Column(Integer, default=0)
    date = Column(DateTime, default=datetime.utcnow)
