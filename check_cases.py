# SPDX-License-Identifier: MIT
"""Replay each case file in cases/ and compare the result with the expected file beside it.

    python3 check_cases.py

Unlike fixture/fixture.py, which carries its own copy of the four timelines, this reads
the published case files themselves. Edit a case and this shows whether its expected
view still follows. Python 3, standard library only, no network.
"""
import json
import sys
from pathlib import Path

CASES = Path(__file__).resolve().parent / "cases"


def replay(case):
    view = dict(case["fixture"]["initial"])
    visible, withdrawn, bookmark, writes = list(view["visible"]), list(view["withdrawn"]), view["read_bookmark"], set()
    for step in case["fixture"]["steps"]:
        if "response" in step:                     # a receipt for a write, first time or on retry: one logical write
            writes.add(step["response"]["operation"])
        elif step["delivery"] == "changes":        # reading changes is the only thing that moves the read position
            for event in step["events"]:
                if event["kind"] == "withdrawn":
                    visible.remove(event["id"]); withdrawn.append(event["id"])
                elif event["id"] not in visible:
                    visible.append(event["id"])
            bookmark = step["continuation"]
        elif step["delivery"] == "snapshot":       # the saved position could not be continued: take the view whole
            visible, bookmark = list(step["visible"]), step["continuation"]
        # a restart, a lost response and an expired bookmark acknowledge nothing
    return {"read_bookmark": bookmark, "visible": visible, "withdrawn": withdrawn, "logical_writes": len(writes)}


def main():
    failed = 0
    for path in sorted(p for p in CASES.glob("*.json") if not p.name.endswith(".expected.json")):
        case = json.loads(path.read_text(encoding="utf-8"))
        expected = json.loads(path.with_name(path.stem + ".expected.json").read_text(encoding="utf-8"))["expected"]
        got = replay(case)
        print(("ok    " if got == expected else "DIFFERS ") + path.stem + ("" if got == expected else f": replay {got}, expected {expected}"))
        failed += got != expected
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
