import json
import tempfile
import unittest
from pathlib import Path

from memory_engine import MemoryEngine, MemoryEngineError


class MemoryEngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.engine = MemoryEngine(Path(self.temp.name) / "memories.json")

    def tearDown(self):
        self.temp.cleanup()

    def test_remember_and_recall(self):
        self.engine.remember("vas", "language", "Russian")
        self.assertEqual(self.engine.recall("vas", "language"), "Russian")

    def test_profiles_are_isolated(self):
        self.engine.remember("vas", "name", "Vas")
        self.assertIsNone(self.engine.recall("dima", "name"))

    def test_update_existing_memory(self):
        self.engine.remember("vas", "city", "Paris")
        self.engine.remember("vas", "city", "Lyon")
        self.assertEqual(self.engine.recall("vas", "city"), "Lyon")

    def test_forget(self):
        self.engine.remember("vas", "key", "value")
        self.assertTrue(self.engine.forget("vas", "key"))
        self.assertFalse(self.engine.forget("vas", "key"))

    def test_list_memories(self):
        self.engine.remember("vas", "a", "1")
        self.assertEqual(self.engine.list_memories("vas"), {"a": "1"})

    def test_corrupt_storage_rejected(self):
        self.engine.path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(MemoryEngineError):
            self.engine.list_memories("vas")

    def test_empty_values_rejected(self):
        with self.assertRaises(ValueError):
            self.engine.remember("vas", "key", "")


if __name__ == "__main__":
    unittest.main()
