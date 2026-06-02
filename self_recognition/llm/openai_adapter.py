from __future__ import annotations

import time

from self_recognition.llm.base import BaseLLMAdapter, LLMResponse


class OpenAIAdapter(BaseLLMAdapter):
    def __init__(self, api_key: str, model: str = "gpt-4o-mini", base_url: str | None = None):
        self._api_key = api_key
        self._model = model
        self._base_url = base_url
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                from openai import OpenAI
                kwargs = {"api_key": self._api_key}
                if self._base_url:
                    kwargs["base_url"] = self._base_url
                self._client = OpenAI(**kwargs)
            except ImportError:
                raise ImportError("openai package is required. Install with: pip install openai")
        return self._client

    def chat(self, system_prompt: str, user_message: str) -> LLMResponse | None:
        start = time.perf_counter()
        try:
            client = self._get_client()
            response = client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                max_tokens=200,
                temperature=0.7,
            )
            latency_ms = (time.perf_counter() - start) * 1000
            text = response.choices[0].message.content.strip()
            return LLMResponse(text=text, latency_ms=latency_ms)
        except Exception:
            return None