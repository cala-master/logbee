from pathlib import Path
import os


def default_db_path() -> str:
    return os.environ.get("LOGBEE_DB_PATH", str(Path(".logbee") / "logbee.duckdb"))
