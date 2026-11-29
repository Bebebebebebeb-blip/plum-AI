# Plum AI — LLM Adapter

Version: 0.1.0

## Purpose

Connects Plum Assistant to OpenRouter Chat Completions.

## Configuration

Environment variables:

- `OPENROUTER_API_KEY` — API key (required).
- `OPENROUTER_MODEL` — model slug (default: `openrouter/free`).

The key must never be committed to Git or placed in source files.

## Flow

1. PlumAssistant resolves the profile.
2. ReasoningEngine analyzes the message and current history.
3. ConversationEngine prepares system prompt and previous messages.
4. LLMAdapter sends the request to OpenRouter.
5. On success, the user message and assistant response are saved.
6. On request failure, the exchange is not saved.

## Example

```python
from plum_assistant import PlumAssistant

assistant = PlumAssistant()
result = assistant.chat("vas", "Привет")
print(result["response"])
```

## Limitations

- Uses non-streaming Chat Completions.
- Does not execute tools or device commands.
- No automatic retries.
- Uses the `openrouter/free` model route by default.
- Network access and a valid API key are required.
