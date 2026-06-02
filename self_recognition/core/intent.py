from __future__ import annotations

import re
from enum import Enum
from dataclasses import dataclass, field


class IntentType(Enum):
    GREETING = "greeting"
    WHO_ARE_YOU = "who_are_you"
    WHAT_CAN_YOU_DO = "what_can_you_do"
    INTRODUCE_YOURSELF = "introduce_yourself"
    OTHER = "other"


@dataclass
class IntentResult:
    intent_type: IntentType
    confidence: float
    matched_pattern: str | None = None


class IntentDetector:
    def __init__(self):
        self._keyword_rules: dict[IntentType, list[str]] = {}
        self._regex_rules: dict[IntentType, list[re.Pattern]] = {}
        self._similarity_threshold: float = 0.6

    def register_keywords(self, intent_type: IntentType, keywords: list[str]) -> None:
        if intent_type not in self._keyword_rules:
            self._keyword_rules[intent_type] = []
        self._keyword_rules[intent_type].extend(keywords)

    def register_regex(self, intent_type: IntentType, patterns: list[str]) -> None:
        if intent_type not in self._regex_rules:
            self._regex_rules[intent_type] = []
        for p in patterns:
            self._regex_rules[intent_type].append(re.compile(p, re.IGNORECASE))

    def detect(self, text: str) -> IntentResult:
        text = text.strip()
        if not text:
            return IntentResult(intent_type=IntentType.OTHER, confidence=0.0)

        best_result = IntentResult(intent_type=IntentType.OTHER, confidence=0.0)

        regex_result = self._detect_regex(text)
        if regex_result.confidence > best_result.confidence:
            best_result = regex_result

        keyword_result = self._detect_keyword(text)
        if keyword_result.confidence > best_result.confidence:
            best_result = keyword_result

        return best_result

    def _detect_regex(self, text: str) -> IntentResult:
        best = IntentResult(intent_type=IntentType.OTHER, confidence=0.0)
        for intent_type, patterns in self._regex_rules.items():
            for pattern in patterns:
                match = pattern.search(text)
                if match:
                    coverage = len(match.group()) / len(text)
                    confidence = min(0.8 + coverage * 0.2, 1.0)
                    if confidence > best.confidence:
                        best = IntentResult(
                            intent_type=intent_type,
                            confidence=confidence,
                            matched_pattern=match.group(),
                        )
        return best

    def _detect_keyword(self, text: str) -> IntentResult:
        text_lower = text.lower()
        best = IntentResult(intent_type=IntentType.OTHER, confidence=0.0)
        for intent_type, keywords in self._keyword_rules.items():
            for keyword in keywords:
                if keyword in text_lower:
                    coverage = len(keyword) / len(text)
                    confidence = min(0.6 + coverage * 0.3, 1.0)
                    if confidence > best.confidence:
                        best = IntentResult(
                            intent_type=intent_type,
                            confidence=confidence,
                            matched_pattern=keyword,
                        )
        return best

    def is_self_cognition(self, result: IntentResult) -> bool:
        return result.intent_type != IntentType.OTHER and result.confidence >= self._similarity_threshold