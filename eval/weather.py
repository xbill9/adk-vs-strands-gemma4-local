"""How often E4B calls get_weather on the weather case, per request shape, pooled over the three settings.

python3 eval/weather.py
"""

import json
import os

from scipy.stats import fisher_exact

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")


def read(path):
    with open(path) as fh:
        return [json.loads(line) for line in fh]


S = ["e4b", "e4b-retry", "e4b-retry-difftool"]
RIGS = [
    ("Strands (ADK request)", os.path.join(RES, "strands-adk-request"), ""),
    ("Strands (own request)", os.path.join(RES, "strands-own-request"), ""),
    ("ADK", os.path.join(RES, "adk"), ""),
]
n = {}
for name, d, pre in RIGS:
    w = [
        r
        for f in S
        for r in read(os.path.join(d, pre + f + ".jsonl"))
        if r["case"] == "weather"
    ]
    c = sum(any(x[0] == "get_weather" for x in r["calls"]) for r in w)
    n[name] = (c, len(w) - c)
    print(f"{name}: get_weather called in {c} of {len(w)} weather runs")
for other in ("Strands (ADK request)", "ADK"):
    p = fisher_exact([n["Strands (own request)"], n[other]])[1]
    print(f"Strands (own request) vs {other}: p = {p:.3g}")
