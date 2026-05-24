# Source Adapters

Each coding agent may expose different observability data. logbee should isolate source-specific details behind source adapters so the normalized model can stay honest and useful.

## Source-Adapter Expectations

- Each source adapter isolates source-specific event schemas.
- Normalized data should distinguish between confirmed data and inferred data.
- Missing data should be represented explicitly, not guessed.
- Raw inputs should remain available for audit and debugging.

## Initial Target Sources

- Claude Code
- Codex

## Out Of Scope For Now

- GitHub Copilot
