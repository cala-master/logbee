# Requirements

## Functional Requirements

- Capture coding-agent activity from available local signals.
- Support Claude Code as a target source.
- Support Codex as a target source.
- Store raw events or raw observations.
- Normalize events into queryable local data.
- Track sessions.
- Track tool calls or equivalent actions when available.
- Track duration.
- Track command execution when available.
- Track git file changes.
- Track lines added and deleted.
- Track token usage when available.
- Handle missing token usage gracefully.
- Handle missing tool-level events gracefully.
- Provide a local dashboard or report.
- Keep all data local by default.

## Non-Functional Requirements

- Keep the MVP simple and local-first.
- Avoid architecture that is difficult to reverse.
- Prefer boring and well-understood technology.
- Preserve enough raw data for debugging and audit of normalization behavior.
- Work even when some source signals are partial or missing.

## Data Requirements

- Preserve raw source input for each captured observation.
- Maintain a normalized local model for cross-source queries.
- Record whether key fields are confirmed, inferred, or unavailable.
- Keep source-specific identifiers when available.
- Associate git diff stats with sessions when possible.

## UX Requirements

- Show a useful local session summary.
- Make missing data visible instead of silently omitting it.
- Explain whether a number is directly observed or inferred.
- Keep the MVP interface lightweight: local dashboard, terminal report, or both.

## Observability Requirements

- Record capture timestamps.
- Record source-agent identity.
- Record session lifecycle where observable.
- Record action or tool duration where derivable.
- Record enough metadata to trace how normalized records were produced.

## Security And Privacy Requirements

- Keep all data local by default.
- Avoid sending agent data to third-party services by default.
- Treat transcripts, logs, commands, prompts, and file paths as potentially sensitive.
- Document any retention assumptions before implementation.

## Source-Adapter Requirements

- Claude Code and Codex should be modeled as separate source adapters.
- Source adapters must isolate source-specific event schemas.
- Source adapters must map source-specific data into logbee's normalized model.
- Source adapters must preserve raw input data for audit and debugging.
- Source adapters must mark fields as confirmed, inferred, or unavailable where appropriate.
- Do not assume both sources expose the same events, metadata, or token information.

## Open Questions

- Which local signal surface is best for each source: hooks, transcripts, logs, or multiple inputs?
- How should subagents be represented in the normalized model?
- When tool duration is missing, which derivations are acceptable?
- What is the smallest useful dashboard or report for the MVP?
- What retention model is appropriate for potentially sensitive raw data?
