import asyncio
from typing import Any, Dict, Optional, Callable
from collections import deque
import json

class MessageQueue:
    def __init__(self):
        self.queues: Dict[str, deque] = {}
        self.listeners: Dict[str, list] = {}
        self.lock = asyncio.Lock()
    
    async def enqueue(self, queue_name: str, message: Dict[str, Any]):
        async with self.lock:
            if queue_name not in self.queues:
                self.queues[queue_name] = deque()
            self.queues[queue_name].append(message)
        
        await self._notify_listeners(queue_name, message)
    
    async def dequeue(self, queue_name: str) -> Optional[Dict[str, Any]]:
        async with self.lock:
            if queue_name not in self.queues or not self.queues[queue_name]:
                return None
            return self.queues[queue_name].popleft()
    
    async def register_listener(self, queue_name: str, callback: Callable):
        async with self.lock:
            if queue_name not in self.listeners:
                self.listeners[queue_name] = []
            self.listeners[queue_name].append(callback)
    
    async def _notify_listeners(self, queue_name: str, message: Dict[str, Any]):
        if queue_name in self.listeners:
            for callback in self.listeners[queue_name]:
                asyncio.create_task(callback(message))
    
    async def get_queue_size(self, queue_name: str) -> int:
        async with self.lock:
            return len(self.queues.get(queue_name, []))
    
    async def clear_queue(self, queue_name: str):
        async with self.lock:
            if queue_name in self.queues:
                self.queues[queue_name].clear()

class MessageRouter:
    def __init__(self, message_queue: MessageQueue):
        self.message_queue = message_queue
        self.routing_table: Dict[str, str] = {}
    
    def register_route(self, intent: str, target_queue: str):
        self.routing_table[intent] = target_queue
    
    async def route_message(self, message: Dict[str, Any]):
        intent = message.get("intent", "unknown")
        target_queue = self.routing_table.get(intent, "default")
        
        await self.message_queue.enqueue(target_queue, message)
        
        return {
            "status": "routed",
            "intent": intent,
            "target_queue": target_queue
        }

class MessageSerializer:
    @staticmethod
    def serialize(message: Dict[str, Any]) -> str:
        return json.dumps(message, ensure_ascii=False)
    
    @staticmethod
    def deserialize(data: str) -> Dict[str, Any]:
        return json.loads(data)
