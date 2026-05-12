from agents.base_agent import BaseAgent
from typing import Any, Dict, Optional, List
from sentence_transformers import SentenceTransformer, util
import numpy as np
import os
from db.crud import search_knowledge
from sqlalchemy.orm import Session

class KnowledgeAgent(BaseAgent):
    def __init__(self, db_session: Session):
        super().__init__("KnowledgeAgent")
        self.db = db_session
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.knowledge_cache = {}
        self._load_knowledge_base()
    
    def _load_knowledge_base(self):
        knowledge_items = search_knowledge(self.db, "")
        for item in knowledge_items:
            self.knowledge_cache[item.id] = {
                "title": item.title,
                "content": item.content,
                "category": item.category,
                "embedding": self.model.encode(item.title + " " + item.content)
            }
    
    async def process(self, message: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        user_query = message.get("content", "")
        intent = message.get("intent", "")
        
        if not self.knowledge_cache:
            self._load_knowledge_base()
        
        query_embedding = self.model.encode(user_query)
        candidates = self._semantic_search(query_embedding, top_k=3)
        
        self.total_tokens_consumed += self._estimate_tokens(user_query) * 2
        
        if candidates and candidates[0]["similarity"] > 0.7:
            best_match = candidates[0]
            answer = self._generate_answer(user_query, best_match)
            self.total_tokens_consumed += self._estimate_tokens(answer)
            
            return {
                "answer": answer,
                "source": best_match["title"],
                "confidence": best_match["similarity"],
                "candidates": candidates,
                "action": "respond",
                "tokens_consumed": self._estimate_tokens(answer)
            }
        elif candidates and candidates[0]["similarity"] > 0.5:
            suggestions = [c["title"] for c in candidates]
            clarification = f"我不太确定您的问题，您是想问以下问题吗？\n" + "\n".join(f"- {s}" for s in suggestions)
            self.total_tokens_consumed += self._estimate_tokens(clarification)
            
            return {
                "suggestions": suggestions,
                "action": "clarify",
                "confidence": candidates[0]["similarity"],
                "answer": clarification,
                "tokens_consumed": self._estimate_tokens(clarification)
            }
        else:
            return {
                "action": "escalate",
                "reason": "no_relevant_knowledge",
                "confidence": 0.0,
                "tokens_consumed": 0
            }
    
    def _semantic_search(self, query_embedding: np.ndarray, top_k: int = 3) -> List[Dict[str, Any]]:
        results = []
        
        for item_id, item in self.knowledge_cache.items():
            similarity = util.cos_sim(query_embedding, item["embedding"]).item()
            results.append({
                "id": item_id,
                "title": item["title"],
                "content": item["content"],
                "similarity": similarity
            })
        
        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:top_k]
    
    def _generate_answer(self, query: str, knowledge_item: Dict[str, Any]) -> str:
        content = knowledge_item["content"]
        
        if "退款" in query or "退货" in query:
            return f"根据我们的政策，{content}。如需进一步帮助，请提供订单号。"
        elif "价格" in query or "费用" in query:
            return f"关于价格问题，{content}。如有其他疑问，请随时咨询。"
        elif "订单" in query:
            return f"关于订单查询，{content}。请提供订单号以便我帮您查询。"
        else:
            return content
