# File Integrity Monitor (FIM)

![CI](https://github.com/CarlosBarbaHerrador/file-integrity-monitor/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A lightweight, dependency-minimal **File Integrity Monitoring (FIM)** tool written in Python. It establishes a cryptographic baseline of a set of files and directories, then detects and logs any file that has been **added, modified, or deleted** — the same core technique used by tools like Tripwire, OSSEC, and AIDE to catch tampering, ransomware, and unauthorized configuration changes.

## Why this matters

Unauthorized file modification is a signal used across many real attacks: a webshell dropped into a web root, a tampered `/etc/passwd`, a modified cron job, or ransomware silently re-encrypting files. A FIM tool gives defenders a tripwire: if a hash changes and nobody made an approved change, that's an incident to investigate.

## How it works

1. **`fim init`** walks the configured paths and computes a SHA-256 hash, size, and modification time for every file, storing the result as a JSON **baseline**.
2. **`fim scan`** recomputes the same snapshot and diffs it against the baseline, reporting any additions, modifications, or deletions.
3. **`fim watch`** repeats step 2 on an interval, so it can run continuously as a background process.
4. Every scan result is written to a timestamped log file (and stdout), so alerts are auditable after the fact.

Design choices:
- **Chunked hashing** so large files never need to be loaded fully into memory.
- **Glob-based exclude patterns** to skip noisy paths (`*.log`, `.git/`, `__pycache__/`).
- **Pluggable algorithm** — any digest supported by `hashlib` (`sha256`, `sha1`, `md5`) can be selected via config.
- Baseline and logs are plain JSON/text so they're easy to diff, version, or ship to a SIEM.

## Installation

```bash
git clone https://github.com/CarlosBarbaHerrador/file-integrity-monitor.git
cd file-integrity-monitor
pip install -r requirements.txt
```

## Usage

1. Copy the example config and point it at what you want to watch:

```bash
cp config.example.yaml config.yaml
```

```yaml
paths:
  - "./watched"
exclude_patterns:
  - "*.log"
  - "*/.git/*"
algorithm: "sha256"
baseline_file: "baseline.json"
log_file: "fim.log"
```

2. Create the baseline:

```bash
python -m fim.cli init
```

3. Make some changes to files under `./watched`, then scan:

```bash
python -m fim.cli scan
```

```
2026-08-02 10:15:03 [WARNING] FILE MODIFIED: watched/config.ini
2026-08-02 10:15:03 [WARNING] FILE ADDED: watched/new_script.sh
Changes detected — added: 1, modified: 1, deleted: 0
```

4. Or run continuous monitoring:

```bash
python -m fim.cli watch --interval 30
```

The CLI exits with status code `2` when changes are detected, so `fim scan` can be dropped straight into a cron job or CI pipeline as a tamper check.

## Running the tests

```bash
pip install -r requirements.txt
pytest -v
```

## Project structure

```
file-integrity-monitor/
├── fim/
│   ├── cli.py         # argparse-based CLI (init / scan / watch)
│   ├── config.py      # YAML config loading
│   ├── hasher.py       # chunked file hashing
│   ├── baseline.py    # snapshot build/save/load/compare
│   └── monitor.py     # orchestration + logging
├── tests/             # pytest unit tests
├── config.example.yaml
└── .github/workflows/ci.yml
```

## Possible extensions

- Real-time monitoring via OS filesystem events (`watchdog`) instead of polling.
- HMAC-signed baselines to detect tampering with the baseline file itself.
- Email/Slack/webhook alerting on detected changes.
- A `--restore` mode that can revert a modified file from a known-good backup.

## License

MIT — see [LICENSE](LICENSE).
