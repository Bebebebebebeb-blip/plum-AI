import json
import tempfile
import unittest
from pathlib import Path

from profiles import (
    ProfileManager,
    ProfileNotFoundError,
    ProfileValidationError,
    get_profile,
)


class ProfileManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "profiles.json"
        self.path.write_text(
            json.dumps(
                {
                    "vas": {
                        "name": "Вась",
                        "system_prompt": "Prompt A",
                        "aliases": ["вася"],
                    },
                    "guest": {
                        "name": "Гость",
                        "system_prompt": "Prompt B",
                    },
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        self.manager = ProfileManager(self.path)

    def tearDown(self):
        self.temp.cleanup()

    def test_list_profiles(self):
        self.assertEqual(len(self.manager.list_profiles()), 2)

    def test_lookup_by_id(self):
        self.assertEqual(self.manager.get("vas").name, "Вась")

    def test_lookup_by_name(self):
        self.assertEqual(self.manager.get("Гость").id, "guest")

    def test_lookup_by_alias(self):
        self.assertEqual(self.manager.get("вася").id, "vas")

    def test_system_prompt(self):
        self.assertEqual(
            self.manager.get_system_prompt("vas"),
            "Prompt A",
        )

    def test_unknown_profile(self):
        with self.assertRaises(ProfileNotFoundError):
            self.manager.get("unknown")

    def test_invalid_profile(self):
        self.path.write_text('{"bad": {"name": "Broken"}}', encoding="utf-8")
        with self.assertRaises(ProfileValidationError):
            self.manager.reload()

    def test_backward_compatibility(self):
        profile = get_profile("guest")
        self.assertEqual(profile["name"], "Гость")


if __name__ == "__main__":
    unittest.main()
