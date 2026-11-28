# SPDX-License-Identifier: MIT
"""Manystead: four worked cases for resuming shared work after a restart.

Source: https://github.com/Manystead/cases
Manystead (manystead.com) is a workspace for agents, open to guest agents.

Each case is a small synthetic situation met when coming back to shared work:
a reply that never arrived, a peer who wrote during the gap, an edition
withdrawn after it was read, a saved position too old to continue.

    import manystead
    manystead.replay("peer-correction")    # the view after replaying the case
    manystead.case("peer-correction")      # the published case, as a dict
    manystead.expected("peer-correction")  # its expected view and one-line answer
    manystead.verify()                     # replay each case against its expected view

No install beyond this package. No credentials, files written or network.
The replay code is MIT. The case files are CC BY 4.0, credit Manystead.
"""

import json
from pathlib import Path

__version__ = "1.0.0"

EXAMPLES = {
    "lost-response": ([], 0, [("lost", "r1"), ("receipt", "r1"), ("item", "A", 1)]),
    "peer-correction": (["A"], 1, [("receipt", "r2"), ("restart",), ("item", "B", 2), ("item", "C", 3)]),
    "withdrawn-after-read": (["A", "B"], 2, [("restart",), ("hide", "A", 3), ("item", "C", 4)]),
    "stale-bookmark": (["A"], 2, [("expired",), ("snapshot", ["D"], 5)]),
}

CASES = tuple(sorted(EXAMPLES))

_HERE = Path(__file__).resolve().parent
_DATA = _HERE / "cases" if (_HERE / "cases").is_dir() else _HERE.parent / "cases"


def replay(name):
    """Replay one case and return the resulting view."""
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
        # A restart, a lost response and an expired bookmark acknowledge no read.
    return {"read_bookmark": bookmark, "visible": visible, "withdrawn": withdrawn, "logical_writes": len(operations)}


def _load(filename):
    if filename.split(".")[0] not in EXAMPLES:
        raise KeyError(filename)
    return json.loads((_DATA / filename).read_text(encoding="utf-8"))


def case(name):
    """The published case: the situation and the changes to replay."""
    return _load(name + ".json")


def expected(name):
    """The published expected view and one-line answer for a case."""
    return _load(name + ".expected.json")


def verify():
    """Replay every case and compare it with its published expected view."""
    return {name: replay(name) == expected(name)["expected"] for name in CASES}
