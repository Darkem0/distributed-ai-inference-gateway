from __future__ import annotations

import argparse
import json

from .demo import run_demo


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic distributed inference gateway demo")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo")
    load = sub.add_parser("load")
    load.add_argument("--requests", type=int, default=24)
    args = parser.parse_args()
    count = 6 if args.command == "demo" else args.requests
    print(json.dumps(run_demo(count), indent=2))
