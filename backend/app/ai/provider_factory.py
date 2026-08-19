from app.ai.base import BaseAIProvider
from app.ai.openai_provider import OpenAIProvider
from app.ai.fallback_provider import FallbackAIProvider
from app.core.config import settings

def get_ai_provider(provider_type: str = None) -> BaseAIProvider:
    provider = provider_type or settings.AI_PROVIDER
    if provider in ["openai", "local"] and (settings.OPENAI_API_KEY or "localhost" in settings.OPENAI_API_BASE):
        return OpenAIProvider()
    return FallbackAIProvider()
