from __future__ import annotations

import random
from dataclasses import dataclass, field

from self_recognition.core.intent import IntentType, IntentDetector
from self_recognition.core.profile import SelfCognitionProfile


@dataclass
class PatternConfig:
    intent_type: IntentType
    keywords: list[str] = field(default_factory=list)
    regex_patterns: list[str] = field(default_factory=list)


class PatternRegistry:
    def __init__(self):
        self._configs: list[PatternConfig] = []
        self._detector: IntentDetector = IntentDetector()

    def register(self, config: PatternConfig) -> None:
        self._configs.append(config)
        if config.keywords:
            self._detector.register_keywords(config.intent_type, config.keywords)
        if config.regex_patterns:
            self._detector.register_regex(config.intent_type, config.regex_patterns)

    def register_many(self, configs: list[PatternConfig]) -> None:
        for config in configs:
            self.register(config)

    @property
    def detector(self) -> IntentDetector:
        return self._detector

    def pick_template(self, profile: SelfCognitionProfile, intent_type: IntentType) -> str | None:
        templates = profile.get_templates_for_intent(intent_type.value)
        if not templates:
            return None
        return random.choice(templates)