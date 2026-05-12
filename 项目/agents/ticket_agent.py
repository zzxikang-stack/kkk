from agents.base_agent import BaseAgent
from typing import Any, Dict, Optional
from db.crud import create_ticket, get_conversation, get_messages_by_conversation
from sqlalchemy.orm import Session

class TicketAgent(BaseAgent):
    def __init__(self, db_session: Session):
        super().__init__("TicketAgent")
        self.db = db_session
        self.priority_mapping = {
            "high": "high",
            "medium": "medium",
            "low": "low"
        }
    
    async def process(self, message: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        user_id = message.get("user_id")
        conversation_id = message.get("conversation_id")
        user_input = message.get("content", "")
        intent = message.get("intent", "")
        
        title = self._generate_title(user_input, intent)
        description = self._generate_description(conversation_id, user_input)
        category = self._determine_category(intent)
        priority = self._determine_priority(message.get("complexity", "medium"))
        
        ticket = create_ticket(
            self.db,
            user_id=user_id,
            title=title,
            description=description,
            category=category,
            priority=priority
        )
        
        notification = self._generate_notification(ticket.id)
        self.total_tokens_consumed += self._estimate_tokens(notification)
        
        return {
            "action": "create_ticket",
            "ticket_id": ticket.id,
            "ticket_title": ticket.title,
            "status": ticket.status,
            "priority": ticket.priority,
            "message": notification,
            "tokens_consumed": self._estimate_tokens(notification)
        }
    
    def _generate_title(self, user_input: str, intent: str) -> str:
        intent_titles = {
            "complaint": "客户投诉",
            "refund": "退款申请",
            "order": "订单问题",
            "product": "产品咨询",
            "human": "人工服务请求",
            "unknown": "其他咨询"
        }
        
        base_title = intent_titles.get(intent, "客户咨询")
        snippet = user_input[:30] if len(user_input) > 30 else user_input
        return f"{base_title}: {snippet}"
    
    def _generate_description(self, conversation_id: Optional[int], user_input: str) -> str:
        description = f"用户问题：{user_input}\n\n"
        
        if conversation_id:
            conversation = get_conversation(self.db, conversation_id)
            if conversation:
                messages = get_messages_by_conversation(self.db, conversation_id)
                description += "对话历史：\n"
                for msg in messages:
                    role = "用户" if msg.role == "user" else "系统"
                    description += f"{role}: {msg.content}\n"
        
        return description
    
    def _determine_category(self, intent: str) -> str:
        category_map = {
            "complaint": "投诉",
            "refund": "退款",
            "order": "订单",
            "product": "产品",
            "human": "人工服务",
            "faq": "常见问题",
            "greeting": "问候"
        }
        return category_map.get(intent, "其他")
    
    def _determine_priority(self, complexity: str) -> str:
        complexity_map = {
            "high": "high",
            "medium": "medium",
            "low": "low"
        }
        return complexity_map.get(complexity, "medium")
    
    def _generate_notification(self, ticket_id: int) -> str:
        return f"已为您创建工单（编号：#{ticket_id}），我们的客服人员将尽快与您联系。感谢您的耐心等待！如有紧急问题，请拨打客服热线。"
