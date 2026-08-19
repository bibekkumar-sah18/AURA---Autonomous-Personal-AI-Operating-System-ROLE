import json
import httpx
from typing import List, Dict, Any, Optional
from app.ai.base import BaseAIProvider
from app.core.config import settings

class OpenAIProvider(BaseAIProvider):
    """
    OpenAI-compatible AI Provider supporting OpenAI API, Groq, LMStudio, and Ollama.
    """

    def __init__(self, api_key: Optional[str] = None, api_base: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.api_base = (api_base or settings.OPENAI_API_BASE).rstrip('/')
        self.model = model or settings.AI_MODEL

    def generate_chat_response(
        self,
        messages: List[Dict[str, str]],
        context: Optional[str] = None,
        memories: Optional[List[Dict[str, Any]]] = None,
        available_tools: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        if not self.api_key and "localhost" not in self.api_base and "127.0.0.1" not in self.api_base:
            from app.ai.fallback_provider import FallbackAIProvider
            return FallbackAIProvider().generate_chat_response(messages, context, memories, available_tools)

        system_prompt = (
            "You are AURA, an Autonomous Personal AI Operating System. "
            "You are helpful, precise, secure, and privacy-focused.\n"
        )
        if memories:
            mem_text = "\n".join([f"- {m['key']}: {m['value']}" for m in memories])
            system_prompt += f"\nUser Personal Memory:\n{mem_text}\n"

        if context:
            system_prompt += f"\nRelevant Document Context:\n{context}\n"

        full_messages = [{"role": "system", "content": system_prompt}] + messages

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key or 'token'}"
        }

        payload = {
            "model": self.model,
            "messages": full_messages,
            "temperature": 0.3
        }

        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(f"{self.api_base}/chat/completions", headers=headers, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    content = data["choices"][0]["message"]["content"]
                    return {
                        "reply": content,
                        "tool_calls": [],
                        "intent": "chat"
                    }
                else:
                    # Fallback on HTTP error
                    from app.ai.fallback_provider import FallbackAIProvider
                    return FallbackAIProvider().generate_chat_response(messages, context, memories, available_tools)
        except Exception:
            # Fallback on connection error
            from app.ai.fallback_provider import FallbackAIProvider
            return FallbackAIProvider().generate_chat_response(messages, context, memories, available_tools)
