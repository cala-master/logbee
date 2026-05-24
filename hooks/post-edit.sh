#!/usr/bin/env bash
set -euo pipefail

PAYLOAD_JSON="${1:-{}}"
DB_PATH="${LOGBEE_DB_PATH:-.logbee/logbee.duckdb}"

mkdir -p "$(dirname "$DB_PATH")"
uv run -m logbee_codex_diff_capture.collector \
  --hook-name post-edit \
  --payload "$PAYLOAD_JSON" \
  --db-path "$DB_PATH"
