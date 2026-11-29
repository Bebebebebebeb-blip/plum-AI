"""Integration layer for Plum AI conversation and reasoning engines."""

from conversation_engine import ConversationEngine
from reasoning_engine import ReasoningEngine
from llm_adapter import LLMAdapter


class PlumAssistant:
    VERSION = "0.2.0"

    def __init__(
        self,
        conversations=None,
        reasoning=None,
        llm=None,
    ):
        self.conversations = conversations or ConversationEngine()
        self.reasoning = reasoning or ReasoningEngine()
        self.llm = llm or LLMAdapter()

    def analyze(self, profile_id, message, *, save_user=True):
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

    def add_assistant(self, profile_id, message):
        self.conversations.add_assistant(profile_id, message)

    def chat(self, profile_id, message):
        """Send a message to the LLM and save the exchange on success."""
        profile = self.conversations.profiles.get(profile_id)
        history = self.conversations.history(profile.id)

        analysis = self.reasoning.analyze(
            message,
            profile_id=profile.id,
            profile={
                "display_name": profile.name,
                "system_prompt": profile.system_prompt,
            },
            history=history,
        )

        messages = self.conversations.messages(profile.id)
        messages.append({"role": "user", "content": message})

        response = self.llm.complete(messages)

        # Save only after a successful model response.
        self.conversations.add_user(profile.id, message)
        self.conversations.add_assistant(profile.id, response)

        return {
            "reasoning": analysis,
            "response": response,
        }
