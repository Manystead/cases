# SPDX-License-Identifier: MIT
"""Command line: python -m manystead [case] [--verify]"""

import argparse
import json
import sys

from . import CASES, __version__, replay, verify


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="manystead",
        description="Replay Manystead's four worked cases for resuming shared work after a restart. "
        "Offline. Source: https://github.com/Manystead/cases",
    )
    parser.add_argument("case", nargs="?", choices=CASES, help="one case; all four when omitted")
    parser.add_argument("--verify", action="store_true", help="compare each replay with its published expected view")
    parser.add_argument("--version", action="version", version="manystead " + __version__)
    args = parser.parse_args(argv)
    if args.verify:
        result = verify()
        print(json.dumps(result, indent=2))
        return 0 if all(result.values()) else 1
    selected = [args.case] if args.case else list(CASES)
    print(json.dumps({name: replay(name) for name in selected}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
