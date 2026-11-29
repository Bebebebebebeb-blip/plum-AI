# Plum AI Profile Engine

Version: 0.1

## Purpose

The profile engine loads persona configurations from `profiles.json`.
It does not make network requests and does not depend on OpenRouter.

## Profile format

Each profile has:

- `name`: display name
- `system_prompt`: instructions passed to the AI model
- `aliases`: optional alternative names

Example:

```json
{
  "vas": {
    "name": "Вась",
    "system_prompt": "Ты Plum AI...",
    "aliases": ["вася"]
  }
}
```

## Python API

```python
from profiles import ProfileManager

manager = ProfileManager()

profile = manager.get("Вась")
prompt = manager.get_system_prompt("vas")
```

## CLI

```bash
python profiles.py
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Design boundaries

The profile engine only manages profile configuration.
Conversation history, speech recognition, text-to-speech and LLM
network requests belong to separate components.
