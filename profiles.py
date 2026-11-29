import json
from pathlib import Path

PROFILES_FILE = Path(__file__).with_name("profiles.json")


def load_profiles():
    with PROFILES_FILE.open("r", encoding="utf-8") as file:
        profiles = json.load(file)

    if not isinstance(profiles, dict):
        raise ValueError("profiles.json должен содержать JSON-объект")

    return profiles


def get_profile(profile_id="guest"):
    profiles = load_profiles()
    if profile_id not in profiles:
        raise KeyError(f"Неизвестный профиль: {profile_id}")
    return profiles[profile_id]


if __name__ == "__main__":
    for profile_id, profile in load_profiles().items():
        print(f"{profile_id}: {profile['name']}")
