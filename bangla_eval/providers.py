"""Model providers. Standard library only (urllib), so the runner has one dependency: PyYAML.

API keys are read from environment variables, never from files or arguments.

  openai     any OpenAI-compatible /chat/completions endpoint: OpenAI, Gemini's
             OpenAI-compatible endpoint, OpenRouter, Ollama, LM Studio...
             env: OPENAI_API_KEY (or the name given with --api-key-env)
  anthropic  Anthropic Messages API. env: ANTHROPIC_API_KEY
  mock       no network; for testing the pipeline. Answers correctly for every
             second case so reports show both passes and fails.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

SYSTEM_PROMPT = (
    "You are being evaluated on Bangla. Reply with ONLY the final answer: "
    "no explanation, no extra words, no markdown. "
    "শুধু চূড়ান্ত উত্তরটি লেখো, কোনো ব্যাখ্যা নয়।"
)


class ProviderError(RuntimeError):
    pass


RETRY_CODES = (429, 500, 502, 503, 529)


def _retry_wait(attempt: int, retry_after: str | None) -> float:
    """Seconds to wait before the next try: the server's Retry-After if given, else exponential."""
    if retry_after:
        try:
            return min(120.0, max(0.0, float(retry_after)))
        except ValueError:
            pass
    return min(60.0, 2.0 ** (attempt + 1))


def _post_json(url: str, payload: dict, headers: dict, timeout: float = 60.0, retries: int = 6) -> dict:
    body = json.dumps(payload).encode("utf-8")
    last: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(url, data=body, method="POST",
                                     headers={"Content-Type": "application/json", **headers})
        retry_after = None
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:300]
            last = ProviderError(f"HTTP {exc.code}: {detail}")
            if exc.code not in RETRY_CODES:
                break
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
        except (urllib.error.URLError, TimeoutError) as exc:
            last = ProviderError(str(exc))
        if attempt < retries - 1:
            time.sleep(_retry_wait(attempt, retry_after))
    raise last or ProviderError("request failed")


class OpenAICompatible:
    def __init__(self, model: str, base_url: str = "https://api.openai.com/v1",
                 api_key_env: str = "OPENAI_API_KEY", temperature: float = 0.0):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_key = os.environ.get(api_key_env, "")
        self.api_key_env = api_key_env
        self.temperature = temperature

    @property
    def name(self) -> str:
        return self.model

    def ask(self, prompt: str) -> str:
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        data = _post_json(f"{self.base_url}/chat/completions", {
            "model": self.model,
            "temperature": self.temperature,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        }, headers)
        try:
            return data["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError(f"unexpected response shape: {str(data)[:200]}") from exc


class Anthropic:
    def __init__(self, model: str, api_key_env: str = "ANTHROPIC_API_KEY", temperature: float = 0.0):
        self.model = model
        self.api_key = os.environ.get(api_key_env, "")
        self.api_key_env = api_key_env
        self.temperature = temperature

    @property
    def name(self) -> str:
        return self.model

    def ask(self, prompt: str) -> str:
        if not self.api_key:
            raise ProviderError(f"set {self.api_key_env} in your environment")
        data = _post_json("https://api.anthropic.com/v1/messages", {
            "model": self.model,
            "max_tokens": 256,
            "temperature": self.temperature,
            "system": SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": prompt}],
        }, {"x-api-key": self.api_key, "anthropic-version": "2023-06-01"})
        parts = [b.get("text", "") for b in data.get("content", []) if b.get("type") == "text"]
        return "".join(parts)


class Mock:
    """Offline provider for tests and demos. Never calls the network."""

    def __init__(self, answers: dict[str, str]):
        self._answers = answers
        self._n = 0

    @property
    def name(self) -> str:
        return "mock"

    def ask(self, prompt: str) -> str:
        self._n += 1
        return self._answers.get(prompt, "") if self._n % 2 else "জানি না"
