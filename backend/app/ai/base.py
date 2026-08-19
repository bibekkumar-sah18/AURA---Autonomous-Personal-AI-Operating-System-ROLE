from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseAIProvider(ABC):
    @abstractmethod
    def generate_chat_response(
        self,
        messages: List[Dict[str, str]],
        context: Optional[str] = None,
        memories: Optional[List[Dict[str, Any]]] = None,
        available_tools: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Returns dict containing:
        - "reply": text response
        - "tool_calls": list of intent-driven tool calls, e.g. [{"tool_name": "list_files", "args": {...}}]
        - "intent": detected user intent ("chat", "memory_query", "rag_query", "task_plan", "tool_exec", "reminder")
        """
        pass
