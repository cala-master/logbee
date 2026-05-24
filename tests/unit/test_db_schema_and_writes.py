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
