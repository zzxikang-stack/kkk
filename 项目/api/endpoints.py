from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from db.database import get_db
from db.crud import (
    create_user, get_user_by_email, get_user_by_id,
    create_conversation, get_conversation,
    create_message, get_messages_by_conversation,
    create_ticket, get_ticket, update_ticket_status,
    create_knowledge_base, search_knowledge,
    update_agent_performance, update_system_metrics
)
from api.schemas import (
    UserCreate, UserResponse,
    MessageCreate, MessageResponse,
    ConversationCreate, ConversationResponse,
    TicketCreate, TicketResponse,
    KnowledgeBaseCreate, KnowledgeBaseResponse,
    ChatRequest, ChatResponse,
    AgentPerformanceResponse,
    SystemMetricsResponse,
    ErrorResponse
)
from agents.routing_agent import RoutingAgent
from agents.knowledge_agent import KnowledgeAgent
from agents.dialogue_agent import DialogueAgent
from agents.ticket_agent import TicketAgent
from agents.emotion_agent import EmotionAgent

router = APIRouter()
routing_agent = RoutingAgent()

@router.post("/users/", response_model=UserResponse, tags=["users"])
async def create_user_endpoint(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = get_user_by_email(db, email=user.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return create_user(db=db, name=user.name, email=user.email, phone=user.phone)

@router.get("/users/{user_id}", response_model=UserResponse, tags=["users"])
async def get_user_endpoint(user_id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/conversations/", response_model=ConversationResponse, tags=["conversations"])
async def create_conversation_endpoint(conversation: ConversationCreate, db: Session = Depends(get_db)):
    return create_conversation(db=db, user_id=conversation.user_id)

@router.get("/conversations/{conversation_id}", response_model=ConversationResponse, tags=["conversations"])
async def get_conversation_endpoint(conversation_id: int, db: Session = Depends(get_db)):
    conversation = get_conversation(db, conversation_id=conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    messages = get_messages_by_conversation(db, conversation_id=conversation_id)
    message_responses = [
        MessageResponse(
            id=m.id,
            content=m.content,
            role=m.role,
            timestamp=m.timestamp,
            intent=m.intent,
            entity=m.entity,
            token_count=m.token_count
        ) for m in messages
    ]
    
    return ConversationResponse(
        id=conversation.id,
        user_id=conversation.user_id,
        status=conversation.status,
        started_at=conversation.started_at,
        ended_at=conversation.ended_at,
        messages=message_responses
    )

@router.post("/tickets/", response_model=TicketResponse, tags=["tickets"])
async def create_ticket_endpoint(ticket: TicketCreate, db: Session = Depends(get_db)):
    return create_ticket(
        db=db,
        user_id=ticket.user_id,
        title=ticket.title,
        description=ticket.description,
        category=ticket.category,
        priority=ticket.priority
    )

@router.get("/tickets/{ticket_id}", response_model=TicketResponse, tags=["tickets"])
async def get_ticket_endpoint(ticket_id: int, db: Session = Depends(get_db)):
    ticket = get_ticket(db, ticket_id=ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

@router.put("/tickets/{ticket_id}/status", response_model=TicketResponse, tags=["tickets"])
async def update_ticket_status_endpoint(ticket_id: int, status: str, db: Session = Depends(get_db)):
    ticket = update_ticket_status(db, ticket_id=ticket_id, status=status)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

@router.post("/knowledge/", response_model=KnowledgeBaseResponse, tags=["knowledge"])
async def create_knowledge_endpoint(kb: KnowledgeBaseCreate, db: Session = Depends(get_db)):
    return create_knowledge_base(
        db=db,
        title=kb.title,
        content=kb.content,
        category=kb.category,
        tags=kb.tags
    )

@router.get("/knowledge/", response_model=list[KnowledgeBaseResponse], tags=["knowledge"])
async def search_knowledge_endpoint(query: str = "", db: Session = Depends(get_db)):
    results = search_knowledge(db, query=query)
    return [
        KnowledgeBaseResponse(
            id=r.id,
            title=r.title,
            content=r.content,
            category=r.category,
            tags=r.tags,
            created_at=r.created_at,
            updated_at=r.updated_at
        ) for r in results
    ]

@router.post("/chat/", response_model=ChatResponse, tags=["chat"])
async def chat_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    total_tokens = 0
    
    routing_result = await routing_agent.process({
        "content": request.content,
        "user_id": request.user_id
    })
    total_tokens += routing_result.get("tokens_consumed", 0)
    
    intent = routing_result["intent"]
    target_agent = routing_result["target_agent"]
    complexity = routing_result["complexity"]
    
    conversation_id = request.conversation_id
    if not conversation_id:
        conversation = create_conversation(db, user_id=request.user_id)
        conversation_id = conversation.id
    
    create_message(db, conversation_id, request.content, "user", intent=routing_result["intent"], token_count=routing_result.get("tokens_consumed", 0))
    
    emotion_agent = EmotionAgent()
    emotion_result = await emotion_agent.process({"content": request.content})
    total_tokens += emotion_result.get("tokens_consumed", 0)
    
    emotion_label = emotion_result["emotion_label"]
    urgency_level = emotion_result["urgency_level"]
    
    if emotion_result["suggested_action"] == "escalate_to_human" or target_agent == "TicketAgent":
        ticket_agent = TicketAgent(db)
        ticket_result = await ticket_agent.process({
            "user_id": request.user_id,
            "conversation_id": conversation_id,
            "content": request.content,
            "intent": intent,
            "complexity": complexity
        })
        total_tokens += ticket_result.get("tokens_consumed", 0)
        
        create_message(db, conversation_id, ticket_result["message"], "assistant", token_count=ticket_result.get("tokens_consumed", 0))
        
        update_agent_performance(db, "TicketAgent", requests_handled=1, requests_resolved=1, token_consumption=total_tokens)
        update_system_metrics(db, daily_requests=1, total_tokens=total_tokens)
        
        return ChatResponse(
            response=ticket_result["message"],
            conversation_id=conversation_id,
            intent=intent,
            confidence=routing_result["confidence"],
            action="create_ticket",
            ticket_id=ticket_result["ticket_id"],
            emotion_label=emotion_label,
            urgency_level=urgency_level,
            tokens_consumed=total_tokens
        )
    
    if target_agent == "KnowledgeAgent":
        knowledge_agent = KnowledgeAgent(db)
        knowledge_result = await knowledge_agent.process({
            "content": request.content,
            "intent": intent
        })
        total_tokens += knowledge_result.get("tokens_consumed", 0)
        
        if knowledge_result["action"] == "respond":
            response = knowledge_result["answer"]
        elif knowledge_result["action"] == "clarify":
            response = knowledge_result["answer"]
        else:
            ticket_agent = TicketAgent(db)
            ticket_result = await ticket_agent.process({
                "user_id": request.user_id,
                "conversation_id": conversation_id,
                "content": request.content,
                "intent": intent,
                "complexity": "high"
            })
            total_tokens += ticket_result.get("tokens_consumed", 0)
            response = ticket_result["message"]
            create_message(db, conversation_id, response, "assistant", token_count=ticket_result.get("tokens_consumed", 0))
            
            update_agent_performance(db, "TicketAgent", requests_handled=1, requests_resolved=1, token_consumption=total_tokens)
            update_system_metrics(db, daily_requests=1, total_tokens=total_tokens)
            
            return ChatResponse(
                response=response,
                conversation_id=conversation_id,
                intent=intent,
                confidence=routing_result["confidence"],
                action="create_ticket",
                ticket_id=ticket_result["ticket_id"],
                emotion_label=emotion_label,
                urgency_level=urgency_level,
                tokens_consumed=total_tokens
            )
    else:
        dialogue_agent = DialogueAgent(db)
        dialogue_result = await dialogue_agent.process({
            "content": request.content,
            "conversation_id": conversation_id,
            "intent": intent
        })
        response = dialogue_result["answer"]
        total_tokens += dialogue_result.get("token_consumption", 0)
    
    create_message(db, conversation_id, response, "assistant", token_count=total_tokens)
    
    update_agent_performance(db, target_agent, requests_handled=1, requests_resolved=1, token_consumption=total_tokens)
    update_system_metrics(db, daily_requests=1, total_tokens=total_tokens)
    
    return ChatResponse(
        response=response,
        conversation_id=conversation_id,
        intent=intent,
        confidence=routing_result["confidence"],
        action="respond",
        emotion_label=emotion_label,
        urgency_level=urgency_level,
        tokens_consumed=total_tokens
    )
