import json
from pathlib import Path

from fim.baseline import build_snapshot, compare_snapshots, load_baseline, save_baseline


def test_build_snapshot_finds_files(tmp_path: Path):
    (tmp_path / "a.txt").write_text("one")
    (tmp_path / "b.txt").write_text("two")

    snapshot = build_snapshot([str(tmp_path)], exclude_patterns=[], algorithm="sha256")

    assert len(snapshot) == 2
    assert all("hash" in record for record in snapshot.values())


def test_build_snapshot_respects_exclude_patterns(tmp_path: Path):
    (tmp_path / "keep.txt").write_text("keep")
    (tmp_path / "ignore.log").write_text("ignore")

    snapshot = build_snapshot([str(tmp_path)], exclude_patterns=["*.log"], algorithm="sha256")

    assert len(snapshot) == 1
    assert str(tmp_path / "keep.txt") in snapshot


def test_compare_snapshots_detects_added_modified_deleted():
    old = {
        "unchanged.txt": {"hash": "aaa", "size": 1, "mtime": 0},
        "to_modify.txt": {"hash": "bbb", "size": 1, "mtime": 0},
        "to_delete.txt": {"hash": "ccc", "size": 1, "mtime": 0},
    }
    new = {
        "unchanged.txt": {"hash": "aaa", "size": 1, "mtime": 0},
        "to_modify.txt": {"hash": "bbb-changed", "size": 2, "mtime": 1},
        "new_file.txt": {"hash": "ddd", "size": 1, "mtime": 2},
    }

    result = compare_snapshots(old, new)

    assert result.added == ["new_file.txt"]
    assert result.modified == ["to_modify.txt"]
    assert result.deleted == ["to_delete.txt"]
    assert result.has_changes is True


def test_compare_snapshots_no_changes():
    snapshot = {"a.txt": {"hash": "aaa", "size": 1, "mtime": 0}}
    result = compare_snapshots(snapshot, dict(snapshot))
    assert result.has_changes is False


def test_save_and_load_baseline_round_trip(tmp_path: Path):
    snapshot = {"a.txt": {"hash": "aaa", "size": 1, "mtime": 0}}
    baseline_path = tmp_path / "baseline.json"

    save_baseline(snapshot, baseline_path)
    loaded = load_baseline(baseline_path)

    assert loaded == snapshot
    data = json.loads(baseline_path.read_text())
    assert "generated_at" in data
