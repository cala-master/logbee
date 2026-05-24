import subprocess

import duckdb


def test_latest_capture_command_outputs_json(tmp_path):
    db_path = tmp_path / "db.duckdb"
    con = duckdb.connect(str(db_path))
    con.execute(
        """
        CREATE TABLE captures (
            capture_id BIGINT,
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
        INSERT INTO captures VALUES
        (1, NOW(), 'codex', 'post-edit', NULL, '/tmp/repo', 'success', '{"k":1}')
        """
    )
    con.close()

    proc = subprocess.run(
        ["uv", "run", "-m", "logbee_codex_diff_capture.cli", "latest-capture", "--db-path", str(db_path)],
        check=True,
        capture_output=True,
        text=True,
    )

    assert '"capture_id": 1' in proc.stdout
