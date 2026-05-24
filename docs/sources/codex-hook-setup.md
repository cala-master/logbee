# Codex Hook Setup (V1)

This slice uses one hook surface: `post-edit`.

## Script location

Repository-managed script:
- `hooks/post-edit.sh`

If your Codex runtime expects `.codex/hooks/post-edit.sh`, copy or symlink the script there.

## Payload and invocation

The script accepts JSON payload as the first argument and forwards it directly:

```bash
uv run -m logbee_codex_diff_capture.collector \
  --hook-name post-edit \
  --payload '{"session_id":"demo"}' \
  --db-path .logbee/logbee.duckdb
```

## Privacy

All data remains local by default. No cloud or remote telemetry is part of this slice.
