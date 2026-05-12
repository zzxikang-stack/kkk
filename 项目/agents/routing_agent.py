from agents.base_agent import BaseAgent
from typing import Any, Dict, Optional
import re

class RoutingAgent(BaseAgent):
    def __init__(self):
        super().__init__("RoutingAgent")
        self.intent_patterns = {
            "greeting": [r"你好", r"您好", r"hello", r"hi", r"欢迎", r"开始"],
            "faq": [r"怎么", r"如何", r"什么", r"为什么", r"多少钱", r"价格", r"费用"],
            "complaint": [r"投诉", r"不满", r"问题", r"故障", r"错误", r"不行", r"垃圾"],
            "refund": [r"退款", r"退货", r"退钱", r"返还"],
            "order": [r"订单", r"购买", r"下单", r"发货", r"物流", r"单号"],
            "product": [r"产品", r"功能", r"配置", r"规格", r"型号"],
            "human": [r"人工", r"客服", r"转接", r"真人"],
            "unknown": [r".*"]
        }
        
        self.entity_patterns = {
            "product_name": r"[A-Za-z0-9]+[型号]?|[\u4e00-\u9fa5]+[产品|服务]",
            "order_id": r"订单号[：:]?\s*(\d{8,})|(\d{8,})\s*订单",
            "price": r"(\d+(?:\.\d{1,2})?)\s*元|(\d+(?:\.\d{1,2})?)\s*块",
            "date": r"\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}[-/]\d{1,2}"
        }
    
    async def process(self, message: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        user_input = message.get("content", "")
        intent = self._detect_intent(user_input)
        entities = self._extract_entities(user_input)
        
        target_agent = self._determine_agent(intent, entities)
        complexity = self._assess_complexity(user_input, intent)
        
        self.total_tokens_consumed += self._estimate_tokens(user_input)
        
        return {
            "intent": intent,
            "entities": entities,
            "target_agent": target_agent,
            "complexity": complexity,
            "confidence": self._calculate_confidence(intent, entities),
            "original_message": user_input,
            "tokens_consumed": self._estimate_tokens(user_input)
        }
    
    def _detect_intent(self, text: str) -> str:
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    if intent != "unknown":
                        return intent
        return "unknown"
    
    def _extract_entities(self, text: str) -> Dict[str, str]:
        entities = {}
        for entity_name, pattern in self.entity_patterns.items():
            match = re.search(pattern, text)
            if match:
                entities[entity_name] = match.group(0)
        return entities
    
    def _determine_agent(self, intent: str, entities: Dict[str, str]) -> str:
        routing_map = {
            "greeting": "DialogueAgent",
            "faq": "KnowledgeAgent",
            "complaint": "EmotionAgent",
            "refund": "KnowledgeAgent",
            "order": "KnowledgeAgent",
            "product": "KnowledgeAgent",
            "human": "TicketAgent",
            "unknown": "DialogueAgent"
        }
        return routing_map.get(intent, "DialogueAgent")
    
    def _assess_complexity(self, text: str, intent: str) -> str:
        if intent in ["human", "complaint"] or len(text) > 100:
            return "high"
        elif intent in ["order", "product", "refund"]:
            return "medium"
        return "low"
    
    def _calculate_confidence(self, intent: str, entities: Dict[str, str]) -> float:
        base_confidence = 0.7 if intent != "unknown" else 0.3
        entity_bonus = min(len(entities) * 0.1, 0.3)
        return min(base_confidence + entity_bonus, 1.0)
