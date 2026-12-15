"""Write results/RESULTS.md: Strands beside ADK, for E2B and E4B at each setting.
Strands (ADK request) sends llama-server the request ADK sends; Strands (own request) sends Strands' own.

python3 eval/report.py
"""

import collections
import json
import os

from scipy.stats import fisher_exact

from summary import KINDS, kind

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
SETTINGS = [
    (m + s, f"{m.upper()} {d}")
    for m in ("e2b", "e4b")
    for s, d in (
        ("", "hello world (2 tools)"),
        ("-retry", "+ retry empty turns"),
        ("-retry-difftool", "+ retry + get_time_difference"),
    )
]
RIGS = [
    ("Strands (ADK request)", os.path.join(RES, "strands-adk-request"), ""),
    ("Strands (own request)", os.path.join(RES, "strands-own-request"), ""),
    ("ADK", os.path.join(RES, "adk"), ""),
]


def load(d, k):
    p = os.path.join(d, k + ".jsonl")
    if not os.path.exists(p):
        return []
    with open(p) as fh:
        return [json.loads(line) for line in fh]


R = {(rig, k): load(d, pre + k) for rig, d, pre in RIGS for k, _ in SETTINGS}
R = {key: v for key, v in R.items() if v}
cases = list(dict.fromkeys(r["case"] for v in R.values() for r in v))
ok = {key: sum(r["pass"] for r in v) for key, v in R.items()}
out = [
    "# Results",
    "",
    "Gemma 4 on one llama-server, the same 10 cases scored by the same code. Each setting: 10 cases x 20 runs.",
    "Strands: one new Agent per case. ADK: one new session per case. Strands (ADK request) sends the request ADK sends,",
    'apart from an explicit "stream": false (eval/capture.py records both); Strands (own request) streams, sends the',
    "instruction alone as the system prompt and its own tool schemas.",
    "",
    "| Setting | SDK | Passed | " + " | ".join(cases) + " | Median s per case |",
    "| :--- | :--- | ---: | " + " | ".join("---:" for _ in cases) + " | ---: |",
]
for k, d in SETTINGS:
    for rig, _, _ in RIGS:
        v = R.get((rig, k))
        if not v:
            continue
        per = [sum(r["pass"] for r in v if r["case"] == c) for c in cases]
        w = sorted(r["wall_s"] for r in v)
        out.append(
            f"| {d} | {rig} | {ok[(rig, k)]}/{len(v)} | "
            + " | ".join(map(str, per))
            + f" | {w[len(w) // 2]:.2f} |"
        )
out += [
    "",
    "Failures by kind:",
    "",
    "| Setting | SDK | " + " | ".join(KINDS) + " |",
    "| :--- | :--- | " + " | ".join("---:" for _ in KINDS) + " |",
]
for k, d in SETTINGS:
    for rig, _, _ in RIGS:
        if (rig, k) in R:
            c = collections.Counter(kind(r) for r in R[(rig, k)] if not r["pass"])
            out.append(
                f"| {d} | {rig} | " + " | ".join(str(c[x]) for x in KINDS) + " |"
            )
out += [
    "",
    "Fisher exact test, two-sided, on passed / failed runs, each Strands variant against ADK at each setting. The 20 runs of a case share its question, so the runs are not fully independent: read the p values as a guide.",
    "",
]
for k, _ in SETTINGS:
    for rig in ("Strands (ADK request)", "Strands (own request)"):
        a, b = (rig, k), ("ADK", k)
        if a in R and b in R:
            na, nb = len(R[a]), len(R[b])
            p = fisher_exact([[ok[a], na - ok[a]], [ok[b], nb - ok[b]]])[1]
            out.append(f"- {k}: {rig} {ok[a]}/{na} vs ADK {ok[b]}/{nb}: p = {p:.3g}")
with open(os.path.join(RES, "RESULTS.md"), "w") as fh:
    fh.write("\n".join(out) + "\n")
print("\n".join(out))
