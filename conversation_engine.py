"""Persistent, isolated conversation histories for Plum AI."""

import argparse
import json
import os
import tempfile
from pathlib import Path
from typing import Any

from profiles import ProfileManager, ProfileNotFoundError


DEFAULT_STORAGE = Path.home() / ".plum-ai" / "conversations.json"


class ConversationError(Exception):
    """Base conversation engine error."""


class ConversationStorageError(ConversationError):
    """Invalid or inaccessible conversation storage."""


class ConversationEngine:
    VERSION = 1
    ALLOWED_ROLES = {"user", "assistant"}

    def __init__(
        self,
        storage_path: Path = DEFAULT_STORAGE,
        profiles_path: Path | None = None,
        max_turns: int = 20,
    ):
        if not isinstance(max_turns, int) or max_turns < 1:
            raise ValueError("max_turns must be a positive integer")

        self.storage_path = Path(storage_path)
        self.profiles = (
            ProfileManager(profiles_path)
            if profiles_path is not None
            else ProfileManager()
        )
        self.max_turns = max_turns

    def _load(self) -> dict[str, Any]:
        if not self.storage_path.exists():
            return {"version": self.VERSION, "profiles": {}}

        try:
            with self.storage_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError) as exc:
            raise ConversationStorageError(
                f"Cannot read conversation storage: {exc}"
            ) from exc

        if (
            not isinstance(data, dict)
            or data.get("version") != self.VERSION
            or not isinstance(data.get("profiles"), dict)
        ):
            raise ConversationStorageError(
                "Unsupported or invalid conversation storage format"
            )

        for profile_id, history in data["profiles"].items():
            if not isinstance(profile_id, str) or not isinstance(history, list):
                raise ConversationStorageError("Invalid profile history")

            for message in history:
                if (
                    not isinstance(message, dict)
                    or message.get("role") not in self.ALLOWED_ROLES
                    or not isinstance(message.get("content"), str)
                ):
                    raise ConversationStorageError("Invalid stored message")

        return data

    def _save(self, data: dict[str, Any]) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        temp_name = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.storage_path.parent,
                prefix=".conversations-",
                suffix=".tmp",
                delete=False,
            ) as file:
                temp_name = file.name
                json.dump(data, file, ensure_ascii=False, indent=2)
                file.write("\n")
                file.flush()
                os.fsync(file.fileno())

            os.replace(temp_name, self.storage_path)
            temp_name = None

            try:
                self.storage_path.chmod(0o600)
            except OSError:
                pass

        except OSError as exc:
            raise ConversationStorageError(
                f"Cannot save conversation storage: {exc}"
            ) from exc
        finally:
            if temp_name is not None:
                try:
                    os.unlink(temp_name)
                except OSError:
                    pass

    def history(self, profile_id: str) -> list[dict[str, str]]:
        profile = self.profiles.get(profile_id)
        data = self._load()
        return list(data["profiles"].get(profile.id, []))

    def messages(self, profile_id: str) -> list[dict[str, str]]:
        """Return the system prompt followed by the conversation history."""
        profile = self.profiles.get(profile_id)

        return [
            {"role": "system", "content": profile.system_prompt},
            *self.history(profile.id),
        ]

    def add_message(self, profile_id: str, role: str, content: str) -> None:
        profile = self.profiles.get(profile_id)

        if role not in self.ALLOWED_ROLES:
            raise ValueError("Only user and assistant messages can be stored")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Message content cannot be empty")

        data = self._load()
        history = data["profiles"].setdefault(profile.id, [])

        history.append({
            "role": role,
            "content": content,
        })

        # Keep at most max_turns user/assistant message pairs.
        data["profiles"][profile.id] = history[-self.max_turns * 2:]
        self._save(data)

    def add_user(self, profile_id: str, content: str) -> None:
        self.add_message(profile_id, "user", content)

    def add_assistant(self, profile_id: str, content: str) -> None:
        self.add_message(profile_id, "assistant", content)

    def reset(self, profile_id: str) -> None:
        profile = self.profiles.get(profile_id)
        data = self._load()
        data["profiles"].pop(profile.id, None)
        self._save(data)

    def list_profiles(self) -> list[dict[str, Any]]:
        result = []

        for profile in self.profiles.list_profiles():
            history = self.history(profile.id)
            result.append({
                "id": profile.id,
                "name": profile.name,
                "messages": len(history),
            })

        return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Plum AI conversation history manager"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List profiles and history sizes")

    show_parser = subparsers.add_parser("show", help="Show profile history")
    show_parser.add_argument("profile")

    reset_parser = subparsers.add_parser("reset", help="Reset one profile")
    reset_parser.add_argument("profile")
    reset_parser.add_argument(
        "--confirm",
        action="store_true",
        help="Confirm history deletion",
    )

    args = parser.parse_args()
    engine = ConversationEngine()

    try:
        if args.command == "list":
            for item in engine.list_profiles():
                print(
                    f'{item["id"]}: {item["name"]} '
                    f'({item["messages"]} messages)'
                )

        elif args.command == "show":
            for message in engine.history(args.profile):
                print(f'[{message["role"]}] {message["content"]}')

        elif args.command == "reset":
            if not args.confirm:
                parser.error("reset requires --confirm")

            engine.reset(args.profile)
            print(f"History reset: {args.profile}")

    except ProfileNotFoundError as exc:
        parser.error(str(exc))
    except ConversationError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
