from __future__ import annotations

import time
from dataclasses import dataclass

from self_recognition.core.intent import IntentDetector, IntentResult, IntentType
from self_recognition.core.profile import SelfCognitionProfile
from self_recognition.core.registry import PatternRegistry
from self_recognition.core.generator import ResponseGenerator, Response
from self_recognition.llm.base import BaseLLMAdapter


@dataclass
class EngineResult:
    response: Response
    intent: IntentResult
    is_self_cognition: bool
    total_latency_ms: float


class SelfCognitionEngine:
    def __init__(
        self,
        profile: SelfCognitionProfile | None = None,
        registry: PatternRegistry | None = None,
        llm_adapter: BaseLLMAdapter | None = None,
    ):
        self._profile = profile or SelfCognitionProfile()
        self._registry = registry or PatternRegistry()
        self._generator = ResponseGenerator(llm_adapter=llm_adapter)
        self._llm_adapter = llm_adapter

    @property
    def profile(self) -> SelfCognitionProfile:
        return self._profile

    @profile.setter
    def profile(self, value: SelfCognitionProfile) -> None:
        self._profile = value

    @property
    def registry(self) -> PatternRegistry:
        return self._registry

    def set_llm_adapter(self, adapter: BaseLLMAdapter) -> None:
        self._llm_adapter = adapter
        self._generator = ResponseGenerator(llm_adapter=adapter)

    def respond(self, user_input: str) -> EngineResult:
        start = time.perf_counter()

        detector = self._registry.detector
        intent_result = detector.detect(user_input)
        is_self_cognition = detector.is_self_cognition(intent_result)

        if not is_self_cognition:
            total_ms = (time.perf_counter() - start) * 1000
            fallback = Response(text="", source="passthrough")
            return EngineResult(
                response=fallback,
                intent=intent_result,
                is_self_cognition=False,
                total_latency_ms=total_ms,
            )

        response = self._generate_response(intent_result.intent_type, user_input)

        total_ms = (time.perf_counter() - start) * 1000
        if response.latency_ms is None:
            response.latency_ms = total_ms

        return EngineResult(
            response=response,
            intent=intent_result,
            is_self_cognition=True,
            total_latency_ms=total_ms,
        )

    def _generate_response(self, intent_type: IntentType, user_input: str) -> Response:
        template = self._registry.pick_template(self._profile, intent_type)
        if template:
            return self._generator.generate_from_template(self._profile, template)

        llm_response = self._generator.generate_from_llm(self._profile, user_input)
        if llm_response:
            return llm_response

        return self._generator.generate_fallback(self._profile, intent_type)