from __future__ import annotations

import base64
import json
import logging
from typing import Any

import httpx

from tourism_bots.config import Settings
from tourism_bots.models import AnalysisResult, BotProfile

logger = logging.getLogger(__name__)


class ProxyApiClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @property
    def enabled(self) -> bool:
        return bool(
            self._settings.proxyapi_base_url
            and self._settings.proxyapi_key
            and self._settings.proxyapi_model
        )

    async def analyze_image(
        self,
        profile: BotProfile,
        image_bytes: bytes,
        mime_type: str,
    ) -> AnalysisResult | None:
        if not self.enabled:
            return None

        payload = {
            "model": self._settings.proxyapi_model,
            "temperature": 0.2,
            "max_tokens": 550,
            "messages": [
                {"role": "system", "content": self._system_prompt(profile)},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": self._user_prompt(profile)},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": self._to_data_url(image_bytes, mime_type),
                                "detail": "low",
                            },
                        },
                    ],
                },
            ],
        }

        try:
            async with httpx.AsyncClient(timeout=self._settings.proxyapi_timeout) as client:
                response = await client.post(
                    self._chat_completions_url(),
                    headers={
                        "Authorization": f"Bearer {self._settings.proxyapi_key}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                )
                response.raise_for_status()
        except httpx.HTTPError as error:
            logger.warning("ProxyAPI request failed: %s", error)
            return None

        content = _extract_message_content(response.json())
        if not content:
            logger.warning("ProxyAPI returned empty content")
            return None

        parsed = _parse_json_object(content)
        if not parsed:
            logger.warning("ProxyAPI returned non-JSON content: %s", content)
            return None

        return AnalysisResult.from_payload(parsed, profile.categories, profile.interests)

    def _chat_completions_url(self) -> str:
        assert self._settings.proxyapi_base_url
        base_url = self._settings.proxyapi_base_url.rstrip("/")
        if base_url.endswith("/chat/completions"):
            return base_url
        return f"{base_url}/chat/completions"

    @staticmethod
    def _to_data_url(image_bytes: bytes, mime_type: str) -> str:
        encoded = base64.b64encode(image_bytes).decode("ascii")
        return f"data:{mime_type};base64,{encoded}"

    @staticmethod
    def _system_prompt(profile: BotProfile) -> str:
        return (
            "Ты помогаешь сегментировать интерес пользователей к туристическим продуктам по фото. "
            "Запрещено делать выводы о личности, возрасте, расе, поле, здоровье или других чувствительных атрибутах. "
            "Игнорируй лица и персональные детали. "
            f"Работай только с визуально заметными объектами сцены для сценария {profile.display_name}. "
            f"Допустимые категории: {', '.join(profile.categories)}. "
            f"Допустимые типы интереса: {', '.join(profile.interests)}. "
            "Ответь строго одним JSON-объектом без markdown и без пояснений. "
            'Формат: {"headline":"...","category":"...","interest":"...","summary":"...","advice":"...","fact":"...","confidence":0,"segments":{"label":0}}. '
            "Поле segments должно содержать все допустимые типы интереса с оценками 0-100."
        )

    @staticmethod
    def _user_prompt(profile: BotProfile) -> str:
        return (
            f"Проанализируй изображение для {profile.display_name}. "
            "Нужна только мягкая продуктовая сегментация. "
            "Если сцена не подходит по тематике, выбери наиболее близкую допустимую категорию и дай осторожную формулировку."
        )


def _extract_message_content(payload: dict[str, Any]) -> str:
    choices = payload.get("choices")
    if not isinstance(choices, list) or not choices:
        return ""
    message = choices[0].get("message", {})
    content = message.get("content", "")
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        chunks: list[str] = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                text = item.get("text")
                if isinstance(text, str):
                    chunks.append(text)
        return "\n".join(chunks).strip()
    return ""


def _parse_json_object(raw_text: str) -> dict[str, Any] | None:
    try:
        parsed = json.loads(raw_text)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        start = raw_text.find("{")
        end = raw_text.rfind("}")
        if start < 0 or end <= start:
            return None
        try:
            parsed = json.loads(raw_text[start : end + 1])
            return parsed if isinstance(parsed, dict) else None
        except json.JSONDecodeError:
            return None
