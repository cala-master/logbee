import argparse
import datetime as dt
import json
import subprocess
from pathlib import Path

import duckdb

from .config import default_db_path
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
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(db_path)
    ensure_schema(con)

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
    parser.add_argument("--db-path", default=default_db_path())
    args = parser.parse_args()
    run_capture(args.hook_name, args.payload, args.db_path)


if __name__ == "__main__":
    main()
