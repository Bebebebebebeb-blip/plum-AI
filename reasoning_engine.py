from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any
import re


@dataclass
class ReasoningResult:
    intent: str
    confidence: float
    profile_id: str
    message: str
    needs_llm: bool
    needs_confirmation: bool
    plan: list[str]
    context: dict[str, Any]
    notes: list[str]

    def to_dict(self):
        return asdict(self)


class ReasoningEngine:
    VERSION = "0.1.0"
    MAX_MESSAGE_LENGTH = 4000
    MAX_HISTORY = 12

    PATTERNS = {
        "greeting": r"^(привет|здравствуй|здравствуйте|хай|hello|hi)\b",
        "memory": r"\b(запомни|что ты помнишь|напомни|забудь)\b",
        "command": r"\b(включи|выключи|запусти|останови|удали|открой|закрой|сделай)\b",
        "question": r"\?| \b(почему|зачем|как|что|когда|где|кто|сколько)\b",
    }

    RISKY = r"\b(удали|сотри|форматируй|сбрось|выключи|отправь|опубликуй|оплати|купи)\b"

    def analyze(
        self,
        message: str,
        *,
        profile_id: str = "guest",
        profile: dict | None = None,
        history: list | None = None,
    ) -> ReasoningResult:

        if not isinstance(message, str) or not message.strip():
            raise ValueError("Empty message")

        message = message.strip()

        if len(message) > self.MAX_MESSAGE_LENGTH:
            raise ValueError("Message too long")

        if not profile_id:
            raise ValueError("Invalid profile")

        intent, confidence = self._detect_intent(message)

        needs_confirmation = (
            intent == "command"
            and bool(re.search(self.RISKY, message, re.I))
        )

        plans = {
            "greeting": [
                "Ответить естественно",
                "Использовать стиль профиля",
            ],
            "memory": [
                "Определить операцию с памятью",
                "Проверить доступные данные",
                "Изменять память только по запросу",
            ],
            "command": [
                "Определить цель команды",
                "Проверить доступность инструмента",
                "Запросить подтверждение при необходимости",
                "Сообщить результат",
            ],
            "question": [
                "Определить суть вопроса",
                "Учесть контекст",
                "Подготовить ответ",
            ],
            "unknown": [
                "Уточнить намерение",
                "Не выполнять действия по догадке",
            ],
        }

        safe_profile = {
            key: value
            for key, value in (profile or {}).items()
            if key in {
                "display_name",
                "system_prompt",
                "preferences",
            }
        }

        safe_history = []

        for item in (history or [])[-self.MAX_HISTORY:]:
            if not isinstance(item, dict):
                continue

            if item.get("role") not in {"user", "assistant"}:
                continue

            content = item.get("content")

            if isinstance(content, str):
                safe_history.append({
                    "role": item["role"],
                    "content": content[:2000],
                })

        notes = []

        if intent == "unknown":
            notes.append("Намерение не распознано уверенно")

        if needs_confirmation:
            notes.append("Требуется подтверждение")

        return ReasoningResult(
            intent=intent,
            confidence=confidence,
            profile_id=profile_id,
            message=message,
            needs_llm=intent != "greeting",
            needs_confirmation=needs_confirmation,
            plan=plans[intent],
            context={
                "profile": safe_profile,
                "history": safe_history,
            },
            notes=notes,
        )

    @classmethod
    def _detect_intent(cls, message):

        for intent, pattern in cls.PATTERNS.items():
            if re.search(pattern, message, re.I):
                confidence = 0.85
                return intent, confidence

        return "unknown", 0.35


def analyze_message(message, **kwargs):
    return ReasoningEngine().analyze(
        message,
        **kwargs,
    ).to_dict()
