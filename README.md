# ADK against Strands Agents on Gemma 4, from a 4 GB laptop GPU

The same weather-and-time hello world agent on two agent SDKs, against the same Gemma 4 E2B and E4B on the same llama-server (a 4 GB GTX 1650 Ti, QAT Q4_0 weights with QAT drafters for speculative decoding), scored by the same 10-case eval.

- ADK: [adk-hello-world-gemma4-local](https://github.com/xbill9/adk-hello-world-gemma4-local), ADK 2.16.0 through LiteLLM.
- Strands: [strands-hello-world-gemma4-local](https://github.com/xbill9/strands-hello-world-gemma4-local), Strands Agents 1.69.0 through its `OpenAIModel`.

This repo holds the comparison: the results of all three, the Strands agent with an ADK-matched request mode (`strands_rig/`), the request capture, and the reports.

The Strands agent in `strands_rig/` can send llama-server the request ADK sends (`GEMMA_MATCH_ADK=1`, its default here), so the comparison isolates the agent loop. `eval/capture.py` sits between an SDK and the server and logs each request body; with the match on, Strands' requests are identical to ADK's apart from an explicit `"stream": false`, which is the server's default. With `GEMMA_MATCH_ADK=0` Strands sends its own request, which differs from ADK's in four ways:

- it streams the response;
- its system prompt is the instruction alone, where ADK appends *You are an agent. Your internal name is "weather_time_agent". The description about you is "…".*;
- its tool schemas move each argument's docstring line into the parameter's description, where ADK sends the whole docstring as the tool description and titled parameters with no description;
- it sends the user's text as a list of parts, where ADK sends a string.

Neither SDK sends sampling parameters, so both run at the server's defaults (Gemma 4's generation_config).

## Run it

```
make report                          # results/RESULTS.md
make weather                         # E4B's get_weather calls per request shape
make summary                         # pass counts and failure kinds per results file
make eval-strands [M=e4b] [MATCH=0]  # rerun the Strands columns (server from either rig: make serve [M=e4b])
make capture PORT=8099               # log what an SDK sends; set GEMMA_API=http://127.0.0.1:8099/v1 on it
python3 eval/diff_requests.py logs/cap-adk.jsonl logs/cap-strands-own-request.jsonl   # compare two captures
```

The ADK column is run in the ADK repo (`make eval-all` there) and copied into `results/adk/`.

## Results

200 runs per row (10 cases x 20). Each Strands run is a new `Agent`, each ADK run a new session.

| Setting | SDK | Passed | city | alias | iana | weather | both | no-tool | unknown | follow-up | two-cities | difference | Median s per case |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| E2B hello world (2 tools) | Strands (ADK request) | 192/200 | 20 | 20 | 19 | 20 | 20 | 20 | 20 | 20 | 16 | 17 | 0.96 |
| E2B hello world (2 tools) | Strands (own request) | 180/200 | 16 | 19 | 18 | 20 | 20 | 20 | 20 | 17 | 14 | 16 | 0.94 |
| E2B hello world (2 tools) | ADK | 190/200 | 19 | 20 | 20 | 19 | 20 | 20 | 20 | 19 | 16 | 17 | 0.95 |
| E2B + retry empty turns | Strands (ADK request) | 198/200 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 18 | 0.97 |
| E2B + retry empty turns | Strands (own request) | 197/200 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 18 | 19 | 0.95 |
| E2B + retry empty turns | ADK | 199/200 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 19 | 0.95 |
| E2B + retry + get_time_difference | Strands (ADK request) | 197/200 | 20 | 18 | 20 | 20 | 20 | 20 | 20 | 20 | 19 | 20 | 0.96 |
| E2B + retry + get_time_difference | Strands (own request) | 199/200 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 19 | 20 | 0.91 |
| E2B + retry + get_time_difference | ADK | 199/200 | 20 | 20 | 20 | 19 | 20 | 20 | 20 | 20 | 20 | 20 | 0.91 |
| E4B hello world (2 tools) | Strands (ADK request) | 150/200 | 11 | 16 | 13 | 7 | 16 | 20 | 19 | 12 | 18 | 18 | 1.48 |
| E4B hello world (2 tools) | Strands (own request) | 161/200 | 10 | 14 | 13 | 19 | 19 | 20 | 17 | 12 | 17 | 20 | 1.54 |
| E4B hello world (2 tools) | ADK | 162/200 | 19 | 15 | 14 | 13 | 19 | 20 | 19 | 15 | 18 | 10 | 1.53 |
| E4B + retry empty turns | Strands (ADK request) | 182/200 | 20 | 19 | 20 | 9 | 19 | 20 | 20 | 20 | 20 | 15 | 1.60 |
| E4B + retry empty turns | Strands (own request) | 176/200 | 19 | 20 | 19 | 12 | 19 | 20 | 20 | 17 | 18 | 12 | 1.57 |
| E4B + retry empty turns | ADK | 175/200 | 20 | 20 | 20 | 8 | 20 | 20 | 20 | 20 | 20 | 7 | 1.56 |
| E4B + retry + get_time_difference | Strands (ADK request) | 185/200 | 20 | 17 | 20 | 8 | 20 | 20 | 20 | 20 | 20 | 20 | 1.59 |
| E4B + retry + get_time_difference | Strands (own request) | 185/200 | 19 | 17 | 19 | 14 | 17 | 20 | 20 | 19 | 20 | 20 | 1.47 |
| E4B + retry + get_time_difference | ADK | 186/200 | 20 | 20 | 19 | 9 | 19 | 20 | 20 | 20 | 20 | 19 | 1.51 |

Failures by kind:

| Setting | SDK | empty reply after tool calls | no tool call | wrong hour difference | tool-call markup in the reply | wrong or extra tool calls | other |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| E2B hello world (2 tools) | Strands (ADK request) | 8 | 0 | 0 | 0 | 0 | 0 |
| E2B hello world (2 tools) | Strands (own request) | 12 | 0 | 1 | 0 | 0 | 7 |
| E2B hello world (2 tools) | ADK | 6 | 1 | 3 | 0 | 0 | 0 |
| E2B + retry empty turns | Strands (ADK request) | 0 | 0 | 2 | 0 | 0 | 0 |
| E2B + retry empty turns | Strands (own request) | 0 | 0 | 1 | 0 | 0 | 2 |
| E2B + retry empty turns | ADK | 0 | 0 | 1 | 0 | 0 | 0 |
| E2B + retry + get_time_difference | Strands (ADK request) | 0 | 0 | 0 | 0 | 0 | 3 |
| E2B + retry + get_time_difference | Strands (own request) | 0 | 0 | 0 | 0 | 0 | 1 |
| E2B + retry + get_time_difference | ADK | 0 | 0 | 0 | 0 | 1 | 0 |
| E4B hello world (2 tools) | Strands (ADK request) | 21 | 18 | 2 | 1 | 1 | 7 |
| E4B hello world (2 tools) | Strands (own request) | 31 | 1 | 0 | 0 | 0 | 7 |
| E4B hello world (2 tools) | ADK | 20 | 8 | 9 | 1 | 0 | 0 |
| E4B + retry empty turns | Strands (ADK request) | 1 | 11 | 5 | 0 | 0 | 1 |
| E4B + retry empty turns | Strands (own request) | 2 | 9 | 8 | 0 | 0 | 5 |
| E4B + retry empty turns | ADK | 0 | 12 | 13 | 0 | 0 | 0 |
| E4B + retry + get_time_difference | Strands (ADK request) | 3 | 12 | 0 | 0 | 0 | 0 |
| E4B + retry + get_time_difference | Strands (own request) | 4 | 9 | 0 | 0 | 0 | 2 |
| E4B + retry + get_time_difference | ADK | 2 | 11 | 0 | 0 | 1 | 0 |

Fisher exact test, two-sided, on passed / failed runs, each Strands variant against ADK at each setting. The 20 runs of a case share its question, so the runs are not fully independent: read the p values as a guide.

- e2b: Strands (ADK request) 192/200 vs ADK 190/200: p = 0.81
- e2b: Strands (own request) 180/200 vs ADK 190/200: p = 0.0861
- e2b-retry: Strands (ADK request) 198/200 vs ADK 199/200: p = 1
- e2b-retry: Strands (own request) 197/200 vs ADK 199/200: p = 0.623
- e2b-retry-difftool: Strands (ADK request) 197/200 vs ADK 199/200: p = 0.623
- e2b-retry-difftool: Strands (own request) 199/200 vs ADK 199/200: p = 1
- e4b: Strands (ADK request) 150/200 vs ADK 162/200: p = 0.184
- e4b: Strands (own request) 161/200 vs ADK 162/200: p = 1
- e4b-retry: Strands (ADK request) 182/200 vs ADK 175/200: p = 0.333
- e4b-retry: Strands (own request) 176/200 vs ADK 175/200: p = 1
- e4b-retry-difftool: Strands (ADK request) 185/200 vs ADK 186/200: p = 1
- e4b-retry-difftool: Strands (own request) 185/200 vs ADK 186/200: p = 1

## What the runs show

- 🟢 Sending the same request, Strands and ADK agree within noise at every setting on both models: the closest pair is E2B with retry, 198 against 199 of 200 (p = 1), and the widest is plain E4B, 150 against 162 (p = 0.18).
- 🟢 With the retry and the difference tool, E2B answers right 197 to 199 times in 200 on every variant.
- ⚠️ The request shape changes what E4B does with the weather question. Pooled over its three settings, E4B called `get_weather` in 45 of 60 runs with Strands' own request, against 24 of 60 with ADK's request sent by Strands (p = 0.0002) and 30 of 60 from ADK itself (p = 0.008). `make weather` reproduces these. Which of the four request differences drives it was not tested.
- ⚠️ With no retry on E2B, empty replies after tool calls were 12 with Strands' own request, 8 with ADK's request sent by Strands, and 6 from ADK; the pass counts are 180, 192 and 190 of 200.
- ❌ The time checks fail on real misreadings, in every variant: E2B giving Chicago's 17:xx as "1:xx PM" (7 runs, own request), or NYC's 19:29 as "11:29 PM" (ADK request). E4B's "other" failures are mostly `follow-up` runs whose first turn came back empty with no retry; the summary sorts a run by its last turn.

Scope: one 4 GB GPU, one llama-server build (b909-7182ef7), Gemma 4 E2B and E4B QAT Q4_0 with QAT drafters, default sampling. All runs were made on 2026-12-12 with the same `serve.sh`. Versions are in `results/host-*.txt`; per-run records in `results/*/*.jsonl`; captured request bodies in `logs/cap-*.jsonl`, diffed in `docs/evidence/request-diff.txt`.
