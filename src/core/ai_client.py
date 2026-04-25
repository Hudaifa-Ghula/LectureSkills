from __future__ import annotations

from abc import ABC, abstractmethod

from src.core.providers.gemini import GeminiProvider
from src.core.providers.groq_provider import GroqProvider
from src.core.providers.openrouter import OpenRouterProvider


class AIProvider(ABC):
    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str, model_name: str) -> str:
        raise NotImplementedError


def get_provider(name: str, api_key: str) -> AIProvider:
    lowered = name.lower().strip()
    if lowered == "groq":
        return GroqProvider(api_key)
    if lowered == "openrouter":
        return OpenRouterProvider(api_key)
    return GeminiProvider(api_key)
