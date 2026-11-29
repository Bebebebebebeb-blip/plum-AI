import json
import tempfile
import unittest
from pathlib import Path

from conversation_engine import (
    ConversationEngine,
    ConversationStorageError,
)


class ConversationEngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)

        self.profiles_path = root / "profiles.json"
        self.storage_path = root / "data" / "conversations.json"

        self.profiles_path.write_text(
            json.dumps(
                {
                    "vas": {
                        "name": "Вась",
                        "system_prompt": "Prompt V",
                    },
                    "dima": {
                        "name": "Дима",
                        "system_prompt": "Prompt D",
                    },
                    "guest": {
                        "name": "Гость",
                        "system_prompt": "Prompt G",
                    },
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        self.engine = ConversationEngine(
            storage_path=self.storage_path,
            profiles_path=self.profiles_path,
            max_turns=2,
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_empty_history(self):
        self.assertEqual(self.engine.history("vas"), [])

    def test_system_prompt_is_first(self):
        messages = self.engine.messages("vas")
        self.assertEqual(messages[0]["role"], "system")
        self.assertEqual(messages[0]["content"], "Prompt V")

    def test_profile_histories_are_isolated(self):
        self.engine.add_user("vas", "Hello V")
        self.engine.add_user("dima", "Hello D")

        self.assertEqual(
            self.engine.history("vas")[0]["content"],
            "Hello V",
        )
        self.assertEqual(
            self.engine.history("dima")[0]["content"],
            "Hello D",
        )

    def test_history_survives_restart(self):
        self.engine.add_user("vas", "Hello")
        restarted = ConversationEngine(
            self.storage_path,
            self.profiles_path,
        )
        self.assertEqual(
            restarted.history("vas")[0]["content"],
            "Hello",
        )

    def test_history_limit(self):
        for index in range(3):
            self.engine.add_user("vas", f"User {index}")
            self.engine.add_assistant("vas", f"Assistant {index}")

        history = self.engine.history("vas")
        self.assertEqual(len(history), 4)
        self.assertEqual(history[0]["content"], "User 1")

    def test_reset_only_one_profile(self):
        self.engine.add_user("vas", "V")
        self.engine.add_user("dima", "D")

        self.engine.reset("vas")

        self.assertEqual(self.engine.history("vas"), [])
        self.assertEqual(
            self.engine.history("dima")[0]["content"],
            "D",
        )

    def test_system_role_cannot_be_stored(self):
        with self.assertRaises(ValueError):
            self.engine.add_message("vas", "system", "Override")

    def test_empty_message_rejected(self):
        with self.assertRaises(ValueError):
            self.engine.add_user("vas", "   ")

    def test_unknown_profile_rejected(self):
        with self.assertRaises(Exception):
            self.engine.history("unknown")

    def test_corrupt_storage_rejected(self):
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text("{broken", encoding="utf-8")

        with self.assertRaises(ConversationStorageError):
            self.engine.history("vas")


if __name__ == "__main__":
    unittest.main()
