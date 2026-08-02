"""Hashing utilities for computing file digests."""

from __future__ import annotations

import hashlib
from pathlib import Path

DEFAULT_ALGORITHM = "sha256"
CHUNK_SIZE = 65536


def hash_file(path: Path, algorithm: str = DEFAULT_ALGORITHM) -> str:
    """Return the hex digest of a file's contents, read in fixed-size chunks
    so files larger than available memory can still be hashed safely."""
    digest = hashlib.new(algorithm)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()
