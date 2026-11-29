import json
import tempfile
import unittest
from pathlib import Path

from conversation_engine import ConversationEngine
from plum_assistant import PlumAssistant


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
        self.app = PlumAssistant(conversations=conversations)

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


if __name__ == "__main__":
    unittest.main()
