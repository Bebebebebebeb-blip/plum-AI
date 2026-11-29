import unittest

from reasoning_engine import ReasoningEngine


class ReasoningTests(unittest.TestCase):

    def setUp(self):
        self.engine = ReasoningEngine()

    def test_greeting(self):
        result = self.engine.analyze("Привет, Плюм")
        self.assertEqual(result.intent, "greeting")

    def test_question(self):
        result = self.engine.analyze("Почему не работает интернет?")
        self.assertEqual(result.intent, "question")

    def test_command(self):
        result = self.engine.analyze("Открой настройки")
        self.assertEqual(result.intent, "command")

    def test_risky_command(self):
        result = self.engine.analyze("Удали файлы")
        self.assertTrue(result.needs_confirmation)

    def test_empty_message(self):
        with self.assertRaises(ValueError):
            self.engine.analyze("")

    def test_profile(self):
        result = self.engine.analyze(
            "Привет",
            profile_id="vas",
            profile={"display_name": "Вась"},
        )
        self.assertEqual(result.profile_id, "vas")

    def test_history(self):
        result = self.engine.analyze(
            "Как дела?",
            history=[
                {"role": "user", "content": "Привет"},
                {"role": "system", "content": "ignored"},
            ],
        )
        self.assertEqual(len(result.context["history"]), 1)


if __name__ == "__main__":
    unittest.main()
