"""Profile loading and resolution for Plum AI."""

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any


PROFILES_FILE = Path(__file__).with_name("profiles.json")


class ProfileError(Exception):
    """Base exception for profile-related errors."""


class ProfileNotFoundError(ProfileError):
    """Raised when a requested profile does not exist."""


class ProfileValidationError(ProfileError):
    """Raised when profile configuration is invalid."""


@dataclass(frozen=True)
class Profile:
    id: str
    name: str
    system_prompt: str
    aliases: tuple[str, ...] = ()

    @classmethod
    def from_dict(cls, profile_id: str, data: Any) -> "Profile":
        if not isinstance(data, dict):
            raise ProfileValidationError(
                f"Profile '{profile_id}' must be an object"
            )

        name = data.get("name", profile_id)
        prompt = data.get("system_prompt")

        if not isinstance(name, str) or not name.strip():
            raise ProfileValidationError(
                f"Profile '{profile_id}' has an invalid name"
            )

        if not isinstance(prompt, str) or not prompt.strip():
            raise ProfileValidationError(
                f"Profile '{profile_id}' has an invalid system_prompt"
            )

        aliases = data.get("aliases", [])

        if not isinstance(aliases, list) or not all(
            isinstance(alias, str) and alias.strip()
            for alias in aliases
        ):
            raise ProfileValidationError(
                f"Profile '{profile_id}' has invalid aliases"
            )

        return cls(
            id=profile_id,
            name=name.strip(),
            system_prompt=prompt.strip(),
            aliases=tuple(aliases),
        )


class ProfileManager:
    def __init__(self, path: Path = PROFILES_FILE):
        self.path = Path(path)
        self._profiles: dict[str, Profile] = {}
        self.reload()

    def reload(self) -> None:
        try:
            with self.path.open("r", encoding="utf-8") as file:
                raw = json.load(file)
        except FileNotFoundError as exc:
            raise ProfileValidationError(
                f"Profiles file not found: {self.path}"
            ) from exc
        except json.JSONDecodeError as exc:
            raise ProfileValidationError(
                f"Invalid JSON: {exc}"
            ) from exc

        if not isinstance(raw, dict) or not raw:
            raise ProfileValidationError(
                "profiles.json must contain a non-empty object"
            )

        profiles = {}

        for profile_id, data in raw.items():
            if not isinstance(profile_id, str) or not profile_id.strip():
                raise ProfileValidationError("Invalid profile ID")

            profiles[profile_id] = Profile.from_dict(profile_id, data)

        self._profiles = profiles

    def list_profiles(self) -> list[Profile]:
        return list(self._profiles.values())

    def get(self, identifier: str) -> Profile:
        if not isinstance(identifier, str) or not identifier.strip():
            raise ProfileNotFoundError("Empty profile identifier")

        query = identifier.strip().casefold()

        for profile in self._profiles.values():
            candidates = (
                profile.id,
                profile.name,
                *profile.aliases,
            )

            if any(candidate.casefold() == query for candidate in candidates):
                return profile

        raise ProfileNotFoundError(
            f"Unknown profile: {identifier}"
        )

    def get_system_prompt(self, identifier: str) -> str:
        return self.get(identifier).system_prompt


def load_profiles() -> dict[str, dict[str, Any]]:
    """Backward-compatible function returning the original JSON structure."""
    manager = ProfileManager()
    result = {}

    for profile in manager.list_profiles():
        result[profile.id] = {
            "name": profile.name,
            "system_prompt": profile.system_prompt,
            "aliases": list(profile.aliases),
        }

    return result


def get_profile(profile_id: str = "guest") -> dict[str, Any]:
    """Backward-compatible profile lookup."""
    profile = ProfileManager().get(profile_id)

    return {
        "name": profile.name,
        "system_prompt": profile.system_prompt,
        "aliases": list(profile.aliases),
    }


def main() -> None:
    manager = ProfileManager()

    print("Plum AI profiles:")
    for profile in manager.list_profiles():
        print(f"  {profile.id}: {profile.name}")


if __name__ == "__main__":
    main()
