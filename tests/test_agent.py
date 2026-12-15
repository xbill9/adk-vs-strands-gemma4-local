"""Offline tests of strands_rig/hello_gemma/agent.py: the empty-turn retry, the ADK-shaped request and the
tool list. No model, no server."""

import asyncio
import os
import sys
import unittest
from unittest import mock

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "strands_rig")
)
from strands.models.openai import OpenAIModel  # noqa: E402

from hello_gemma import agent as A  # noqa: E402
from hello_gemma import tools as t  # noqa: E402

EMPTY = [{"messageStart": {"role": "assistant"}}, {"messageStop": {}}]
TEXT = [{"contentBlockDelta": {"delta": {"text": "It is 9:00 in Tokyo."}}}]
BLANK_TEXT = [{"contentBlockDelta": {"delta": {"text": "  \n"}}}]
TOOL = [{"contentBlockStart": {"start": {"toolUse": {"name": "get_current_time"}}}}]


def model():
    return A.RetryEmptyOpenAIModel(
        client_args={"base_url": "http://127.0.0.1:9/v1", "api_key": "local"},
        model_id="gemma-4-e2b",
    )


def run(turns, retry="1"):
    """Drive the model against a stand-in OpenAIModel.stream that plays one scripted turn per call."""
    calls = []

    async def stream(self, *args, **kwargs):
        calls.append(1)
        for e in turns[len(calls) - 1]:
            yield e

    async def collect():
        return [e async for e in model().stream([])]

    with (
        mock.patch.object(OpenAIModel, "stream", stream),
        mock.patch.dict(os.environ, {"GEMMA_RETRY_EMPTY": retry}),
    ):
        return asyncio.run(collect()), len(calls)


class Retry(unittest.TestCase):
    def test_text_on_first_try_is_passed_through(self):
        self.assertEqual(run([TEXT]), (TEXT, 1))

    def test_tool_call_counts_as_a_reply(self):
        self.assertEqual(run([TOOL]), (TOOL, 1))

    def test_empty_turn_is_asked_again(self):
        self.assertEqual(run([EMPTY, TEXT]), (TEXT, 2))

    def test_whitespace_only_text_is_empty(self):
        self.assertEqual(run([BLANK_TEXT, TOOL]), (TOOL, 2))

    def test_three_empty_turns_return_the_last(self):
        self.assertEqual(run([EMPTY, EMPTY, EMPTY]), (EMPTY, 3))

    def test_retry_off_asks_once(self):
        self.assertEqual(run([EMPTY, TEXT], retry="0"), (EMPTY, 1))


def specs(match="1"):
    """The tool specs the agent registers (and sends), at GEMMA_MATCH_ADK=match."""
    with mock.patch.dict(os.environ, {"GEMMA_MATCH_ADK": match}):
        reg = A.make_agent(callback_handler=None).tool_registry
        return {s["name"]: s for s in reg.get_all_tool_specs()}


def request(match):
    """The request body the rig would send for one user turn, at GEMMA_MATCH_ADK=match."""
    spec = specs(match)["get_current_time"]
    with mock.patch.dict(os.environ, {"GEMMA_MATCH_ADK": match}):
        return model().format_request(
            [{"role": "user", "content": [{"text": "What time is it in Tokyo?"}]}],
            [spec],
            A.INSTRUCTION,
        )


class AdkRequest(unittest.TestCase):
    def test_adk_shape(self):
        r = request("1")
        self.assertNotIn("stream_options", r)
        user = [m for m in r["messages"] if m["role"] == "user"]
        self.assertEqual(user[0]["content"], "What time is it in Tokyo?")
        props = r["tools"][0]["function"]["parameters"]["properties"]
        self.assertEqual(props, {"city": {"title": "City", "type": "string"}})

    def test_strands_own_shape_is_left_alone(self):
        r = request("0")
        user = [m for m in r["messages"] if m["role"] == "user"]
        self.assertIsInstance(user[0]["content"], list)
        props = r["tools"][0]["function"]["parameters"]["properties"]
        self.assertEqual(
            props["city"]["description"],
            "The name of the city for which to retrieve the current time.",
        )

    def test_adk_tool_description_is_the_whole_docstring(self):
        import inspect

        spec = specs()["get_time_difference"]
        self.assertEqual(spec["description"], inspect.getdoc(t.get_time_difference))
        self.assertEqual(spec["inputSchema"]["json"]["required"], ["city_a", "city_b"])


class Tools(unittest.TestCase):
    def names(self, diff):
        with mock.patch.dict(os.environ, {"GEMMA_DIFF_TOOL": diff}):
            return sorted(A.make_agent(callback_handler=None).tool_names)

    def test_difference_tool_on_by_default(self):
        self.assertEqual(
            self.names("1"),
            ["get_current_time", "get_time_difference", "get_weather"],
        )

    def test_difference_tool_off(self):
        self.assertEqual(self.names("0"), ["get_current_time", "get_weather"])


if __name__ == "__main__":
    unittest.main()
