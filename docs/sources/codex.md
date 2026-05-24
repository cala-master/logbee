# Codex Source Profile

## Expected Source Type

Hooks, transcripts, logs, or equivalent local signals where available.

## V1 Decision (2026-05-24)

- Chosen capture surface: one `post-edit` hook path.
- Collector entry point: `uv run -m logbee_codex_diff_capture.collector`.
- Storage shape: `captures` and `file_change_stats` in local DuckDB.
- Missing optional fields are stored as `NULL`/unavailable, not inferred.

## Likely Strong Signals

- session lifecycle
- tool events
- command execution
- timestamps
- transcript or run data

## Open Questions

- exact token usage availability
- exact event schema
- how subagents are represented
- how portable the event model is across Codex environments
- whether all required signals are available from hooks or need transcript parsing
