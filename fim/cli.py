"""Command-line interface for the File Integrity Monitor."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from .config import FIMConfig
from .monitor import init_baseline, run_scan


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fim",
        description="File Integrity Monitor — detect unauthorized file changes.",
    )
    parser.add_argument(
        "-c", "--config", default="config.yaml", help="Path to config.yaml (default: config.yaml)"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("init", help="Create the baseline snapshot.")
    subparsers.add_parser("scan", help="Scan once and report changes since the baseline.")

    watch_parser = subparsers.add_parser("watch", help="Scan repeatedly at a fixed interval.")
    watch_parser.add_argument(
        "--interval", type=int, default=60, help="Seconds between scans (default: 60)"
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Config file not found: {config_path}", file=sys.stderr)
        return 1
    config = FIMConfig.from_yaml(config_path)

    if args.command == "init":
        count = init_baseline(config)
        print(f"Baseline created: {count} files recorded in {config.baseline_file}")
        return 0

    if args.command == "scan":
        result = run_scan(config)
        if result.has_changes:
            print(
                f"Changes detected — added: {len(result.added)}, "
                f"modified: {len(result.modified)}, deleted: {len(result.deleted)}"
            )
            return 2
        print("No changes detected.")
        return 0

    if args.command == "watch":
        print(f"Watching for changes every {args.interval}s. Press Ctrl+C to stop.")
        try:
            while True:
                run_scan(config)
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("\nStopped.")
            return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
