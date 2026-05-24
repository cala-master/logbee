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
