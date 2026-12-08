"""
Week 02: Multi-model AI Chat Backend
A safe, offline-first CLI demonstration. No provider network calls are made.
"""
from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass, field
from typing import AsyncIterator, Callable


class LocalConfigurationError(RuntimeError):
    """Raised locally when provider configuration is incomplete."""


class UnknownProviderError(ValueError):
    """Raised when a provider name is not supported."""


@dataclass
class ChatMessage:
    role: str
    content: str


@dataclass
class Conversation:
    messages: list[ChatMessage] = field(default_factory=list)

    def add(self, role: str, content: str) -> None:
        self.messages.append(ChatMessage(role=role, content=content))


def normalize_result(text: str) -> dict:
    """Return one predictable response shape for all providers."""
    if not isinstance(text, str):
        raise TypeError("Provider response must be text.")
    cleaned = text.strip()
    if not cleaned:
        return {"ok": False, "text": "", "error": "Provider returned empty text."}
    return {"ok": True, "text": cleaned, "error": None}


def select_provider(name: str) -> str:
    """Validate provider name; never silently fall back."""
    if not isinstance(name, str):
        raise UnknownProviderError("Provider must be a string.")
    normalized = name.strip().lower()
    if normalized not in {"openai", "gemini", "mock"}:
        raise UnknownProviderError(
            f"Unknown provider '{name}'. Choose openai, gemini, or mock."
        )
    return normalized


def inspect_provider_configuration(provider: str, environ=None) -> dict:
    """
    Inspect configuration locally before any network call.
    This project intentionally does not perform network requests.
    """
    provider = select_provider(provider)
    env = os.environ if environ is None else environ

    if provider == "openai":
        key_present = bool(env.get("OPENAI_API_KEY", "").strip())
        if not key_present:
            raise LocalConfigurationError(
                "OpenAI is not configured: OPENAI_API_KEY is missing. "
                "Set it locally before enabling a real API request."
            )
        return {"provider": "openai", "configured": True}

    if provider == "gemini":
        key_present = bool(env.get("GEMINI_API_KEY", "").strip())
        if not key_present:
            raise LocalConfigurationError(
                "Gemini is not configured: GEMINI_API_KEY is missing. "
                "Set it locally before enabling a real API request."
            )
        return {"provider": "gemini", "configured": True}

    return {"provider": "mock", "configured": True}


class FixtureProvider:
    """Offline provider used to test valid, empty and exception responses."""
    def __init__(self, fixture: str):
        self.fixture = fixture

    def send(self, prompt: str) -> dict:
        if self.fixture == "exception":
            raise RuntimeError("Simulated provider failure.")
        if self.fixture == "empty":
            return normalize_result("")
        return normalize_result(f"Mock reply to: {prompt}")


async def simulated_stream(chunks, interrupt_after=None) -> AsyncIterator[str]:
    """Yield chunks asynchronously; optionally simulate an interrupted stream."""
    for index, chunk in enumerate(chunks):
        if interrupt_after is not None and index >= interrupt_after:
            raise RuntimeError("Stream interrupted.")
        await asyncio.sleep(0)
        yield chunk


async def collect_stream(chunks, interrupt_after=None) -> dict:
    pieces = []
    try:
        async for chunk in simulated_stream(chunks, interrupt_after):
            pieces.append(chunk)
        return normalize_result("".join(pieces))
    except Exception as exc:
        partial = "".join(pieces)
        return {
            "ok": False,
            "text": partial,
            "error": f"Streaming failed: {exc}",
        }


def get_reply(provider: str, prompt: str) -> dict:
    provider = select_provider(provider)
    if not prompt.strip():
        return normalize_result("")
    if provider in {"openai", "gemini"}:
        # Configuration is checked before any potential network integration.
        inspect_provider_configuration(provider)
        return {
            "ok": False,
            "text": "",
            "error": f"{provider.title()} network adapter is not enabled in this offline practical."
        }
    return normalize_result(f"Mock reply to: {prompt.strip()}")


def run_cli() -> None:
    print("Multi-model AI Chat Backend (offline practical)")
    print("Providers: mock, openai, gemini")
    provider = input("Choose provider: ").strip()
    try:
        provider = select_provider(provider)
    except UnknownProviderError as exc:
        print(f"Local error: {exc}")
        return

    if provider in {"openai", "gemini"}:
        try:
            inspect_provider_configuration(provider)
        except LocalConfigurationError as exc:
            print(f"Local configuration error: {exc}")
            return

    conversation = Conversation()
    print("Type a message. Enter /exit to quit.")
    while True:
        try:
            prompt = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if prompt.strip().lower() == "/exit":
            print("Goodbye.")
            break
        if not prompt.strip():
            print("Assistant: Please enter a non-empty message.")
            continue

        conversation.add("user", prompt)
        try:
            result = get_reply(provider, prompt)
        except (LocalConfigurationError, UnknownProviderError) as exc:
            print(f"Assistant: Local error: {exc}")
            continue
        if result["ok"]:
            print(f"Assistant: {result['text']}")
            conversation.add("assistant", result["text"])
        else:
            print(f"Assistant: {result['error']}")


if __name__ == "__main__":
    run_cli()
