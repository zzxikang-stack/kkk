from agents.base_agent import BaseAgent
from typing import Any, Dict, Optional, List
from db.crud import get_messages_by_conversation, create_message
from sqlalchemy.orm import Session

class DialogueAgent(BaseAgent):
    def __init__(self, db_session: Session):
        super().__init__("DialogueAgent")
        self.db = db_session
        self.greeting_responses = [
            "您好！很高兴为您服务。请问有什么可以帮助您的？",
            "你好！请问需要什么帮助？",
            "欢迎咨询！我可以帮您解答问题。",
            "您好，请问有什么我可以帮您的吗？"
        ]
        self.unknown_responses = [
            "抱歉，我不太理解您的问题。可以请您换一种方式描述吗？",
            "对不起，我没太明白。能否详细说明一下？",
            "不好意思，我无法理解您的问题。请重新描述一下好吗？",
            "抱歉，我暂时无法回答这个问题。"
        ]
        self.farewell_responses = [
            "感谢您的咨询！如有其他问题，随时欢迎再来。",
            "很高兴能帮到您！再见！",
            "感谢使用服务，祝您生活愉快！",
            "祝您有美好的一天，再见！"
        ]
    
    async def process(self, message: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        user_input = message.get("content", "")
        conversation_id = message.get("conversation_id")
        intent = message.get("intent", "unknown")
        
        history = []
        if conversation_id:
            history = self._get_conversation_history(conversation_id)
        
        response = self._generate_response(user_input, intent, history)
        
        if conversation_id:
            create_message(self.db, conversation_id, response, "assistant")
        
        tokens_consumed = self._estimate_tokens(response)
        self.total_tokens_consumed += tokens_consumed
        
        return {
            "answer": response,
            "intent": intent,
            "action": "respond",
            "token_consumption": tokens_consumed
        }
    
    def _get_conversation_history(self, conversation_id: int) -> List[str]:
        messages = get_messages_by_conversation(self.db, conversation_id)
        return [msg.content for msg in messages[-5:]]
    
    def _generate_response(self, user_input: str, intent: str, history: List[str]) -> str:
        user_input_lower = user_input.lower()
        
        if any(word in user_input_lower for word in ["再见", "拜拜", "结束", "谢谢", "感谢"]):
            return self._select_response(self.farewell_responses)
        
        if intent == "greeting":
            return self._select_response(self.greeting_responses)
        
        if intent == "unknown":
            return self._select_response(self.unknown_responses)
        
        return self._generate_default_response(user_input)
    
    def _select_response(self, responses: List[str]) -> str:
        import random
        return random.choice(responses)
    
    def _generate_default_response(self, user_input: str) -> str:
        return f"您提到了：{user_input}。我会尽力为您解答。如果您需要更详细的帮助，我可以为您转接人工客服。"
