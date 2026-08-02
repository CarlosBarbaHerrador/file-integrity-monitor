"""Baseline snapshot creation, persistence, and comparison."""

from __future__ import annotations

import fnmatch
import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .hasher import hash_file


@dataclass
class FileRecord:
    hash: str
    size: int
    mtime: float


@dataclass
class ScanResult:
    added: list[str] = field(default_factory=list)
    modified: list[str] = field(default_factory=list)
    deleted: list[str] = field(default_factory=list)

    @property
    def has_changes(self) -> bool:
        return bool(self.added or self.modified or self.deleted)


def _is_excluded(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, pattern) for pattern in patterns)


def _iter_files(paths: list[str], exclude_patterns: list[str]):
    for root_path in paths:
        root = Path(root_path)
        if root.is_file():
            if not _is_excluded(str(root), exclude_patterns):
                yield root
            continue
        for dirpath, _, filenames in os.walk(root):
            for name in filenames:
                full = Path(dirpath) / name
                if not _is_excluded(str(full), exclude_patterns):
                    yield full


def build_snapshot(paths: list[str], exclude_patterns: list[str], algorithm: str) -> dict:
    snapshot: dict[str, dict] = {}
    for file_path in _iter_files(paths, exclude_patterns):
        try:
            stat = file_path.stat()
            record = FileRecord(
                hash=hash_file(file_path, algorithm),
                size=stat.st_size,
                mtime=stat.st_mtime,
            )
            snapshot[str(file_path)] = record.__dict__
        except (FileNotFoundError, PermissionError, OSError):
            # File vanished or became unreadable mid-scan; skip rather than
            # abort the whole baseline.
            continue
    return snapshot


def save_baseline(snapshot: dict, baseline_path: Path) -> None:
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "files": snapshot,
    }
    with open(baseline_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, sort_keys=True)


def load_baseline(baseline_path: Path) -> dict:
    if not baseline_path.exists():
        raise FileNotFoundError(
            f"No baseline found at {baseline_path}. Run 'fim init' first."
        )
    with open(baseline_path, "r", encoding="utf-8") as f:
        payload = json.load(f)
    return payload.get("files", {})


def compare_snapshots(old: dict, new: dict) -> ScanResult:
    result = ScanResult()
    old_keys = set(old.keys())
    new_keys = set(new.keys())

    result.added = sorted(new_keys - old_keys)
    result.deleted = sorted(old_keys - new_keys)

    for path in sorted(old_keys & new_keys):
        if old[path]["hash"] != new[path]["hash"]:
            result.modified.append(path)

    return result
