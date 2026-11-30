import json
import os
import tempfile
from pathlib import Path


class MemoryEngineError(Exception):
    pass


class MemoryEngine:
    VERSION = 1

    def __init__(self, path=None):
        self.path = Path(path or Path.home() / ".plum-ai" / "memories.json")
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _load(self):
        if not self.path.exists():
            return {"version": self.VERSION, "profiles": {}}

        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise MemoryEngineError("Memory storage is unreadable") from exc

        if (
            not isinstance(data, dict)
            or data.get("version") != self.VERSION
            or not isinstance(data.get("profiles"), dict)
        ):
            raise MemoryEngineError("Invalid memory storage format")

        return data

    def _save(self, data):
        fd, temporary = tempfile.mkstemp(
            prefix=".memories-", dir=str(self.path.parent)
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
                file.write("\n")
            os.chmod(temporary, 0o600)
            os.replace(temporary, self.path)
            os.chmod(self.path, 0o600)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    @staticmethod
    def _validate(profile_id, key):
        if not isinstance(profile_id, str) or not profile_id.strip():
            raise ValueError("profile_id must be a non-empty string")
        if not isinstance(key, str) or not key.strip():
            raise ValueError("key must be a non-empty string")

    def remember(self, profile_id, key, value):
        self._validate(profile_id, key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError("value must be a non-empty string")

        data = self._load()
        profile = data["profiles"].setdefault(profile_id, {})
        profile[key] = value
        self._save(data)

    def recall(self, profile_id, key, default=None):
        self._validate(profile_id, key)
        return self._load()["profiles"].get(profile_id, {}).get(key, default)

    def list_memories(self, profile_id):
        if not isinstance(profile_id, str) or not profile_id.strip():
            raise ValueError("profile_id must be a non-empty string")
        return dict(self._load()["profiles"].get(profile_id, {}))

    def forget(self, profile_id, key):
        self._validate(profile_id, key)
        data = self._load()
        profile = data["profiles"].get(profile_id, {})
        if key not in profile:
            return False
        del profile[key]
        if not profile:
            data["profiles"].pop(profile_id, None)
        self._save(data)
        return True
