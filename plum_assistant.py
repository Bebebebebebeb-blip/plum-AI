"""Integration layer for Plum AI conversation and reasoning engines."""

from conversation_engine import ConversationEngine
from reasoning_engine import ReasoningEngine


class PlumAssistant:
    VERSION = "0.1.0"

    def __init__(
        self,
        conversations: ConversationEngine | None = None,
        reasoning: ReasoningEngine | None = None,
    ):
        self.conversations = conversations or ConversationEngine()
        self.reasoning = reasoning or ReasoningEngine()

    def analyze(self, profile_id: str, message: str, *, save_user: bool = True):
        profile = self.conversations.profiles.get(profile_id)
        history = self.conversations.history(profile.id)

        result = self.reasoning.analyze(
            message,
            profile_id=profile.id,
            profile={
                "display_name": profile.name,
                "system_prompt": profile.system_prompt,
            },
            history=history,
        )

        if save_user:
            self.conversations.add_user(profile.id, message)

        return result

    def add_assistant(self, profile_id: str, message: str) -> None:
        self.conversations.add_assistant(profile_id, message)
