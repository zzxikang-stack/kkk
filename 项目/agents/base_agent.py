from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

class BaseAgent(ABC):
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.total_tokens_consumed = 0
    
    @abstractmethod
    async def process(self, message: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        pass
    
    def get_name(self) -> str:
        return self.agent_name
    
    def get_token_consumption(self) -> int:
        return self.total_tokens_consumed
    
    def _estimate_tokens(self, text: str) -> int:
        return int(len(text) * 1.3)
