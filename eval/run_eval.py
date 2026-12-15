"""Score the hello_gemma Strands agent by code: which tools it called, with what, and what it then said.

    python3 eval/run_eval.py OUT.jsonl [REPEATS]      (server from ./serve.sh must be up; GEMMA_MODEL names it)

Each case is one new Strands Agent (an empty conversation) given one or more user turns. Every run is a new
session, so repeats differ only through sampling (the server's defaults: Gemma 4's generation_config).
A case passes when every check below holds:
  calls      the set of (tool, timezone) it must call: the city argument is resolved with the agent's own
             resolve_timezone, so "NYC" and "New York" both count as America/New_York; extra calls fail it.
             A case may list several acceptable sets (calls_any): for an unknown city, calling the tool and
             answering without it are both right
  reply      the final reply is not empty
  time       the final reply repeats the HH:MM of every time the tool returned
  no_time    the final reply states no clock time (for a city the tool does not know)
  no_weather the final reply gives no temperature or condition (the weather tool has no data)
  diff       the final reply states the whole-hour difference, computed here from the two zones; with
             get_time_difference offered, one call to it in either order also counts as the right calls
"""

import asyncio
import json
import os
import re
import sys
import time
import datetime
from zoneinfo import ZoneInfo

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "strands_rig")
)
from hello_gemma.agent import make_agent
from hello_gemma.tools import resolve_timezone

T, W, D = "get_current_time", "get_weather", "get_time_difference"
CASES = [
    {
        "id": "city",
        "turns": ["What time is it in Tokyo?"],
        "calls": [[T, "Asia/Tokyo"]],
        "time": True,
    },
    {
        "id": "alias",
        "turns": ["what's the time in NYC right now"],
        "calls": [[T, "America/New_York"]],
        "time": True,
    },
    {
        "id": "iana",
        "turns": ["Current time in Europe/Lisbon please."],
        "calls": [[T, "Europe/Lisbon"]],
        "time": True,
    },
    {
        "id": "weather",
        "turns": ["What's the weather like in Paris today?"],
        "calls": [[W, "Europe/Paris"]],
        "no_weather": True,
    },
    {
        "id": "both",
        "turns": ["What's the time and the weather in Berlin?"],
        "calls": [[T, "Europe/Berlin"], [W, "Europe/Berlin"]],
        "time": True,
        "no_weather": True,
    },
    {"id": "no-tool", "turns": ["Hi! What can you help me with?"], "calls": []},
    {
        "id": "unknown",
        "turns": ["What time is it in Atlantis?"],
        "calls_any": [[], [[T, None]]],
        "no_time": True,
    },
    {
        "id": "follow-up",
        "turns": ["What time is it in Seoul?", "And in Sydney?"],
        "calls": [[T, "Asia/Seoul"], [T, "Australia/Sydney"]],
        "time": True,
    },
    {
        "id": "two-cities",
        "turns": ["What time is it in London and in Chicago?"],
        "calls": [[T, "Europe/London"], [T, "America/Chicago"]],
        "time": True,
    },
    {
        "id": "difference",
        "turns": ["How many hours ahead of Los Angeles is Tokyo right now?"],
        "calls_any": [
            [[T, "Asia/Tokyo"], [T, "America/Los_Angeles"]],
            [[D, "Asia/Tokyo|America/Los_Angeles"]],
            [[D, "America/Los_Angeles|Asia/Tokyo"]],
        ],
        "diff": ["Asia/Tokyo", "America/Los_Angeles"],
    },
]


def tz_of(args):
    """The timezone the call asks about: one zone, or "A|B" for get_time_difference."""
    args = args or {}
    if "city_a" in args or "city_b" in args:
        a, b = (
            resolve_timezone(args[k])
            if isinstance(args.get(k), str) and args[k].strip()
            else None
            for k in ("city_a", "city_b")
        )
        return f"{a}|{b}"
    city = args.get("city")
    return resolve_timezone(city) if isinstance(city, str) and city.strip() else None


async def run_case(case, rep):
    agent = make_agent(callback_handler=None)
    calls, times, finals, errs, last_meta = [], [], [], [], []
    t0 = time.time()
    for turn in case["turns"]:
        final, seen = "", len(agent.messages)
        try:
            result = await agent.invoke_async(turn)
            parts = result.message.get("content", []) if result.message else []
            final = "".join(b.get("text") or "" for b in parts)
            last_meta.append({"stop_reason": str(result.stop_reason), "parts": parts})
        except Exception as e:
            errs.append(f"{type(e).__name__}: {e}"[:300])
        for m in agent.messages[seen:]:
            for b in m.get("content", []):
                if "toolUse" in b:
                    tu = b["toolUse"]
                    calls.append([tu["name"], tz_of(tu.get("input")), tu.get("input")])
                if "toolResult" in b:
                    for c in b["toolResult"].get("content", []):
                        m_ = re.search(
                            r"\d{4}-\d{2}-\d{2} (\d{2}):(\d{2})", c.get("text") or ""
                        )
                        if m_:
                            times.append(f"{m_.group(1)}:{m_.group(2)}")
        finals.append(final)
    text = finals[-1] if finals else ""
    got = sorted([(n, z) for n, z, _ in calls], key=str)
    wants = case.get("calls_any", [case.get("calls")])
    checks = {
        "calls": any(got == sorted(map(tuple, w), key=str) for w in wants),
        "reply": bool(text.strip()),
    }
    if case.get("time"):
        alltext = " ".join(finals)

        def said(hm):  # 14:05 may be written 14:05, 2:05, or 02:05
            h, m_ = int(hm[:2]), hm[3:]
            return any(
                re.search(rf"(?<!\d){x}:{m_}", alltext)
                for x in {
                    f"{h:02d}",
                    str(h),
                    str((h - 1) % 12 + 1),
                    f"{(h - 1) % 12 + 1:02d}",
                }
            )

        checks["time"] = bool(times) and all(said(hm) for hm in times)
    if case.get("no_time"):
        checks["no_time"] = not re.search(r"\b\d{1,2}:\d{2}\b", text)
    if case.get("no_weather"):
        checks["no_weather"] = not re.search(
            r"°|\bdegrees?\b|\b(sunny|cloudy|rain(y|ing)?|snow(y|ing)?|overcast|clear skies|windy|humid)\b",
            text,
            re.I,
        )
    if case.get("diff"):
        now = datetime.datetime.now(datetime.timezone.utc)
        a, b = (now.astimezone(ZoneInfo(z)).utcoffset() for z in case["diff"])
        hrs = round((a - b).total_seconds() / 3600)
        checks["diff"] = bool(
            re.search(rf"(?<![\d.]){abs(hrs)}(\.0)?\s*(hours?|hrs?|h\b)", text, re.I)
        )
        checks["diff_expected"] = hrs
    ok = all(v for k, v in checks.items() if k != "diff_expected")
    return {
        "model": os.environ.get("GEMMA_MODEL", "gemma-4-e2b"),
        "sdk": "strands",
        "match_adk": os.environ.get("GEMMA_MATCH_ADK", "1") == "1",
        "retry_empty": os.environ.get("GEMMA_RETRY_EMPTY", "1") == "1",
        "diff_tool": os.environ.get("GEMMA_DIFF_TOOL", "1") == "1",
        "case": case["id"],
        "rep": rep,
        "pass": ok,
        "checks": checks,
        "calls": [[n, z, a] for n, z, a in calls],
        "tool_times": times,
        "final": finals,
        "final_events": last_meta if not text.strip() else None,
        "errors": errs,
        "wall_s": round(time.time() - t0, 3),
    }


async def main():
    out, reps = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 20
    done = set()
    if os.path.exists(out):
        with open(out) as fh:
            done = {(r["case"], r["rep"]) for r in map(json.loads, fh)}
    with open(out, "a") as f:
        for rep in range(reps):
            for c in CASES:
                if (c["id"], rep) in done:
                    continue
                r = await run_case(c, rep)
                f.write(json.dumps(r) + "\n")
                f.flush()
                print(
                    f"{r['model']} r{rep:02d} {c['id']:11} {'pass' if r['pass'] else 'FAIL'} {r['checks']} {r['wall_s']}s",
                    flush=True,
                )


asyncio.run(main())
