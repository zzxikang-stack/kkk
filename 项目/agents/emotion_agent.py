from agents.base_agent import BaseAgent
from typing import Any, Dict, Optional
import re

class EmotionAgent(BaseAgent):
    def __init__(self):
        super().__init__("EmotionAgent")
        self.positive_words = [
            "好", "满意", "感谢", "谢谢", "棒", "赞", "喜欢", "高兴",
            "愉快", "满意", "支持", "认可", "不错", "完美", "优秀",
            "好评", "点赞", "推荐", "方便", "快捷", "专业", "贴心"
        ]
        self.negative_words = [
            "差", "垃圾", "糟糕", "不行", "投诉", "不满", "问题",
            "故障", "错误", "失败", "退款", "退货", "骗人", "坑",
            "失望", "愤怒", "生气", "讨厌", "恶心", "无语", "太差",
            "烂", "慢", "卡", "崩溃", "浪费", "没用", "虚假"
        ]
        self.intensifiers = ["非常", "特别", "太", "很", "极其", "真的", "超级", "完全"]
        self.diminishers = ["有点", "稍微", "一点点", "略微"]
    
    async def process(self, message: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        user_input = message.get("content", "")
        
        emotion_score = self._calculate_emotion_score(user_input)
        emotion_label = self._classify_emotion(emotion_score)
        urgency_level = self._assess_urgency(user_input, emotion_score)
        
        self.total_tokens_consumed += self._estimate_tokens(user_input)
        
        return {
            "emotion_score": emotion_score,
            "emotion_label": emotion_label,
            "urgency_level": urgency_level,
            "suggested_action": self._suggest_action(emotion_label, urgency_level),
            "response_strategy": self._get_response_strategy(emotion_label),
            "tokens_consumed": self._estimate_tokens(user_input)
        }
    
    def _calculate_emotion_score(self, text: str) -> float:
        score = 0.0
        text_lower = text.lower()
        
        for word in self.positive_words:
            if word in text_lower:
                score += 1.0
        
        for word in self.negative_words:
            if word in text_lower:
                score -= 1.5
        
        for intensifier in self.intensifiers:
            if intensifier in text_lower:
                score *= 1.5
        
        for diminisher in self.diminishers:
            if diminisher in text_lower:
                score *= 0.7
        
        score = max(min(score, 5.0), -5.0)
        
        exclamation_count = text.count("!")
        score += exclamation_count * 0.3
        
        question_count = text.count("?")
        score -= question_count * 0.1
        
        return score
    
    def _classify_emotion(self, score: float) -> str:
        if score >= 2.0:
            return "positive"
        elif score >= 0.5:
            return "slightly_positive"
        elif score > -0.5:
            return "neutral"
        elif score > -2.0:
            return "slightly_negative"
        else:
            return "negative"
    
    def _assess_urgency(self, text: str, emotion_score: float) -> str:
        urgent_keywords = ["立刻", "马上", "现在", "紧急", "尽快", "立刻处理", "马上解决", "加急"]
        
        if any(word in text for word in urgent_keywords):
            return "high"
        elif emotion_score < -3.0:
            return "high"
        elif emotion_score < -1.0:
            return "medium"
        return "low"
    
    def _suggest_action(self, emotion_label: str, urgency_level: str) -> str:
        if emotion_label == "negative" and urgency_level == "high":
            return "escalate_to_human"
        elif emotion_label == "negative" or emotion_label == "slightly_negative":
            return "empathize_and_offer_solution"
        elif emotion_label == "positive":
            return "acknowledge_and_encourage"
        else:
            return "standard_response"
    
    def _get_response_strategy(self, emotion_label: str) -> Dict[str, str]:
        strategies = {
            "positive": {
                "tone": "friendly and enthusiastic",
                "opening": "非常高兴听到您对我们的服务感到满意！",
                "closing": "感谢您的支持，祝您愉快！"
            },
            "slightly_positive": {
                "tone": "friendly and helpful",
                "opening": "很高兴能帮到您！",
                "closing": "如有其他问题，随时欢迎咨询。"
            },
            "neutral": {
                "tone": "professional and helpful",
                "opening": "收到您的咨询。",
                "closing": "请问还有什么可以帮助您的？"
            },
            "slightly_negative": {
                "tone": "empathetic and solution-focused",
                "opening": "非常抱歉给您带来不便。",
                "closing": "我们会尽力解决您的问题。"
            },
            "negative": {
                "tone": "apologetic and urgent",
                "opening": "非常抱歉给您带来了不好的体验！",
                "closing": "我会立即为您转接人工客服处理。"
            }
        }
        return strategies.get(emotion_label, strategies["neutral"])
