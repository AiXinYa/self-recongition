from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class LLMResponse:
    text: str
    latency_ms: float | None = None


class BaseLLMAdapter(ABC):
    @abstractmethod
    def chat(self, system_prompt: str, user_message: str) -> LLMResponse | None:
        ...