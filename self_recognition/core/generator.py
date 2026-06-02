from __future__ import annotations

import random
from dataclasses import dataclass

from self_recognition.core.intent import IntentType, IntentResult
from self_recognition.core.profile import SelfCognitionProfile
from self_recognition.llm.base import BaseLLMAdapter


@dataclass
class Response:
    text: str
    source: str
    latency_ms: float | None = None


class ResponseGenerator:
    def __init__(self, llm_adapter: BaseLLMAdapter | None = None):
        self._llm_adapter = llm_adapter

    def generate_from_template(
        self,
        profile: SelfCognitionProfile,
        template: str,
    ) -> Response:
        rendered = profile.render_template(template)
        return Response(text=rendered, source="template")

    def generate_from_llm(
        self,
        profile: SelfCognitionProfile,
        user_input: str,
    ) -> Response | None:
        if self._llm_adapter is None:
            return None

        system_prompt = profile.build_system_prompt()
        llm_response = self._llm_adapter.chat(
            system_prompt=system_prompt,
            user_message=user_input,
        )
        if llm_response is None:
            return None

        return Response(
            text=llm_response.text,
            source="llm",
            latency_ms=llm_response.latency_ms,
        )

    def generate_fallback(self, profile: SelfCognitionProfile, intent_type: IntentType) -> Response:
        fallback_map = {
            IntentType.GREETING: f"你好，我是{profile.name}！有什么可以帮你的吗？",
            IntentType.WHO_ARE_YOU: f"我是{profile.name}，{profile.role}。有什么需要帮助的吗？",
            IntentType.WHAT_CAN_YOU_DO: f"我是{profile.name}，我可以帮你处理各种问题。有什么需要吗？",
            IntentType.INTRODUCE_YOURSELF: f"我是{profile.name}，{profile.description}。有什么可以帮你的吗？",
        }
        text = fallback_map.get(intent_type, f"你好，我是{profile.name}。")
        return Response(text=text, source="fallback")