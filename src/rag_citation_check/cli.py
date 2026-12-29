"""Command line interface: rag-citation-check input.json [--json]"""

from __future__ import annotations

import argparse
import json
import sys

from .core import DEFAULT_THRESHOLD, check


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="rag-citation-check",
        description="Flag RAG answer claims whose citations do not point "
                    "to supporting retrieved text. Deterministic and offline.")
    parser.add_argument("input", help="JSON file with passages and claims, "
                                      "or passages and an answer with [id] citations")
    parser.add_argument("--json", action="store_true",
                        help="print the report as JSON")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD,
                        help=f"text overlap threshold (default {DEFAULT_THRESHOLD})")
    args = parser.parse_args(argv)

    with open(args.input, encoding="utf-8") as fh:
        payload = json.load(fh)
    report = check(payload, threshold=args.threshold)
    print(json.dumps(report.to_dict(), indent=2) if args.json else report.to_text())
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
