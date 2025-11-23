from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None  # type: ignore[misc]


@dataclass
class OpenRouterConfig:
    api_base: str
    api_key: str
    timeout_seconds: int = 60
    temperature: float = 0.4
    max_tokens: int = 800
    max_retries: int = 2
    size: str = "1024x1024"

    @staticmethod
    def from_env(role: str = "text") -> "OpenRouterConfig":
        api_base = os.getenv("OPENROUTER_API_BASE", "https://openrouter.ai/api/v1")
        key_env = {
            "text": "OPENROUTER_API_KEY_MAIN",
            "code": "OPENROUTER_API_KEY_CODE",
            "vision": "OPENROUTER_API_KEY_VISION",
            "image": "OPENROUTER_API_KEY_IMAGE",
        }.get(role, "OPENROUTER_API_KEY_MAIN")
        api_key = os.getenv(key_env, "")
        return OpenRouterConfig(
            api_base=api_base,
            api_key=api_key,
            timeout_seconds=int(os.getenv("OPENROUTER_TIMEOUT_SECONDS", "60")),
        )


class OpenRouterClient:
    """Мок-клиент для OpenRouter: в sandbox возвращает заглушки."""

    def __init__(self, dry_run: bool = True):
        self.dry_run = dry_run

    def generate(self, prompt: str, model: Optional[str], config: OpenRouterConfig) -> Dict[str, Any]:
        if self.dry_run:
            return {
                "model": model or "mock-model",
                "prompt_excerpt": prompt[:200],
                "message": "dry_run placeholder; real call отключён в sandbox",
            }

        if OpenAI is None:
            raise ImportError("openai пакет не установлен. Установите openai>=1.0.0 для реальных вызовов.")
        if not config.api_key:
            raise RuntimeError("OPENROUTER_API_KEY* не задан. Проверьте env.")

        client = OpenAI(
            base_url=config.api_base,
            api_key=config.api_key,
            timeout=config.timeout_seconds,
        )

        messages: List[Dict[str, Any]] = [{"role": "user", "content": [{"type": "text", "text": prompt}]}]
        completion = client.chat.completions.create(
            model=model or "openai/gpt-oss-120b",
            messages=messages,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
        )
        return {
            "model": completion.model,
            "message": completion.choices[0].message.content,
        }


class OpenRouterVisionClient(OpenRouterClient):
    """Клиент для мультимодальных запросов (текст + картинка)."""

    def generate_vision(
        self,
        messages: List[Dict[str, Any]],
        model: str,
        config: OpenRouterConfig,
        extra_headers: Optional[Dict[str, str]] = None,
        extra_body: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if self.dry_run:
            return {
                "model": model,
                "messages_excerpt": str(messages)[:200],
                "message": "dry_run vision placeholder",
            }

        if OpenAI is None:
            raise ImportError("openai пакет не установлен. Установите openai>=1.0.0 для реальных вызовов.")
        if not config.api_key:
            raise RuntimeError("OPENROUTER_API_KEY_VISION не задан. Проверьте env.")

        client = OpenAI(
            base_url=config.api_base,
            api_key=config.api_key,
            timeout=config.timeout_seconds,
        )
        completion = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            extra_headers=extra_headers or {},
            extra_body=extra_body or {},
        )
        return {
            "model": completion.model,
            "message": completion.choices[0].message.content,
        }


class OpenRouterImageClient(OpenRouterClient):
    """Клиент для генерации изображений."""

    def generate_image(
        self,
        prompt: str,
        model: Optional[str],
        config: OpenRouterConfig,
        size: Optional[str] = None,
        extra_headers: Optional[Dict[str, str]] = None,
        extra_body: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if self.dry_run:
            return {
                "model": model or "mock-image-model",
                "prompt_excerpt": prompt[:200],
                "message": "dry_run image placeholder; real call отключён в sandbox",
                "image_url": "mock://image.png",
            }

        if OpenAI is None:
            raise ImportError("openai пакет не установлен. Установите openai>=1.0.0 для реальных вызовов.")
        if not config.api_key:
            raise RuntimeError("OPENROUTER_API_KEY_IMAGE не задан. Проверьте env.")

        client = OpenAI(
            base_url=config.api_base,
            api_key=config.api_key,
            timeout=config.timeout_seconds,
        )
        response = client.images.generate(
            model=model or "openai/gpt-5-image-mini",
            prompt=prompt,
            size=size or config.size,
            extra_headers=extra_headers or {},
            extra_body=extra_body or {},
        )
        # openai images.generate обычно возвращает base64 или URL; берём первое.
        image_data = response.data[0] if response and getattr(response, "data", None) else None
        url = getattr(image_data, "url", None) if image_data else None
        return {
            "model": model or "openai/gpt-5-image-mini",
            "message": "image generated",
            "image_url": url,
        }
