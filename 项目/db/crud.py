from sqlalchemy.orm import Session
from db.models import User, Conversation, Message, Ticket, KnowledgeBase, AgentPerformance, SystemMetrics
from datetime import datetime

def create_user(db: Session, name: str, email: str, phone: str = None):
    user = User(name=name, email=email, phone=phone)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def create_conversation(db: Session, user_id: int):
    conversation = Conversation(user_id=user_id)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation

def get_conversation(db: Session, conversation_id: int):
    return db.query(Conversation).filter(Conversation.id == conversation_id).first()

def create_message(db: Session, conversation_id: int, content: str, role: str, intent: str = None, entity: str = None, token_count: int = 0):
    message = Message(
        conversation_id=conversation_id,
        content=content,
        role=role,
        intent=intent,
        entity=entity,
        token_count=token_count
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message

def get_messages_by_conversation(db: Session, conversation_id: int):
    return db.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.timestamp).all()

def create_ticket(db: Session, user_id: int, title: str, description: str, category: str, priority: str = "medium"):
    ticket = Ticket(
        user_id=user_id,
        title=title,
        description=description,
        category=category,
        priority=priority
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket

def get_ticket(db: Session, ticket_id: int):
    return db.query(Ticket).filter(Ticket.id == ticket_id).first()

def update_ticket_status(db: Session, ticket_id: int, status: str):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if ticket:
        ticket.status = status
        if status == "resolved":
            ticket.resolved_at = datetime.utcnow()
        db.commit()
        db.refresh(ticket)
    return ticket

def create_knowledge_base(db: Session, title: str, content: str, category: str, tags: str = None):
    kb = KnowledgeBase(title=title, content=content, category=category, tags=tags)
    db.add(kb)
    db.commit()
    db.refresh(kb)
    return kb

def get_knowledge_by_category(db: Session, category: str):
    return db.query(KnowledgeBase).filter(KnowledgeBase.category == category).all()

def search_knowledge(db: Session, query: str):
    return db.query(KnowledgeBase).filter(KnowledgeBase.content.contains(query) | KnowledgeBase.title.contains(query)).all()

def update_agent_performance(db: Session, agent_name: str, requests_handled: int = 0, requests_resolved: int = 0, token_consumption: int = 0):
    performance = db.query(AgentPerformance).filter(
        AgentPerformance.agent_name == agent_name,
        AgentPerformance.date >= datetime.utcnow().replace(hour=0, minute=0, second=0)
    ).first()
    
    if performance:
        performance.requests_handled += requests_handled
        performance.requests_resolved += requests_resolved
        performance.token_consumption += token_consumption
    else:
        performance = AgentPerformance(
            agent_name=agent_name,
            requests_handled=requests_handled,
            requests_resolved=requests_resolved,
            token_consumption=token_consumption
        )
        db.add(performance)
    
    db.commit()
    db.refresh(performance)
    return performance

def update_system_metrics(db: Session, daily_requests: int = 0, resolution_rate: float = 0.0, avg_wait_time: float = 0.0, total_tokens: int = 0):
    metrics = db.query(SystemMetrics).filter(
        SystemMetrics.date >= datetime.utcnow().replace(hour=0, minute=0, second=0)
    ).first()
    
    if metrics:
        metrics.daily_requests += daily_requests
        if resolution_rate > 0:
            metrics.resolution_rate = resolution_rate
        if avg_wait_time > 0:
            metrics.avg_wait_time = avg_wait_time
        metrics.total_tokens += total_tokens
    else:
        metrics = SystemMetrics(
            daily_requests=daily_requests,
            resolution_rate=resolution_rate,
            avg_wait_time=avg_wait_time,
            total_tokens=total_tokens
        )
        db.add(metrics)
    
    db.commit()
    db.refresh(metrics)
    return metrics
