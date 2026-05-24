# Decision Log

## Decided

### 2026-05-23

- Project name: `logbee`.
- Initial target sources: Claude Code and Codex.
- GitHub Copilot is out of scope for now.
- Local-first is the default direction.
- Documentation-first initialization happens before implementation.

### 2026-05-24

- Python dependency management and command execution standardize on `uv` for MVP implementation slices.

## Undecided

### Storage

DuckDB is likely, but not final.

### UI

Streamlit vs terminal dashboard vs Grafana remains open. Grafana is a future option, not an MVP commitment.

### Language

Python is likely for the MVP. Rust is explicitly postponed.

### Trace UI

Not required for the MVP unless a stronger use case appears.

### MLflow

Likely not needed for the MVP.

### OpenTelemetry

Possible future integration, not part of the MVP baseline.

### Source Adapter Depth

Claude Code and Codex are in scope, but adapter depth and signal coverage may differ.
