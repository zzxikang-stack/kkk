from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime

class UserCreate(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: Optional[str]
    created_at: datetime

class MessageCreate(BaseModel):
    content: str
    role: str = "user"
    intent: Optional[str] = None
    entity: Optional[str] = None
    token_count: Optional[int] = 0

class MessageResponse(BaseModel):
    id: int
    content: str
    role: str
    timestamp: datetime
    intent: Optional[str]
    entity: Optional[str]
    token_count: Optional[int]

class ConversationCreate(BaseModel):
    user_id: int

class ConversationResponse(BaseModel):
    id: int
    user_id: int
    status: str
    started_at: datetime
    ended_at: Optional[datetime]
    messages: List[MessageResponse]

class TicketCreate(BaseModel):
    user_id: int
    title: str
    description: str
    category: str
    priority: Optional[str] = "medium"

class TicketResponse(BaseModel):
    id: int
    user_id: int
    title: str
    description: str
    status: str
    priority: str
    category: str
    created_at: datetime
    assigned_to: Optional[int]
    resolved_at: Optional[datetime]

class KnowledgeBaseCreate(BaseModel):
    title: str
    content: str
    category: str
    tags: Optional[str] = None

class KnowledgeBaseResponse(BaseModel):
    id: int
    title: str
    content: str
    category: str
    tags: Optional[str]
    created_at: datetime
    updated_at: datetime

class ChatRequest(BaseModel):
    user_id: int
    content: str
    conversation_id: Optional[int] = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: int
    intent: str
    confidence: float
    action: str
    ticket_id: Optional[int] = None
    emotion_label: Optional[str] = None
    urgency_level: Optional[str] = None
    tokens_consumed: Optional[int] = 0

class AgentPerformanceResponse(BaseModel):
    agent_name: str
    requests_handled: int
    requests_resolved: int
    avg_response_time: Optional[float]
    token_consumption: int
    date: datetime

class SystemMetricsResponse(BaseModel):
    daily_requests: int
    resolution_rate: float
    avg_wait_time: float
    total_tokens: int
    date: datetime

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
