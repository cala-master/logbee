import duckdb


def ensure_schema(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(
        """
        CREATE SEQUENCE IF NOT EXISTS captures_seq START 1
        """
    )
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
            row.get("session_id"),
            row.get("git_root"),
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
