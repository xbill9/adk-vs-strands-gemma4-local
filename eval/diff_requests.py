"""Diff the request bodies two SDKs sent llama-server, from eval/capture.py logs, ignoring tool-call ids and clock times.

python3 eval/diff_requests.py logs/cap-adk.jsonl logs/cap-strands.jsonl
"""

import difflib
import json
import re
import sys


def norm(b):
    s = json.dumps(b, sort_keys=True, indent=1)
    s = re.sub(r'"(id|tool_call_id)": "[^"]+"', r'"\1": "X"', s)
    return re.sub(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", "T", s)


a_path, b_path = sys.argv[1], sys.argv[2]


def bodies(path):
    with open(path) as fh:
        return [json.loads(line)["body"] for line in fh]


A, B = bodies(a_path), bodies(b_path)
print(f"{a_path}: {len(A)} requests, {b_path}: {len(B)} requests")
for i, (a, b) in enumerate(zip(A, B)):
    d = list(
        difflib.unified_diff(
            norm(a).splitlines(), norm(b).splitlines(), a_path, b_path, lineterm="", n=0
        )
    )
    print(
        f"== request {i + 1}: "
        + (
            "identical"
            if not d
            else f"{sum(1 for x in d if x[:1] in '+-' and x[:3] not in ('+++', '---'))} lines differ"
        )
    )
    for line in d[2:]:
        print(line)
