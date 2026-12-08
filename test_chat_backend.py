import asyncio
import unittest

from chat_backend import (
    Conversation, FixtureProvider, LocalConfigurationError,
    UnknownProviderError, collect_stream, inspect_provider_configuration,
    normalize_result, select_provider,
)


class ProviderAndConfigurationTests(unittest.TestCase):
    def test_known_providers(self):
        self.assertEqual(select_provider(" OpenAI "), "openai")
        self.assertEqual(select_provider("GEMINI"), "gemini")
        self.assertEqual(select_provider("mock"), "mock")

    def test_unknown_provider_rejected(self):
        with self.assertRaises(UnknownProviderError):
            select_provider("claude")

    def test_openai_missing_key_is_local_error(self):
        with self.assertRaisesRegex(LocalConfigurationError, "OPENAI_API_KEY"):
            inspect_provider_configuration("openai", environ={})

    def test_gemini_missing_key_is_local_error(self):
        with self.assertRaisesRegex(LocalConfigurationError, "GEMINI_API_KEY"):
            inspect_provider_configuration("gemini", environ={})

    def test_configured_keys_are_detected(self):
        self.assertTrue(inspect_provider_configuration(
            "openai", environ={"OPENAI_API_KEY": "test-key"})["configured"])
        self.assertTrue(inspect_provider_configuration(
            "gemini", environ={"GEMINI_API_KEY": "test-key"})["configured"])


class ResponseFixtureTests(unittest.TestCase):
    def test_valid_text_fixture(self):
        result = FixtureProvider("valid").send("hello")
        self.assertEqual(result, {
            "ok": True, "text": "Mock reply to: hello", "error": None
        })

    def test_empty_text_fixture(self):
        result = FixtureProvider("empty").send("hello")
        self.assertFalse(result["ok"])
        self.assertEqual(result["text"], "")
        self.assertIn("empty", result["error"].lower())

    def test_exception_fixture(self):
        with self.assertRaisesRegex(RuntimeError, "Simulated provider failure"):
            FixtureProvider("exception").send("hello")

    def test_normalization_trims_text(self):
        self.assertEqual(normalize_result("  answer  ")["text"], "answer")


class ConversationTests(unittest.TestCase):
    def test_two_conversations_are_independent(self):
        first = Conversation()
        second = Conversation()
        first.add("user", "First conversation")
        first.add("assistant", "First reply")
        second.add("user", "Second conversation")

        self.assertEqual(len(first.messages), 2)
        self.assertEqual(len(second.messages), 1)
        self.assertEqual(first.messages[0].content, "First conversation")
        self.assertEqual(second.messages[0].content, "Second conversation")
        self.assertIsNot(first.messages, second.messages)


class StreamingTests(unittest.TestCase):
    def test_three_chunks_are_combined(self):
        result = asyncio.run(collect_stream(["Hello", " ", "world"]))
        self.assertTrue(result["ok"])
        self.assertEqual(result["text"], "Hello world")

    def test_interrupted_stream_reports_partial_text(self):
        result = asyncio.run(collect_stream(
            ["part-1", "part-2", "part-3"], interrupt_after=2
        ))
        self.assertFalse(result["ok"])
        self.assertEqual(result["text"], "part-1part-2")
        self.assertIn("interrupted", result["error"].lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
