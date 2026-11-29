# Plum AI

**Plum AI** is a customizable voice assistant designed to run
with a lightweight audio endpoint on Yandex Station Lite 2
and an AI controller on an Android device using Termux.

The project aims to provide a modular, personal voice assistant
with custom wake-word activation, multiple user profiles,
speech recognition, AI responses and speech synthesis.

## Architecture

- **Station endpoint:** microphone capture, audio playback and LEDs.
- **Termux controller:** assistant runtime and local command handling.
- **Wake word:** local activation phrase detection.
- **STT:** speech-to-text processing.
- **LLM:** OpenRouter API integration.
- **TTS:** text-to-speech playback.
- **Profiles:** independent system prompts and conversation histories.

## User profiles

Each profile can have its own:
- Display name and aliases
- System prompt
- Conversation history
- Model configuration
- Voice preferences

Initial profiles:
- `vas` — Вась
- `dima` — Дима
- `guest` — Гость

## Current status

Early development.

Implemented prototype:
- Profile configuration in JSON
- Profile selection
- Alias matching
- Active profile persistence

Not implemented yet:
- Wake-word detection
- Speech recognition pipeline
- OpenRouter integration
- Text-to-speech
- Station audio transport
- Persistent conversation management

## Requirements

- Android with Termux
- Python 3
- Git
- GitHub CLI (`gh`)
- Rooted Yandex Station Lite 2 for hardware integration

## Initial setup

```bash
git clone https://github.com/OWNER/plum-ai.git
cd plum-ai
python profiles.py list
```

Replace `OWNER` with the repository owner's GitHub username.

## Security

Never commit:
- API keys or access tokens
- Personal conversation histories
- Local environment files
- Private credentials

Keep secrets in local configuration outside Git.

## Development principles

- Keep the station endpoint lightweight.
- Run AI orchestration on the Android controller.
- Keep local hardware commands separate from LLM output.
- Never execute arbitrary model-generated shell commands.
- Make hardware changes incrementally and test them.

## License

Not licensed for redistribution yet. All rights reserved by the
repository owner unless a license is added later.
