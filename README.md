# logbee

logbee is a local-first observability tool for coding agents. It is intended to collect local signals from agent activity, preserve raw observations, and turn them into useful local session summaries and change metrics.

logbee is not a cloud monitoring platform, team SaaS product, trace-heavy enterprise stack, or a generic agent framework. The MVP is focused on understanding local agent behavior for developers working with Claude Code and Codex.

Current MVP direction:
- collect raw local signals where available
- normalize them into queryable local data
- report on sessions, tool usage, duration, git changes, and token usage when available

Architecture is intentionally not finalized. Python, DuckDB, and a lightweight local dashboard are likely directions, but they are not locked in yet. For Python workflows in this repo, use `uv` for dependency management and command execution.

Initial target sources:
- Claude Code
- Codex

Out of scope for now:
- GitHub Copilot

Docs:
- [Product Brief](docs/product-brief.md)
- [Requirements](docs/requirements.md)
- [Principles](docs/principles.md)
- [Ubiquitous Language](docs/ubiquitous-language.md)
- [Architecture Notes](docs/architecture/README.md)
- [Source Adapters](docs/sources/README.md)
- [Verification](docs/verification/README.md)
- [Backlog](docs/backlog.md)

## Codex Diff Capture V1

```bash
uv sync --dev

# simulate post-edit hook capture
uv run -m logbee_codex_diff_capture.collector --hook-name post-edit --payload '{"session_id":"demo"}'
uv run -m logbee_codex_diff_capture.cli latest-capture
```
