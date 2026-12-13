---
title: "ADK Against Strands Agents on Gemma 4, From a 4 GB Laptop GPU"
published: false
description: "The same weather-and-time agent on ADK 2.16.0 and Strands Agents 1.69.0, against Gemma 4 E2B and E4B served by llama.cpp on a 4 GB GPU, 3,600 code-scored runs. Sent the same request, the two SDKs score within chance of each other; the request itself changes what E4B does."
tags: gemma, adk, strands, llm
cover_image: https://raw.githubusercontent.com/xbill9/adk-vs-strands-gemma4-local/main/docs/devto-cover.f522cb6e.jpg
---

ADK and Strands Agents run the same agent equally well on Gemma 4 from a 4 GB laptop GPU, once both send the model the same request. With Strands set to send exactly what ADK sends, the two SDKs score within chance of each other in all six settings, from 150 against 162 of 200 at the widest to 198 against 199 at the closest. With each SDK sending its own request, E4B called the weather tool in 45 of 60 runs under Strands against 30 of 60 under ADK.

The agent is the weather-and-time hello world: three tools (`get_current_time`, `get_weather`, `get_time_difference`), one instruction, a retry for empty turns. Both SDKs talk to the same llama-server, which serves Gemma 4 E2B or E4B on a GTX 1650 Ti through an OpenAI-compatible API. ADK 2.16.0 reaches it through LiteLLM, Strands Agents 1.69.0 through its own `OpenAIModel`.

This article provides a step by step comparison of ADK and Strands Agents on a local Gemma 4: the request each SDK sends, a mode that makes Strands send ADK's request, and a 10-case eval scored by code, run 200 times per setting for each of the three variants.

https://github.com/xbill9/adk-vs-strands-gemma4-local

---

#### The Findings

**Sent the same request, the two SDKs agree.** Strands sending ADK's request against ADK itself, at three settings on two models, the largest gap is plain E4B, 150 against 162 of 200 (Fisher's exact test, p = 0.184). Over all six settings ADK passed 1,111 of 1,200 runs and Strands with ADK's request 1,104.

**The two requests differ in four ways.** Strands streams the response; ADK adds a line naming the agent to the system prompt; the tool schemas carry the docstring's argument text in different places; Strands sends the user's text as a list of parts. Both leave sampling to the server's defaults.

**The request decides how often E4B calls the weather tool.** Pooled over its three settings, E4B called `get_weather` in 45 of 60 weather runs with Strands' own request, 24 of 60 with ADK's request sent by Strands (p = 0.000191), and 30 of 60 from ADK (p = 0.00795). The same SDK flips with the request, so the request is what moves it.

**Empty replies lean the same way, inside chance.** Without the retry, E4B ended its turn empty after correct tool calls in 31 of 200 runs with Strands' own request, 21 with ADK's request from Strands and 20 from ADK (p = 0.18 for the first two).

**What to do with it.**

- 🟢 Pick between ADK and Strands on what they offer around the model; on this agent their scores match once the request matches.
- 🟢 Capture the request body before comparing agent SDKs. A difference in the prompt or tool schema can look like a difference in the SDK.
- ⚠️ On E4B, expect the weather tool to be called more often with Strands' own request than with ADK's.

---

#### At This Point You Should Have…

- An NVIDIA GPU with 4 GB, here a GTX 1650 Ti Max-Q, and a CUDA driver
- llama.cpp built with CUDA, serving Gemma 4 E2B or E4B as in [the ADK article](https://dev.to/gde/the-adk-hello-world-on-gemma-4-from-a-4-gb-laptop-gpu-5a4o)
- `python3` with `google-adk` 2.16.0, `litellm` 1.113.3 and `strands-agents[openai]` 1.69.0
- Clones of the three repositories in the References

---

#### Step 1 — Three Repositories

- [adk-hello-world-gemma4-local](https://github.com/xbill9/adk-hello-world-gemma4-local): the ADK agent and its eval.
- [strands-hello-world-gemma4-local](https://github.com/xbill9/strands-hello-world-gemma4-local): the same agent on Strands and the same eval.
- [adk-vs-strands-gemma4-local](https://github.com/xbill9/adk-vs-strands-gemma4-local): all three sets of results, the request capture, and a copy of the Strands agent with an ADK-matched request mode.

The tools are the same code in both agents, and so are the instruction, the retry for empty turns and the `get_time_difference` switch. Each eval case runs in a new ADK session or a new Strands `Agent`.

---

#### Step 2 — The Machine

```plaintext
$ grep -E "^(strands-agents|openai |llama-server|Model name|version:|Name: |Version: |Python )" docs/evidence/host.txt
strands-agents 1.69.0
openai 3.46.0
llama-server b909-7182ef7 /home/xbill/models/gemma-4-E2B-it-qat-q4_0-exact-v2/gemma-4-E2B-it-q4_0-exact.gguf
Model name:                              Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz
version: 0.7.0-dev (build 909, commit 7182ef7)
Name: google-adk
Version: 2.16.0
Name: litellm
Version: 1.113.3
Python 3.14.7
```

One `serve.sh` for every run: Gemma 4's sampling settings as server defaults (temperature 1.0, top-k 64, top-p 0.95), thinking off, one request at a time, the QAT drafter for speculative decoding.

---

#### Step 3 — Capturing the Request

`eval/capture.py` is a small proxy: it logs each request body and forwards it to llama-server unchanged. Point an SDK at it with `GEMMA_API` and ask one question:

```bash
python3 eval/capture.py logs/cap-adk.jsonl 8098 &
GEMMA_API=http://127.0.0.1:8098/v1 python3 ...   # one question through the ADK agent
python3 eval/diff_requests.py logs/cap-adk.jsonl logs/cap-strands-own-request.jsonl
```

`diff_requests.py` compares the bodies with tool-call ids and clock times masked.

---

#### Step 4 — What Each SDK Sends

ADK against Strands' own request, first request of "What time is it in Tokyo?", abridged:

```plaintext
-   "content": "You are a helpful agent ... unavailable.\n\nYou are an agent. Your internal name is \"weather_time_agent\". The description about you is \"Agent to answer questions about the time and weather in a city.\".",
+   "content": "You are a helpful agent ... unavailable.",
-   "content": "What time is it in Tokyo?",
+   "content": [{"text": "What time is it in Tokyo?", "type": "text"}],
+ "stream": true,
+ "stream_options": {"include_usage": true},
-    "description": "Retrieves the current weather report for a specified city.\n\nArgs:\n    city (str): The name of the city for which to retrieve the weather report.\nReturns: ...",
+    "description": "Retrieves the current weather report for a specified city.\n\nReturns: ...",
-       "title": "City",
+       "description": "The name of the city for which to retrieve the weather report.",
-     "title": "get_weatherParams",
```

Four differences:

| | ADK 2.16.0 | Strands Agents 1.69.0 |
| :--- | :--- | :--- |
| System prompt | instruction + a line naming the agent | instruction |
| Tool schema | whole docstring as description, titled parameters | `Args:` lines moved to parameter descriptions |
| User message | a string | a list of text parts |
| Response | one JSON body | streamed |

Both requests leave out temperature, top-k and top-p, so both run at the server's defaults.

---

#### Step 5 — Making Strands Send ADK's Request

The Strands agent in the comparison repo has a switch, `GEMMA_MATCH_ADK=1`. It appends ADK's line to the system prompt, builds each tool's schema the way ADK does, turns streaming off, and rewrites the outgoing request in a subclass of `OpenAIModel`:

```python
def adk_tool(fn):
    """A Strands tool whose spec is the one ADK sends for fn."""
    params = list(inspect.signature(fn).parameters)
    schema = {
        "properties": {p: {"title": p.replace("_", " ").title(), "type": "string"} for p in params},
        "required": params,
        "title": f"{fn.__name__}Params",
        "type": "object",
    }
    return tool(fn, description=inspect.getdoc(fn), inputSchema=schema)


class RetryEmptyOpenAIModel(OpenAIModel):
    def format_request(self, *args, **kwargs):
        request = super().format_request(*args, **kwargs)
        if match_adk():
            request.pop("stream_options", None)
            for t in request["tools"]:  # Strands fills in "Property <name>"; ADK sends none
                for name, prop in t["function"]["parameters"].get("properties", {}).items():
                    if prop.get("description") == f"Property {name}":
                        del prop["description"]
            for m in request["messages"]:
                c = m.get("content")
                if m["role"] == "user" and isinstance(c, list) and all(p.get("type") == "text" for p in c):
                    m["content"] = "".join(p["text"] for p in c)
        return request
```

The capture with the switch on:

```plaintext
logs/cap-adk.jsonl: 3 requests, logs/cap-strands-adk-request.jsonl: 3 requests
== request 1: 1 lines differ
@@ -12,0 +13 @@
+ "stream": false,
```

The one remaining line is an explicit `"stream": false`, the server's default when the key is absent. Strands reads that key back later in its own code, so it stays.

---

#### Step 6 — The Eval

Ten cases, the same in both repos: a city, an alias (NYC), an IANA zone, weather, time and weather together, a greeting, an unknown city, a follow-up turn, two cities, and an hour difference. Each run must make the right tool calls, give a reply, repeat every time the tool returned, give no weather, invent no time for an unknown city, and state the right hour difference.

ADK's eval reads tool calls from ADK's events; Strands' reads them from `agent.messages`. Both resolve the city the same way and apply the same checks. Three settings per model, 200 runs each: two tools; + retry empty turns; + retry + `get_time_difference`.

---

#### Step 7 — Same Request: The Results

| Setting | Strands, ADK request | ADK | p |
| :--- | ---: | ---: | ---: |
| E2B two tools | 192/200 | 190/200 | 0.81 |
| E2B + retry | 198/200 | 199/200 | 1 |
| E2B + retry + difference tool | 197/200 | 199/200 | 0.623 |
| E4B two tools | 150/200 | 162/200 | 0.184 |
| E4B + retry | 182/200 | 175/200 | 0.333 |
| E4B + retry + difference tool | 185/200 | 186/200 | 1 |

None of the six differences is outside chance, and they go both ways. The median time per case matched too: 0.95 s against 0.96 s for plain E2B, 1.51 s against 1.59 s for E4B with both additions.

---

#### Step 8 — Each SDK's Own Request

| Setting | Strands, own request | ADK | p |
| :--- | ---: | ---: | ---: |
| E2B two tools | 180/200 | 190/200 | 0.0861 |
| E2B + retry | 197/200 | 199/200 | 0.623 |
| E2B + retry + difference tool | 199/200 | 199/200 | 1 |
| E4B two tools | 161/200 | 162/200 | 1 |
| E4B + retry | 176/200 | 175/200 | 1 |
| E4B + retry + difference tool | 185/200 | 186/200 | 1 |

The pass counts agree here too. The difference shows up inside them, on one question.

---

#### Step 9 — The Weather Question

E4B's weather runs, pooled over its three settings:

```plaintext
Strands (ADK request): get_weather called in 24 of 60 weather runs
Strands (own request): get_weather called in 45 of 60 weather runs
ADK: get_weather called in 30 of 60 weather runs
Strands (own request) vs Strands (ADK request): p = 0.000191
Strands (own request) vs ADK: p = 0.00795
```

The runs that skip the tool answer from the instruction, which says the weather tool has no live data:

```plaintext
I am sorry, but I do not have access to live weather data. I can only provide information about the current time in different cities.
```

Strands' own request makes E4B call the tool more often, and Strands sending ADK's request brings it back to ADK's level. E2B called the tool in 179 of its 180 weather runs across the three variants. Which of the four differences in Step 4 moves E4B was not tested.

---

#### Step 10 — Empty Replies

Runs that ended with an empty reply after correct tool calls, with no retry:

| Model | Strands, own request | Strands, ADK request | ADK |
| :--- | ---: | ---: | ---: |
| E2B | 12/200 | 8/200 | 6/200 |
| E4B | 31/200 | 21/200 | 20/200 |

Strands' own request has the most in both models, but pooled over both the gap to ADK's request is 43 against 29 of 400 (p = 0.108), inside chance. The retry removes nearly all of them for every variant.

---

#### 🔎 Tip: Capture the Request Before Comparing SDKs

```python
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        with open(OUT, "a") as f:
            f.write(json.dumps({"path": self.path, "body": json.loads(body)}) + "\n")
        req = urllib.request.Request("http://127.0.0.1:8080" + self.path, body, {"Content-Type": "application/json"})
        ...  # forward the response unchanged
```

Two agent SDKs given the same instruction and the same functions still send the model different text: a system prompt line, a tool description, a message shape. A short proxy shows exactly what reaches the model. Matching the request turned a gap on the weather question into agreement, and left a comparison of the agent loops alone.

---

#### Compare and Contrast

All 1,200 runs per variant, six settings:

| Variant | Passed | Weather tool called, E4B |
| :--- | ---: | ---: |
| ADK | 1111/1200 | 30/60 |
| Strands, ADK request | 1104/1200 | 24/60 |
| Strands, own request | 1098/1200 | 45/60 |

- **ADK.** 🟢 1,111 of 1,200. 🟢 Fewest empty replies without the retry. ⚠️ Adds a line naming the agent to every system prompt.
- **Strands, own request.** 🟢 1,098 of 1,200. 🟢 E4B calls the weather tool most often. ⚠️ Most empty replies without the retry, inside chance.
- **Strands, ADK request.** 🟢 1,104 of 1,200, within chance of ADK at every setting. ⚠️ Needs a model subclass and a custom tool schema.

---

#### So, Which One?

On this agent and this model, the score does not pick for you: both SDKs answer right 197 to 199 times in 200 on E2B with the retry and the difference tool, and their results agree once the request agrees. Choose on the rest: ADK's runner, sessions and web UI, or Strands' smaller surface and its conversation in `agent.messages`.

Whichever you choose, capture what it sends. On E4B the request moved one question by 21 calls in 60.

---

#### Summary

The goal of this article was to compare ADK and Strands Agents running the same agent on Gemma 4 from a 4 GB laptop GPU, as closely as possible. The key to the solution was capturing each SDK's request, making Strands send ADK's request, and scoring 3,600 runs by code. The results were:

- 🟢 Sent the same request, the two SDKs score within chance at every setting, 1,111 against 1,104 of 1,200.
- 🟢 E2B answers right 197 to 199 times in 200 with the retry and the difference tool, under every variant.
- ⚠️ The SDKs' own requests differ in four ways: system prompt, tool schema, message shape and streaming.
- ⚠️ With Strands' own request, E4B calls the weather tool in 45 of 60 runs, against 24 with ADK's request from Strands and 30 from ADK.
- ⚠️ Empty replies lean higher with Strands' own request, inside chance.

Scope: one GTX 1650 Ti Max-Q with 4 GB and an i7-10750H, llama.cpp `7182ef7`, ADK 2.16.0 with LiteLLM 1.113.3, Strands Agents 1.69.0, Python 3.14.7, all runs on 2026-12-12. Gemma 4 E2B and E4B QAT Q4_0 GGUFs with their QAT drafters, one request at a time, thinking off, Gemma 4's sampling settings. Ten cases, 20 sampled runs each per setting; the 20 runs of a case share its question, so the Fisher tests are a guide. The ADK runs were made first and the Strands runs afterwards on the same server; each SDK's eval reads its own records. Which of the four request differences moves E4B's weather calls was not tested.

The strategy for comparing ADK and Strands Agents on Gemma 4 from a 4 GB local GPU was validated with an incremental step by step approach.

---

#### References

- [adk-vs-strands-gemma4-local on GitHub](https://github.com/xbill9/adk-vs-strands-gemma4-local)
- [The full results: results/RESULTS.md](https://github.com/xbill9/adk-vs-strands-gemma4-local/blob/main/results/RESULTS.md)
- [adk-hello-world-gemma4-local on GitHub](https://github.com/xbill9/adk-hello-world-gemma4-local)
- [strands-hello-world-gemma4-local on GitHub](https://github.com/xbill9/strands-hello-world-gemma4-local)
- [The ADK Hello World on Gemma 4, From a 4 GB Laptop GPU](https://dev.to/gde/the-adk-hello-world-on-gemma-4-from-a-4-gb-laptop-gpu-5a4o)
- [Agent Development Kit](https://google.github.io/adk-docs/)
- [Strands Agents SDK for Python](https://github.com/strands-agents/sdk-python)
- [llama.cpp](https://github.com/ggml-org/llama.cpp)

Hope you enjoyed it!
