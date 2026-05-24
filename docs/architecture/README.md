# Architecture Notes

Architecture is not finalized. This directory captures likely directions, decision rules, and open choices without pretending the implementation shape is settled.

## Possible Directions

- Python collector + DuckDB + Streamlit
- Python collector + DuckDB + terminal dashboard
- Python collector + DuckDB + Grafana as a future option
- Python workflow standardized on `uv` for dependency management and command execution
- source-adapter-based collector for Claude Code and Codex
- OpenTelemetry-based future option
- Rust-based future option

## Placeholder High-Level Flow

Agent source signals -> source adapter -> collector -> raw event or observation store -> normalized store -> dashboard or report

This is a placeholder flow, not a final architecture.

## Decision Rules

- Decisions must have rationale.
- Decisions should be reversible when possible.
- Dependencies require justification.
- Local-first is the default.
- Source-specific assumptions must be documented.
- Python runtime and tooling commands should default to `uv sync` and `uv run ...`.
