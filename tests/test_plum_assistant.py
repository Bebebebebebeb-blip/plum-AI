import json
import tempfile
import unittest
from pathlib import Path

from conversation_engine import ConversationEngine
from plum_assistant import PlumAssistant
from memory_engine import MemoryEngine


class FakeLLM:
    def complete(self, messages):
        self.messages = messages
        return "Ответ модели"


class FailingLLM:
    def complete(self, messages):
        raise RuntimeError("Simulated network failure")


class PlumAssistantTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)

        profiles_path = root / "profiles.json"
        profiles_path.write_text(json.dumps({
            "vas": {
                "name": "Вась",
                "system_prompt": "Ты Plum."
            },
            "guest": {
                "name": "Гость",
                "system_prompt": "Ты помощник."
            }
        }, ensure_ascii=False), encoding="utf-8")

        conversations = ConversationEngine(
            storage_path=root / "history.json",
            profiles_path=profiles_path,
        )
        self.fake_llm = FakeLLM()
        self.app = PlumAssistant(
            conversations=conversations,
            llm=self.fake_llm,
            memory=MemoryEngine(root / 'memories.json'),
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_analyze_uses_profile(self):
        result = self.app.analyze("vas", "Привет")
        self.assertEqual(result.profile_id, "vas")
        self.assertEqual(result.context["profile"]["display_name"], "Вась")

    def test_user_message_is_saved(self):
        self.app.analyze("vas", "Привет")
        history = self.app.conversations.history("vas")
        self.assertEqual(history[-1]["content"], "Привет")
        self.assertEqual(history[-1]["role"], "user")

    def test_history_is_passed_to_reasoning(self):
        self.app.analyze("vas", "Привет")
        result = self.app.analyze("vas", "Как дела?")
        self.assertEqual(len(result.context["history"]), 1)
        self.assertEqual(
            result.context["history"][0]["content"],
            "Привет",
        )

    def test_profiles_are_isolated(self):
        self.app.analyze("vas", "Привет")
        self.app.analyze("guest", "Здравствуйте")
        self.assertEqual(len(self.app.conversations.history("vas")), 1)
        self.assertEqual(len(self.app.conversations.history("guest")), 1)

    def test_save_user_can_be_disabled(self):
        self.app.analyze("vas", "Привет", save_user=False)
        self.assertEqual(self.app.conversations.history("vas"), [])

    def test_assistant_response_is_saved(self):
        self.app.add_assistant("vas", "Привет!")
        history = self.app.conversations.history("vas")
        self.assertEqual(history[0]["role"], "assistant")

    def test_chat_sends_history_and_saves_exchange(self):
        self.app.analyze("vas", "Первое сообщение")
        result = self.app.chat("vas", "Второе сообщение")

        self.assertEqual(result["response"], "Ответ модели")
        self.assertEqual(self.fake_llm.messages[0]["role"], "system")
        self.assertEqual(
            self.fake_llm.messages[-1]["content"],
            "Второе сообщение",
        )

        history = self.app.conversations.history("vas")
        self.assertEqual(history[-2]["content"], "Второе сообщение")
        self.assertEqual(history[-1]["content"], "Ответ модели")

    def test_failed_llm_does_not_save_exchange(self):
        self.app.llm = FailingLLM()

        with self.assertRaises(RuntimeError):
            self.app.chat("vas", "Проверка")

        self.assertEqual(self.app.conversations.history("vas"), [])


    def test_remember_command(self):
        result = self.app.chat("vas", "Запомни: любимый цвет = синий")
        self.assertEqual(result["response"], "Запомнил: любимый цвет.")
        self.assertEqual(
            self.app.memory.recall("vas", "любимый цвет"), "синий"
        )

    def test_recall_command(self):
        self.app.memory.remember("vas", "город", "Париж")
        result = self.app.chat("vas", "Что ты помнишь?")
        self.assertIn("город: Париж", result["response"])

    def test_forget_command(self):
        self.app.memory.remember("vas", "город", "Париж")
        result = self.app.chat("vas", "Забудь: город")
        self.assertEqual(result["response"], "Забыл: город.")
        self.assertIsNone(self.app.memory.recall("vas", "город"))

    def test_memory_commands_do_not_call_llm(self):
        self.app.chat("vas", "Запомни: тест = работает")
        self.assertFalse(hasattr(self.fake_llm, "messages"))

    def test_memory_command_profiles_are_isolated(self):
        self.app.memory.remember("vas", "секрет", "значение")
        result = self.app.chat("guest", "Что ты помнишь?")
        self.assertEqual(result["response"], "Пока ничего не сохранено.")



if __name__ == "__main__":
    unittest.main()
