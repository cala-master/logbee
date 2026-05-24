# Codex Git Diff Capture Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Codex-only V1 pipeline that captures post-edit hook payloads, preserves raw capture rows, computes git numstat per-file change metrics, classifies file types, and stores normalized rows in local DuckDB.

**Architecture:** A Codex hook shell adapter invokes a Python collector entry point with raw JSON payload input. The collector writes one row to `captures`, computes git diff stats at capture time, classifies extension-based file type, and writes one row per changed file to `file_change_stats`. The adapter is Codex-specific; storage tables are source-agnostic enough for later Claude Code integration.

**Tech Stack:** Python 3.11+, DuckDB, pytest, standard git CLI

---

## Assumptions

- Codex can execute a local post-edit-style hook command and pass a JSON payload (stdin or file path).
- `git` is available and the working directory is a repository during captures.
- DuckDB local file storage is acceptable for MVP V1.
- Missing optional hook fields are expected and must remain explicit `NULL` in storage.

## Validation First: Direct Instructions

### Automated checks (required before manual checks)

Run these commands from repository root:

```bash
uv --version
uv sync --dev
uv run pytest -q
```

Pass criteria:
- `uv run pytest -q` exits with `0`.
- Tests cover:
  - extension classification (`.py`, `.json`, `.md`, unknown)
  - git numstat parsing including binary (`-`) values normalized to `0`
  - `captures` insertion with missing optional fields
  - `file_change_stats` insertion and `total_changed_lines = added + deleted`
  - collector success path (git repo with changed files)
  - collector failure path (non-git dir still writes failed capture row)

Target command set after implementation:

```bash
uv run pytest tests/unit/test_file_types.py -q
uv run pytest tests/unit/test_git_numstat.py -q
uv run pytest tests/integration/test_collector_capture_success.py -q
uv run pytest tests/integration/test_collector_capture_git_failure.py -q
uv run pytest -q
```

### Manual checks (required after automated checks pass)

Manual workflow must verify capture snapshot semantics after each edit step.

1. Prepare test branch and environment:

```bash
git switch -c verify/codex-diff-capture
export LOGBEE_DB_PATH="$(pwd)/.logbee/logbee.duckdb"
mkdir -p .logbee
```

2. `.py` step:

```bash
echo 'print("v1")' > /tmp/logbee-verify.py
cp /tmp/logbee-verify.py examples/verify_step.py
uv run -m logbee_codex_diff_capture.collector --hook-name post-edit --payload '{"session_id":"manual-1"}'
git diff --numstat -- examples/verify_step.py
uv run -m logbee_codex_diff_capture.cli latest-file-stats --path examples/verify_step.py
```

Expected: git added/deleted counts match DuckDB row for `examples/verify_step.py`; `file_type=python`.

3. `.json` step:

```bash
echo '{"k":1}' > examples/verify_step.json
uv run -m logbee_codex_diff_capture.collector --hook-name post-edit --payload '{"session_id":"manual-2"}'
git diff --numstat -- examples/verify_step.json
uv run -m logbee_codex_diff_capture.cli latest-file-stats --path examples/verify_step.json
```

Expected: counts match; `file_type=json`.

4. `.md` step:

```bash
echo '# Verify Step' > examples/verify_step.md
uv run -m logbee_codex_diff_capture.collector --hook-name post-edit --payload '{"session_id":"manual-3"}'
git diff --numstat -- examples/verify_step.md
uv run -m logbee_codex_diff_capture.cli latest-file-stats --path examples/verify_step.md
```

Expected: counts match; `file_type=markdown`.

5. Raw payload and missing-field check:

```bash
uv run -m logbee_codex_diff_capture.cli latest-capture
```

Expected:
- `source=codex`
- `hook_name=post-edit`
- `raw_payload_json` stored exactly
- missing optional fields shown as `NULL`/unavailable, not inferred values.

6. Record the evidence in:
- `docs/verification/codex-git-diff-capture-manual-checks.md`

Include command output snippets for git numstat and corresponding DuckDB query rows for each file type step.

## File Structure Plan

- Create: `pyproject.toml`
- Create: `src/logbee_codex_diff_capture/__init__.py`
- Create: `src/logbee_codex_diff_capture/config.py`
- Create: `src/logbee_codex_diff_capture/db.py`
- Create: `src/logbee_codex_diff_capture/file_types.py`
- Create: `src/logbee_codex_diff_capture/git_numstat.py`
- Create: `src/logbee_codex_diff_capture/collector.py`
- Create: `src/logbee_codex_diff_capture/cli.py`
- Create: `hooks/post-edit.sh`
- Create: `tests/unit/test_file_types.py`
- Create: `tests/unit/test_git_numstat.py`
- Create: `tests/unit/test_db_schema_and_writes.py`
- Create: `tests/integration/test_collector_capture_success.py`
- Create: `tests/integration/test_collector_capture_git_failure.py`
- Create: `docs/sources/codex-hook-setup.md`
- Create: `docs/verification/codex-git-diff-capture-manual-checks.md`
- Modify: `docs/sources/codex.md`
- Modify: `README.md`

### Task 1: Bootstrap Python Package and Test Harness

**Files:**
- Create: `pyproject.toml`
- Create: `src/logbee_codex_diff_capture/__init__.py`
- Create: `tests/conftest.py`

- [ ] **Step 1: Write failing smoke test for import**

```python
# tests/conftest.py
def test_package_import_smoke():
    import logbee_codex_diff_capture  # noqa: F401
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/conftest.py::test_package_import_smoke -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'logbee_codex_diff_capture'`.

- [ ] **Step 3: Add minimal packaging and module**

```toml
# pyproject.toml
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "logbee-codex-diff-capture"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
  "duckdb>=1.0.0"
]

[tool.setuptools]
package-dir = {"" = "src"}

[tool.setuptools.packages.find]
where = ["src"]
```

```python
# src/logbee_codex_diff_capture/__init__.py
__all__ = ["__version__"]
__version__ = "0.1.0"
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/conftest.py::test_package_import_smoke -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml src/logbee_codex_diff_capture/__init__.py tests/conftest.py
git commit -m "build: bootstrap package and import smoke test"
```

### Task 2: Implement Extension Classifier via TDD

**Files:**
- Create: `src/logbee_codex_diff_capture/file_types.py`
- Create: `tests/unit/test_file_types.py`

- [ ] **Step 1: Write failing classifier tests**

```python
from logbee_codex_diff_capture.file_types import classify_file_type


def test_classify_python():
    assert classify_file_type("a/b/c.py") == (".py", "python")


def test_classify_json():
    assert classify_file_type("config.json") == (".json", "json")


def test_classify_markdown():
    assert classify_file_type("README.md") == (".md", "markdown")


def test_classify_unknown_extension():
    assert classify_file_type("file.custom") == (".custom", "unknown")


def test_classify_no_extension():
    assert classify_file_type("Makefile") == ("", "unknown")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/unit/test_file_types.py -q`
Expected: FAIL because module/function does not exist.

- [ ] **Step 3: Add minimal classifier implementation**

```python
from pathlib import Path

_EXTENSION_MAP = {
    ".py": "python",
    ".json": "json",
    ".md": "markdown",
}


def classify_file_type(file_path: str) -> tuple[str, str]:
    ext = Path(file_path).suffix.lower()
    return ext, _EXTENSION_MAP.get(ext, "unknown")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/unit/test_file_types.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/logbee_codex_diff_capture/file_types.py tests/unit/test_file_types.py
git commit -m "feat: add extension-based file type classifier"
```

### Task 3: Implement Git Numstat Parsing via TDD

**Files:**
- Create: `src/logbee_codex_diff_capture/git_numstat.py`
- Create: `tests/unit/test_git_numstat.py`

- [ ] **Step 1: Write failing parser tests**

```python
from logbee_codex_diff_capture.git_numstat import parse_numstat_output


def test_parse_regular_numstat_rows():
    text = "3\t1\tsrc/app.py\n2\t0\tREADME.md\n"
    rows = parse_numstat_output(text)
    assert rows == [
        {"file_path": "src/app.py", "lines_added": 3, "lines_deleted": 1},
        {"file_path": "README.md", "lines_added": 2, "lines_deleted": 0},
    ]


def test_parse_binary_row_normalizes_to_zero():
    text = "-\t-\tassets/logo.png\n"
    rows = parse_numstat_output(text)
    assert rows == [{"file_path": "assets/logo.png", "lines_added": 0, "lines_deleted": 0}]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/unit/test_git_numstat.py -q`
Expected: FAIL because parser does not exist.

- [ ] **Step 3: Add minimal parser implementation**

```python
def _parse_count(value: str) -> int:
    if value == "-":
        return 0
    return int(value)


def parse_numstat_output(output: str) -> list[dict[str, int | str]]:
    rows: list[dict[str, int | str]] = []
    for line in output.splitlines():
        if not line.strip():
            continue
        added_str, deleted_str, file_path = line.split("\t", 2)
        rows.append(
            {
                "file_path": file_path,
                "lines_added": _parse_count(added_str),
                "lines_deleted": _parse_count(deleted_str),
            }
        )
    return rows
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/unit/test_git_numstat.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/logbee_codex_diff_capture/git_numstat.py tests/unit/test_git_numstat.py
git commit -m "feat: add git numstat parser"
```

### Task 4: Add DuckDB Schema and Write Helpers via TDD

**Files:**
- Create: `src/logbee_codex_diff_capture/db.py`
- Create: `src/logbee_codex_diff_capture/config.py`
- Create: `tests/unit/test_db_schema_and_writes.py`

- [ ] **Step 1: Write failing DB tests**

```python
import duckdb

from logbee_codex_diff_capture.db import ensure_schema, insert_capture, insert_file_change_stat


def test_schema_creation_and_writes(tmp_path):
    db_path = tmp_path / "logbee.duckdb"
    con = duckdb.connect(str(db_path))

    ensure_schema(con)
    capture_id = insert_capture(
        con,
        {
            "captured_at": "2026-05-24T10:00:00Z",
            "source": "codex",
            "hook_name": "post-edit",
            "session_id": None,
            "git_root": "/tmp/repo",
            "status": "success",
            "raw_payload_json": "{}",
        },
    )
    insert_file_change_stat(
        con,
        {
            "capture_id": capture_id,
            "file_path": "a.py",
            "file_extension": ".py",
            "file_type": "python",
            "lines_added": 3,
            "lines_deleted": 1,
        },
    )

    rows = con.execute("SELECT total_changed_lines FROM file_change_stats").fetchall()
    assert rows == [(4,)]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/unit/test_db_schema_and_writes.py -q`
Expected: FAIL because DB helpers do not exist.

- [ ] **Step 3: Implement schema and insert helpers**

```python
# src/logbee_codex_diff_capture/config.py
from pathlib import Path
import os


def default_db_path() -> str:
    return os.environ.get("LOGBEE_DB_PATH", str(Path(".logbee") / "logbee.duckdb"))
```

```python
# src/logbee_codex_diff_capture/db.py
import duckdb


def ensure_schema(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS captures (
            capture_id BIGINT PRIMARY KEY,
            captured_at TIMESTAMP,
            source TEXT,
            hook_name TEXT,
            session_id TEXT,
            git_root TEXT,
            status TEXT,
            raw_payload_json TEXT
        )
        """
    )
    con.execute(
        """
        CREATE SEQUENCE IF NOT EXISTS captures_seq START 1
        """
    )
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS file_change_stats (
            capture_id BIGINT,
            file_path TEXT,
            file_extension TEXT,
            file_type TEXT,
            lines_added INTEGER,
            lines_deleted INTEGER,
            total_changed_lines INTEGER
        )
        """
    )


def insert_capture(con: duckdb.DuckDBPyConnection, row: dict) -> int:
    capture_id = con.execute("SELECT nextval('captures_seq')").fetchone()[0]
    con.execute(
        """
        INSERT INTO captures (
            capture_id, captured_at, source, hook_name, session_id, git_root, status, raw_payload_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            capture_id,
            row["captured_at"],
            row["source"],
            row["hook_name"],
            row["session_id"],
            row["git_root"],
            row["status"],
            row["raw_payload_json"],
        ],
    )
    return int(capture_id)


def insert_file_change_stat(con: duckdb.DuckDBPyConnection, row: dict) -> None:
    total = int(row["lines_added"]) + int(row["lines_deleted"])
    con.execute(
        """
        INSERT INTO file_change_stats (
            capture_id, file_path, file_extension, file_type, lines_added, lines_deleted, total_changed_lines
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        [
            row["capture_id"],
            row["file_path"],
            row["file_extension"],
            row["file_type"],
            row["lines_added"],
            row["lines_deleted"],
            total,
        ],
    )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/unit/test_db_schema_and_writes.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/logbee_codex_diff_capture/config.py src/logbee_codex_diff_capture/db.py tests/unit/test_db_schema_and_writes.py
git commit -m "feat: add duckdb schema and write helpers"
```

### Task 5: Implement Collector Success Path via TDD

**Files:**
- Create: `src/logbee_codex_diff_capture/collector.py`
- Create: `tests/integration/test_collector_capture_success.py`

- [ ] **Step 1: Write failing integration test for successful capture**

```python
import json
import subprocess
from pathlib import Path

import duckdb


def test_collector_success(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)

    (repo / "a.py").write_text("print('a')\n")
    subprocess.run(["git", "add", "a.py"], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-m", "init"], cwd=repo, check=True)

    (repo / "a.py").write_text("print('a')\nprint('b')\n")

    db_path = tmp_path / "logbee.duckdb"
    cmd = [
        "uv", "run", "-m", "logbee_codex_diff_capture.collector",
        "--hook-name", "post-edit",
        "--payload", json.dumps({"session_id": "s1"}),
        "--db-path", str(db_path),
    ]
    subprocess.run(cmd, cwd=repo, check=True)

    con = duckdb.connect(str(db_path))
    capture_count = con.execute("SELECT COUNT(*) FROM captures").fetchone()[0]
    file_rows = con.execute("SELECT file_path, file_type FROM file_change_stats").fetchall()
    assert capture_count == 1
    assert file_rows == [("a.py", "python")]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/integration/test_collector_capture_success.py -q`
Expected: FAIL because collector module/CLI does not exist.

- [ ] **Step 3: Implement minimal collector success flow**

```python
import argparse
import datetime as dt
import json
import subprocess

import duckdb

from .db import ensure_schema, insert_capture, insert_file_change_stat
from .file_types import classify_file_type
from .git_numstat import parse_numstat_output


def _utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def _git_root() -> str:
    return subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()


def _git_numstat() -> str:
    return subprocess.check_output(["git", "diff", "--numstat"], text=True)


def run_capture(hook_name: str, payload_json: str, db_path: str) -> int:
    payload = json.loads(payload_json)
    con = duckdb.connect(db_path)
    ensure_schema(con)

    git_root = _git_root()
    capture_id = insert_capture(
        con,
        {
            "captured_at": _utc_now(),
            "source": "codex",
            "hook_name": hook_name,
            "session_id": payload.get("session_id"),
            "git_root": git_root,
            "status": "success",
            "raw_payload_json": payload_json,
        },
    )

    for row in parse_numstat_output(_git_numstat()):
        ext, file_type = classify_file_type(str(row["file_path"]))
        insert_file_change_stat(
            con,
            {
                "capture_id": capture_id,
                "file_path": row["file_path"],
                "file_extension": ext,
                "file_type": file_type,
                "lines_added": row["lines_added"],
                "lines_deleted": row["lines_deleted"],
            },
        )

    return capture_id


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--hook-name", required=True)
    parser.add_argument("--payload", required=True)
    parser.add_argument("--db-path", default=".logbee/logbee.duckdb")
    args = parser.parse_args()
    run_capture(args.hook_name, args.payload, args.db_path)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/integration/test_collector_capture_success.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/logbee_codex_diff_capture/collector.py tests/integration/test_collector_capture_success.py
git commit -m "feat: implement collector success capture path"
```

### Task 6: Implement Collector Failure Handling via TDD

**Files:**
- Create: `tests/integration/test_collector_capture_git_failure.py`
- Modify: `src/logbee_codex_diff_capture/collector.py`

- [ ] **Step 1: Write failing test for non-git failure behavior**

```python
import json
import subprocess

import duckdb


def test_collector_non_git_still_writes_failed_capture(tmp_path):
    workdir = tmp_path / "nongit"
    workdir.mkdir()
    db_path = tmp_path / "logbee.duckdb"

    cmd = [
        "uv", "run", "-m", "logbee_codex_diff_capture.collector",
        "--hook-name", "post-edit",
        "--payload", json.dumps({"session_id": "s2"}),
        "--db-path", str(db_path),
    ]
    subprocess.run(cmd, cwd=workdir, check=True)

    con = duckdb.connect(str(db_path))
    status = con.execute("SELECT status FROM captures ORDER BY capture_id DESC LIMIT 1").fetchone()[0]
    file_count = con.execute("SELECT COUNT(*) FROM file_change_stats").fetchone()[0]

    assert status == "git_error"
    assert file_count == 0
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/integration/test_collector_capture_git_failure.py -q`
Expected: FAIL because collector currently raises and exits.

- [ ] **Step 3: Update collector to persist failed capture rows**

```python
# in run_capture(...)
status = "success"
git_root = None
numstat_output = ""

try:
    git_root = _git_root()
    numstat_output = _git_numstat()
except subprocess.CalledProcessError:
    status = "git_error"

capture_id = insert_capture(
    con,
    {
        "captured_at": _utc_now(),
        "source": "codex",
        "hook_name": hook_name,
        "session_id": payload.get("session_id"),
        "git_root": git_root,
        "status": status,
        "raw_payload_json": payload_json,
    },
)

if status == "success":
    for row in parse_numstat_output(numstat_output):
        ext, file_type = classify_file_type(str(row["file_path"]))
        insert_file_change_stat(...)
```

- [ ] **Step 4: Run tests to verify it passes**

Run: `uv run pytest tests/integration/test_collector_capture_git_failure.py tests/integration/test_collector_capture_success.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/logbee_codex_diff_capture/collector.py tests/integration/test_collector_capture_git_failure.py
git commit -m "feat: persist failed capture row when git metadata is unavailable"
```

### Task 7: Add Readback CLI for Verification

**Files:**
- Create: `src/logbee_codex_diff_capture/cli.py`
- Modify: `pyproject.toml`
- Create: `tests/unit/test_cli_readback.py`

- [ ] **Step 1: Write failing tests for latest capture and file stats commands**

```python
import duckdb
import subprocess


def test_latest_capture_command_outputs_json(tmp_path):
    db_path = tmp_path / "db.duckdb"
    con = duckdb.connect(str(db_path))
    con.execute("CREATE TABLE captures (capture_id BIGINT, hook_name TEXT, status TEXT, raw_payload_json TEXT)")
    con.execute("INSERT INTO captures VALUES (1, 'post-edit', 'success', '{\"k\":1}')")

    proc = subprocess.run(
        ["uv", "run", "-m", "logbee_codex_diff_capture.cli", "latest-capture", "--db-path", str(db_path)],
        check=True,
        capture_output=True,
        text=True,
    )

    assert '"capture_id": 1' in proc.stdout
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/unit/test_cli_readback.py -q`
Expected: FAIL because CLI module does not exist.

- [ ] **Step 3: Implement minimal CLI readback commands**

```python
import argparse
import json
import duckdb


def latest_capture(db_path: str) -> None:
    con = duckdb.connect(db_path)
    row = con.execute(
        "SELECT capture_id, hook_name, status, raw_payload_json FROM captures ORDER BY capture_id DESC LIMIT 1"
    ).fetchone()
    print(json.dumps({
        "capture_id": row[0],
        "hook_name": row[1],
        "status": row[2],
        "raw_payload_json": row[3],
    }))


def latest_file_stats(db_path: str, path: str) -> None:
    con = duckdb.connect(db_path)
    row = con.execute(
        """
        SELECT file_path, file_type, lines_added, lines_deleted, total_changed_lines
        FROM file_change_stats
        WHERE file_path = ?
        ORDER BY capture_id DESC
        LIMIT 1
        """,
        [path],
    ).fetchone()
    print(json.dumps({
        "file_path": row[0],
        "file_type": row[1],
        "lines_added": row[2],
        "lines_deleted": row[3],
        "total_changed_lines": row[4],
    }))


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)

    latest_capture_cmd = sub.add_parser("latest-capture")
    latest_capture_cmd.add_argument("--db-path", default=".logbee/logbee.duckdb")

    latest_stats_cmd = sub.add_parser("latest-file-stats")
    latest_stats_cmd.add_argument("--db-path", default=".logbee/logbee.duckdb")
    latest_stats_cmd.add_argument("--path", required=True)

    args = parser.parse_args()

    if args.cmd == "latest-capture":
        latest_capture(args.db_path)
    elif args.cmd == "latest-file-stats":
        latest_file_stats(args.db_path, args.path)


if __name__ == "__main__":
    main()
```

```toml
# in pyproject.toml
[project.scripts]
logbee-capture = "logbee_codex_diff_capture.collector:main"
logbee-capture-inspect = "logbee_codex_diff_capture.cli:main"
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/unit/test_cli_readback.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/logbee_codex_diff_capture/cli.py pyproject.toml tests/unit/test_cli_readback.py
git commit -m "feat: add readback cli for manual verification"
```

### Task 8: Add Codex Hook Adapter and Setup Docs

**Files:**
- Create: `hooks/post-edit.sh`
- Create: `docs/sources/codex-hook-setup.md`
- Modify: `docs/sources/codex.md`

- [ ] **Step 1: Write failing documentation check test**

```python
from pathlib import Path


def test_hook_setup_doc_contains_post_edit_command():
    text = Path("docs/sources/codex-hook-setup.md").read_text()
    assert "post-edit" in text
    assert "logbee-capture" in text
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/unit/test_docs_hook_setup.py -q`
Expected: FAIL because docs/script do not exist.

- [ ] **Step 3: Add hook adapter and setup instructions**

```bash
# hooks/post-edit.sh
#!/usr/bin/env bash
set -euo pipefail

PAYLOAD_JSON="${1:-{}}"
DB_PATH="${LOGBEE_DB_PATH:-.logbee/logbee.duckdb}"

mkdir -p "$(dirname "$DB_PATH")"
uv run -m logbee_codex_diff_capture.collector \
  --hook-name post-edit \
  --payload "$PAYLOAD_JSON" \
  --db-path "$DB_PATH"
```

`docs/sources/codex-hook-setup.md` must include:
- the chosen hook surface (`post-edit`)
- how payload is passed
- local-only data handling note
- invocation example

- [ ] **Step 4: Run docs check test and chmod**

Run:

```bash
chmod +x hooks/post-edit.sh
uv run pytest tests/unit/test_docs_hook_setup.py -q
```

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add hooks/post-edit.sh docs/sources/codex-hook-setup.md docs/sources/codex.md tests/unit/test_docs_hook_setup.py
git commit -m "docs: add codex hook setup and adapter script"
```

### Task 9: Write Manual Verification Record and README Wiring

**Files:**
- Create: `docs/verification/codex-git-diff-capture-manual-checks.md`
- Modify: `README.md`

- [ ] **Step 1: Create verification note template with required sections**

```markdown
# Codex Git Diff Capture Manual Checks

## Environment
- Date:
- Branch:
- Python version:
- DuckDB version:

## Step 1: .py edit
- git numstat output:
- duckdb row output:
- match: yes/no

## Step 2: .json edit
- git numstat output:
- duckdb row output:
- match: yes/no

## Step 3: .md edit
- git numstat output:
- duckdb row output:
- match: yes/no

## Raw Payload Preservation
- sample capture row:
- missing fields verified NULL: yes/no

## Result
- Pass/Fail:
- Notes:
```

- [ ] **Step 2: Update README with quick-start capture and verify commands**

```markdown
## Codex Diff Capture V1

```bash
uv sync --dev

# simulate post-edit hook
uv run -m logbee_codex_diff_capture.collector --hook-name post-edit --payload '{"session_id":"demo"}'
uv run -m logbee_codex_diff_capture.cli latest-capture
```
```

- [ ] **Step 3: Run full automated test suite**

Run: `uv run pytest -q`
Expected: PASS.

- [ ] **Step 4: Execute manual checks and fill verification document**

Run the exact manual-check commands from the “Validation First” section and paste outputs into:
- `docs/verification/codex-git-diff-capture-manual-checks.md`

Expected: all `.py`, `.json`, `.md` rows match git numstat counts.

- [ ] **Step 5: Commit**

```bash
git add docs/verification/codex-git-diff-capture-manual-checks.md README.md
git commit -m "docs: add codex diff capture verification evidence and usage"
```

### Task 10: Final Verification Gate

**Files:**
- Verify only (no new files)

- [ ] **Step 1: Run complete automated gate**

Run:

```bash
uv run pytest tests/unit/test_file_types.py -q
uv run pytest tests/unit/test_git_numstat.py -q
uv run pytest tests/unit/test_db_schema_and_writes.py -q
uv run pytest tests/unit/test_cli_readback.py -q
uv run pytest tests/integration/test_collector_capture_success.py -q
uv run pytest tests/integration/test_collector_capture_git_failure.py -q
uv run pytest -q
```

Expected: all PASS.

- [ ] **Step 2: Run explicit data integrity queries**

```bash
uv run python - <<'PY'
import duckdb
con = duckdb.connect('.logbee/logbee.duckdb')
print(con.execute("SELECT COUNT(*) FROM captures").fetchall())
print(con.execute("SELECT COUNT(*) FROM file_change_stats").fetchall())
print(con.execute("SELECT COUNT(*) FROM file_change_stats WHERE total_changed_lines != lines_added + lines_deleted").fetchall())
PY
```

Expected:
- captures count `>= 1`
- file_change_stats count `>= 1`
- integrity mismatch count `0`

- [ ] **Step 3: Verify docs are aligned with implemented behavior**

Check:
- `docs/sources/codex.md`
- `docs/sources/codex-hook-setup.md`
- `docs/verification/codex-git-diff-capture-manual-checks.md`

Expected: no claims about token capture, transcript parsing, Claude support, or edited-line metric in V1.

- [ ] **Step 4: Commit final polish (if any)**

```bash
git add -A
git commit -m "chore: final verification and docs consistency pass"
```

- [ ] **Step 5: Prepare PR summary**

Include:
- scope delivered
- automated test results
- manual verification evidence locations
- deferred items explicitly listed

## Self-Review

### 1. Spec coverage

Covered requirements from `docs/superpowers/specs/2026-05-24-codex-git-diff-capture-design.md`:
- Codex-only first slice: Tasks 5, 8
- one hook surface: Task 8 (`post-edit`)
- raw capture preservation: Tasks 4, 5, 6
- normalized per-file git stats: Tasks 3, 4, 5
- extension classification with unknown fallback: Task 2
- failure behavior with partial truth: Task 6
- manual verification for `.py`, `.json`, `.md`: Validation section + Task 9
- verification after each edit step: Manual checks section

No uncovered spec requirement found.

### 2. Placeholder scan

No `TBD`, `TODO`, or “implement later” placeholders remain. Commands, files, and expected outputs are explicit.

### 3. Type consistency

Core names are consistent across tasks:
- package: `logbee_codex_diff_capture`
- collector entry point: `logbee_codex_diff_capture.collector`
- tables: `captures`, `file_change_stats`
- fields: `lines_added`, `lines_deleted`, `total_changed_lines`

Plan complete and saved to `docs/superpowers/plans/2026-05-24-codex-git-diff-capture-implementation-plan.md`. Two execution options:

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

**Which approach?**
