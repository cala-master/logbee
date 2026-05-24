import argparse
import json

import duckdb

from .config import default_db_path


def latest_capture(db_path: str) -> None:
    con = duckdb.connect(db_path)
    row = con.execute(
        """
        SELECT capture_id, captured_at, source, hook_name, session_id, git_root, status, raw_payload_json
        FROM captures
        ORDER BY capture_id DESC
        LIMIT 1
        """
    ).fetchone()
    if row is None:
        print(json.dumps({"error": "no_captures"}))
        return
    print(
        json.dumps(
            {
                "capture_id": row[0],
                "captured_at": str(row[1]),
                "source": row[2],
                "hook_name": row[3],
                "session_id": row[4],
                "git_root": row[5],
                "status": row[6],
                "raw_payload_json": row[7],
            }
        )
    )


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
    if row is None:
        print(json.dumps({"error": "file_not_found", "file_path": path}))
        return
    print(
        json.dumps(
            {
                "file_path": row[0],
                "file_type": row[1],
                "lines_added": row[2],
                "lines_deleted": row[3],
                "total_changed_lines": row[4],
            }
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)

    latest_capture_cmd = sub.add_parser("latest-capture")
    latest_capture_cmd.add_argument("--db-path", default=default_db_path())

    latest_stats_cmd = sub.add_parser("latest-file-stats")
    latest_stats_cmd.add_argument("--db-path", default=default_db_path())
    latest_stats_cmd.add_argument("--path", required=True)

    args = parser.parse_args()

    if args.cmd == "latest-capture":
        latest_capture(args.db_path)
    elif args.cmd == "latest-file-stats":
        latest_file_stats(args.db_path, args.path)


if __name__ == "__main__":
    main()
