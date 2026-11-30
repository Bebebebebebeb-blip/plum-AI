# Plum AI Memory Engine

Memory is stored separately from conversation history in
`~/.plum-ai/memories.json`. Each profile has an isolated memory namespace.
The storage file is written atomically with restrictive file permissions.

Memory is explicit: ordinary conversation does not automatically create facts.

Commands:
- `Запомни: ключ = значение`
- `Что ты помнишь?`
- `Забудь: ключ`

Memory commands are handled locally and do not call the LLM.
Saved facts for the active profile are added to the LLM system context.
