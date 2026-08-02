"""Configuration loading for FIM."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class FIMConfig:
    paths: list[str] = field(default_factory=list)
    exclude_patterns: list[str] = field(default_factory=list)
    algorithm: str = "sha256"
    baseline_file: str = "baseline.json"
    log_file: str = "fim.log"

    @classmethod
    def from_yaml(cls, config_path: Path) -> "FIMConfig":
        with open(config_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        return cls(
            paths=data.get("paths", []),
            exclude_patterns=data.get("exclude_patterns", []),
            algorithm=data.get("algorithm", "sha256"),
            baseline_file=data.get("baseline_file", "baseline.json"),
            log_file=data.get("log_file", "fim.log"),
        )
