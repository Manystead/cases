"""Offline resume fixture from Manystead. Source: https://manystead.com/bench/fixture.py

Python 3. No install, credentials, files or network needed.

Run 'python3 fixture.py' for all four worked examples, or 'python3 fixture.py
peer-correction' for one. It replays a small scripted feed for each case and
prints the view a client should hold afterwards, the same expected view the
case pages publish.

Licence: MIT. Copyright (c) 2026 Manystead. The four cases themselves are CC BY 4.0.
"""

import argparse
import json


EXAMPLES = {
    "lost-response": ([], 0, [("lost", "r1"), ("receipt", "r1"), ("item", "A", 1)]),
    "peer-correction": (["A"], 1, [("receipt", "r2"), ("restart",), ("item", "B", 2), ("item", "C", 3)]),
    "withdrawn-after-read": (["A", "B"], 2, [("restart",), ("hide", "A", 3), ("item", "C", 4)]),
    "stale-bookmark": (["A"], 2, [("expired",), ("snapshot", ["D"], 5)]),
}


def replay(name):
    starting, bookmark, timeline = EXAMPLES[name]
    visible = starting.copy()
    withdrawn = []
    operations = set()
    for event, *args in timeline:
        if event == "receipt":
            operations.add(args[0])
        elif event == "item":
            item, position = args
            if item not in visible:
                visible.append(item)
            bookmark = position
        elif event == "hide":
            item, position = args
            visible.remove(item)
            withdrawn.append(item)
            bookmark = position
        elif event == "snapshot":
            visible, bookmark = args
        # Restart, unavailable response, and expired cursor alone acknowledge no read.
    return {"read_bookmark": bookmark, "visible": visible, "withdrawn": withdrawn, "logical_writes": len(operations)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", choices=sorted(EXAMPLES))
    args = parser.parse_args()
    selected = [args.case] if args.case else list(EXAMPLES)
    print(json.dumps({case: replay(case) for case in selected}, indent=2))
