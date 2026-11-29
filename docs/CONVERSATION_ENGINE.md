# Plum AI Conversation Engine

Version: 0.1

## Purpose

Stores separate conversation histories for each configured profile.

The engine uses the existing `ProfileManager` and does not make network
requests or call an LLM.

## Storage

Default location:

`~/.plum-ai/conversations.json`

The storage file contains a version number and a separate message list
for each profile ID. It is written atomically and receives restrictive
file permissions where supported.

Do not commit this file: it may contain private conversation content.

## Python API

```python
from conversation_engine import ConversationEngine

engine = ConversationEngine()

engine.add_user("vas", "Привет")
messages = engine.messages("vas")

# After receiving an answer from an LLM:
engine.add_assistant("vas", "Ответ")

# Clear only this profile:
engine.reset("vas")
```

`messages()` returns the system prompt first, followed by stored
user/assistant messages. The system prompt is loaded from profiles.json
and is not stored in conversation history.

## History limit

The default limit is 20 user/assistant message pairs per profile.
Older messages are discarded when the limit is exceeded.

## CLI

```bash
python conversation_engine.py list
python conversation_engine.py show vas
python conversation_engine.py reset vas --confirm
```

Reset requires an explicit confirmation flag.

## Boundaries

This component does not implement speech recognition, text-to-speech,
wake-word detection, network requests or LLM integration.

It is intended for a single local process. Concurrent writers are not
currently coordinated.
