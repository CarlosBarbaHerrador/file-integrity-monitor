"""High-level scan orchestration and alert logging."""

from __future__ import annotations

import logging
from pathlib import Path

from .baseline import ScanResult, build_snapshot, compare_snapshots, load_baseline, save_baseline
from .config import FIMConfig


def get_logger(log_file: str) -> logging.Logger:
    logger = logging.getLogger("fim")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    return logger


def init_baseline(config: FIMConfig) -> int:
    snapshot = build_snapshot(config.paths, config.exclude_patterns, config.algorithm)
    save_baseline(snapshot, Path(config.baseline_file))
    logger = get_logger(config.log_file)
    logger.info("Baseline created with %d files.", len(snapshot))
    return len(snapshot)


def run_scan(config: FIMConfig) -> ScanResult:
    logger = get_logger(config.log_file)
    old_snapshot = load_baseline(Path(config.baseline_file))
    new_snapshot = build_snapshot(config.paths, config.exclude_patterns, config.algorithm)
    result = compare_snapshots(old_snapshot, new_snapshot)

    if result.has_changes:
        for path in result.added:
            logger.warning("FILE ADDED: %s", path)
        for path in result.modified:
            logger.warning("FILE MODIFIED: %s", path)
        for path in result.deleted:
            logger.warning("FILE DELETED: %s", path)
    else:
        logger.info("Scan complete. No changes detected (%d files checked).", len(new_snapshot))

    return result
