# Results

Gemma 4 on one llama-server, the same 10 cases scored by the same code. Each setting: 10 cases x 20 runs.
Strands: one new Agent per case. ADK: one new session per case. Strands (ADK request) sends the request ADK sends,
apart from an explicit "stream": false (eval/capture.py records both); Strands (own request) streams, sends the
instruction alone as the system prompt and its own tool schemas.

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
