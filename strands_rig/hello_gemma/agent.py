"""The ADK hello world agent rebuilt on Strands Agents, against Gemma 4 served on the local GPU by llama.cpp
(./serve.sh e2b|e4b). Same tools, same instruction and the same switches as adk-hello-world-gemma4-local;
Strands reaches llama-server's OpenAI-compatible endpoint through its own OpenAIModel.
    GEMMA_MODEL   gemma-4-e2b (default) or gemma-4-e4b, the alias serve.sh gives the server
    GEMMA_API     http://127.0.0.1:8080/v1
    GEMMA_RETRY_EMPTY  1 (default): ask again, up to twice, when a turn comes back with no text and no tool call;
                  0 turns the retry off.
    GEMMA_DIFF_TOOL  1 (default): also offer get_time_difference; 0 leaves the hello world's two tools.
    GEMMA_MATCH_ADK  1 (default): send llama-server the request ADK sends - no streaming, ADK's system prompt
                  (the instruction plus ADK's line naming the agent), ADK's tool schemas (whole docstring as the
                  description, titled parameters with no descriptions) and the user's text as a plain string.
                  0 sends Strands' own request.
"""

import inspect
import os

from strands import Agent, tool
from strands.models.openai import OpenAIModel

from . import tools as t

INSTRUCTION = (
    "You are a helpful agent who can answer questions about the current "
    "time in supported cities. The weather tool does not have a live data "
    "provider; clearly tell users when weather data is unavailable."
)


NAME = "weather_time_agent"
DESCRIPTION = "Agent to answer questions about the time and weather in a city."
# What ADK 2.16.0 appends to the instruction (captured from its request with eval/capture.py).
ADK_IDENTITY = (
    f'\n\nYou are an agent. Your internal name is "{NAME}". '
    f'The description about you is "{DESCRIPTION}".'
)


def match_adk() -> bool:
    return os.environ.get("GEMMA_MATCH_ADK", "1") == "1"


def adk_tool(fn):
    """A Strands tool whose spec is the one ADK sends for fn."""
    params = list(inspect.signature(fn).parameters)
    schema = {
        "properties": {
            p: {"title": p.replace("_", " ").title(), "type": "string"} for p in params
        },
        "required": params,
        "title": f"{fn.__name__}Params",
        "type": "object",
    }
    return tool(fn, description=inspect.getdoc(fn), inputSchema=schema)


class RetryEmptyOpenAIModel(OpenAIModel):
    """OpenAIModel that asks again when the model returns an empty turn: no text and no tool call."""

    async def stream(self, *args, **kwargs):
        tries = 3 if os.environ.get("GEMMA_RETRY_EMPTY", "1") == "1" else 1
        for attempt in range(tries):
            events = [e async for e in super().stream(*args, **kwargs)]
            said = any(
                (
                    e.get("contentBlockDelta", {}).get("delta", {}).get("text") or ""
                ).strip()
                or "toolUse" in e.get("contentBlockStart", {}).get("start", {})
                for e in events
            )
            if said or attempt == tries - 1:
                for e in events:
                    yield e
                return

    def format_request(self, *args, **kwargs):
        request = super().format_request(*args, **kwargs)
        if match_adk():
            request.pop("stream_options", None)
            for t in request[
                "tools"
            ]:  # Strands fills in "Property <name>"; ADK sends none
                for name, prop in (
                    t["function"]["parameters"].get("properties", {}).items()
                ):
                    if prop.get("description") == f"Property {name}":
                        del prop["description"]
            for m in request["messages"]:
                c = m.get("content")
                if (
                    m["role"] == "user"
                    and isinstance(c, list)
                    and all(p.get("type") == "text" for p in c)
                ):
                    m["content"] = "".join(p["text"] for p in c)
        return request


def make_agent(**kwargs) -> Agent:
    """A new agent with an empty conversation; kwargs go to strands.Agent (e.g. callback_handler=None)."""
    fns = [t.get_weather, t.get_current_time]
    if os.environ.get("GEMMA_DIFF_TOOL", "1") == "1":
        fns.append(t.get_time_difference)
    model = RetryEmptyOpenAIModel(
        client_args={
            "base_url": os.environ.get("GEMMA_API", "http://127.0.0.1:8080/v1"),
            "api_key": "local",  # llama-server checks no key; the OpenAI client needs one set
        },
        model_id=os.environ.get("GEMMA_MODEL", "gemma-4-e2b"),
        **({"stream": False} if match_adk() else {}),
    )
    return Agent(
        name=NAME,
        description=DESCRIPTION,
        model=model,
        system_prompt=INSTRUCTION + (ADK_IDENTITY if match_adk() else ""),
        tools=[(adk_tool if match_adk() else tool)(f) for f in fns],
        **kwargs,
    )
