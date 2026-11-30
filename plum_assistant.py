"""Integration layer for Plum AI conversation and reasoning engines."""

from conversation_engine import ConversationEngine
from reasoning_engine import ReasoningEngine
from llm_adapter import LLMAdapter
import re
from memory_engine import MemoryEngine


class PlumAssistant:
    VERSION = "0.2.0"

    def __init__(
        self,
        conversations=None,
        reasoning=None,
        llm=None,
        memory=None,
    ):
        self.conversations = conversations or ConversationEngine()
        self.reasoning = reasoning or ReasoningEngine()
        self.llm = llm or LLMAdapter()
        self.memory = memory or MemoryEngine()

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

    def _memory_command(self, profile_id, message):
        remember = re.match(
            r"^\s*запомни\s*:\s*(.+?)\s*=\s*(.+?)\s*$",
            message, re.IGNORECASE,
        )
        if remember:
            key, value = remember.groups()
            self.memory.remember(profile_id, key.strip(), value.strip())
            return f"Запомнил: {key.strip()}."

        forget = re.match(
            r"^\s*забудь\s*:\s*(.+?)\s*$",
            message, re.IGNORECASE,
        )
        if forget:
            key = forget.group(1).strip()
            if self.memory.forget(profile_id, key):
                return f"Забыл: {key}."
            return f"Не нашёл в памяти: {key}."

        if re.match(
            r"^\s*(что ты помнишь|что помнишь|покажи память)\s*\??\s*$",
            message.strip(), re.IGNORECASE,
        ):
            memories = self.memory.list_memories(profile_id)
            if not memories:
                return "Пока ничего не сохранено."
            return "Вот что я помню:\n" + "\n".join(
                f"- {key}: {value}" for key, value in memories.items()
            )

        return None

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

        memory_response = self._memory_command(profile.id, message)
        if memory_response is not None:
            self.conversations.add_user(profile.id, message)
            self.conversations.add_assistant(profile.id, memory_response)
            return {
                "reasoning": analysis,
                "response": memory_response,
            }

        messages = self.conversations.messages(profile.id)

        memories = self.memory.list_memories(profile.id)
        if memories:
            memory_text = "\\n".join(
                f"- {key}: {value}" for key, value in memories.items()
            )
            messages.insert(0, {
                "role": "system",
                "content": "Saved facts for this profile:\\n" + memory_text,
            })

        messages.append({"role": "user", "content": message})

        response = self.llm.complete(messages)

        # Save only after a successful model response.
        self.conversations.add_user(profile.id, message)
        self.conversations.add_assistant(profile.id, response)

        return {
            "reasoning": analysis,
            "response": response,
        }
