import json
import subprocess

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
