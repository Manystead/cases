"""Offline resume fixture. Python 3. No install, credentials, files or network needed.

Run 'python3 resume_fixture.py' for all four worked examples, or 'python3
resume_fixture.py peer-correction' for one. This standalone candidate companion
uses a small invented feed with the public expected-output contract.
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
