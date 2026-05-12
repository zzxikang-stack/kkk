import asyncio
from typing import Any, Dict, Callable, List

class Event:
    def __init__(self, event_type: str, data: Dict[str, Any], timestamp: float = None):
        self.event_type = event_type
        self.data = data
        self.timestamp = timestamp or asyncio.get_event_loop().time()

class EventBus:
    def __init__(self):
        self.subscribers: Dict[str, List[Callable]] = {}
        self.lock = asyncio.Lock()
    
    async def subscribe(self, event_type: str, handler: Callable):
        async with self.lock:
            if event_type not in self.subscribers:
                self.subscribers[event_type] = []
            self.subscribers[event_type].append(handler)
    
    async def unsubscribe(self, event_type: str, handler: Callable):
        async with self.lock:
            if event_type in self.subscribers:
                self.subscribers[event_type].remove(handler)
    
    async def publish(self, event_type: str, data: Dict[str, Any]):
        event = Event(event_type, data)
        
        if event_type in self.subscribers:
            handlers = list(self.subscribers[event_type])
            for handler in handlers:
                asyncio.create_task(handler(event))
        
        return event
    
    async def get_subscriber_count(self, event_type: str) -> int:
        async with self.lock:
            return len(self.subscribers.get(event_type, []))

class AgentEventBus(EventBus):
    def __init__(self):
        super().__init__()
        self.agent_events = [
            "agent_started",
            "agent_finished",
            "agent_error",
            "message_received",
            "message_processed",
            "ticket_created",
            "conversation_started",
            "conversation_ended",
            "token_consumed"
        ]
    
    async def publish_agent_event(self, event_type: str, agent_name: str, data: Dict[str, Any]):
        if event_type in self.agent_events:
            await self.publish(event_type, {
                "agent_name": agent_name,
                "details": data
            })
    
    async def publish_token_consumption(self, agent_name: str, tokens: int):
        await self.publish("token_consumed", {
            "agent_name": agent_name,
            "tokens": tokens
        })
