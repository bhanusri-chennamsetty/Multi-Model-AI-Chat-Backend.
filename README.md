# Week 02 — Multi-model AI Chat Backend

## Overview
This practical builds an interactive command-line chat with an explicit provider selector, normalized results, local configuration checks, independent conversation objects, response fixtures, and simulated asynchronous streaming.

## Requirements
- Python 3.9 or later
- Python standard library only
- No API key is needed for the mock provider or tests

## Run the CLI
```bash
python chat_backend.py
```
Choose `mock`, `openai`, or `gemini`. The `mock` provider works offline. OpenAI and Gemini selections inspect their environment configuration locally before any possible network call. This practical does not send network requests; real provider adapters are intentionally not enabled.

To exit the chat, type `/exit`. Ctrl+C and end-of-input are also handled.

## Run the tests
```bash
python -m unittest -v
```

After running the tests, enter the observed result in `evaluation.csv`. Do not mark tests as passed unless they actually pass on your machine.

## Configuration
For a local configuration check only:
- OpenAI: set `OPENAI_API_KEY`
- Gemini: set `GEMINI_API_KEY`

Never commit real API keys to GitHub. Use environment variables and keep secrets out of screenshots and source control.

## Architecture and API-key boundary
```text
[User / CLI]
     |
     v
[Application server / chat backend]
     |  Holds provider selection, validation,
     |  conversation state and API-key access
     |
     +------> [OpenAI client] ------> [OpenAI API]
     |
     +------> [Gemini client] ------> [Gemini API]
```

**API key location:** In a deployed design, the application server holds the secret in a protected environment variable or secret manager. The CLI/client must never contain or expose the provider API key. The provider receives authentication from the server-side client over the provider connection.

## Included implementation coverage
1. Interactive CLI with provider selection and `/exit`.
2. Normalized result shape: `ok`, `text`, `error`.
3. Architecture boundary and API-key ownership documented above.
4. Local configuration inspection and clear missing-key errors before network access.
5. Unknown provider names are rejected explicitly.
6. Fixtures for valid text, empty text and exceptions.
7. Separate conversation objects with isolated message lists.
8. Async generator emits three chunks; collector combines chunks and reports interrupted streams with partial text.

## 2–3 key observations
- A provider selector should fail clearly for unsupported names rather than silently switching providers.
- API credentials belong on the application-server side, not in a client or public repository.
- Streaming failures can occur after partial output, so the UI should report the partial text and the interruption.

## Scope and limitation
This is a local, offline practical implementation. OpenAI and Gemini are represented by provider selection and configuration checks; no real API request is made. This avoids accidental charges and keeps the tests deterministic. The assignment's Sheet 5 may contain additional provider-specific instructions; compare this implementation with that sheet before final submission.
