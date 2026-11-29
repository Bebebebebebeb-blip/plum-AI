# Plum Assistant Integration

Version: 0.1.0

`PlumAssistant` connects `ConversationEngine` and `ReasoningEngine`.

## Message flow

1. Resolve the requested profile.
2. Load that profile's conversation history.
3. Pass the profile and history to `ReasoningEngine`.
4. Save the user message after successful analysis.
5. Return the `ReasoningResult`.

Assistant responses can be stored with `add_assistant()`.

Use `save_user=False` when analysis must not modify conversation history.

## Current limitations

- No LLM or network requests are made.
- No tools or device commands are executed.
- Reasoning is deterministic and rule-based.
- Profile data is limited to existing `name` and `system_prompt` fields.
