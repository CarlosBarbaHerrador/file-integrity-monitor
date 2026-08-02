from pathlib import Path

from fim.hasher import hash_file


def test_hash_file_is_deterministic(tmp_path: Path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("hello world")

    assert hash_file(file_path) == hash_file(file_path)


def test_hash_file_changes_with_content(tmp_path: Path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("hello world")
    original_hash = hash_file(file_path)

    file_path.write_text("hello world!")
    assert hash_file(file_path) != original_hash


def test_hash_file_known_sha256(tmp_path: Path):
    file_path = tmp_path / "sample.txt"
    file_path.write_bytes(b"abc")
    # Known SHA-256 digest of the ASCII string "abc"
    expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert hash_file(file_path, "sha256") == expected
