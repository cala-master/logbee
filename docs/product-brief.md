# Product Brief

## Problem Statement

Developers can use coding agents heavily without a clear local record of what those agents did, how much work they produced, how long actions took, what changed in git, or what usage signals were available.

## Target User

Individual developers who use local coding agents and want practical visibility into session behavior, output, and change volume.

## Why This Project Exists

Local coding agents are useful, but their behavior is often only partially visible. logbee exists to collect the signals that are available locally and turn them into useful summaries without requiring a hosted platform.

## MVP Value

The MVP should help a developer answer simple questions:
- What happened in this agent session?
- Which tools or actions were used?
- How long did they take?
- What files changed?
- How many lines were added or deleted?
- Was token usage available?

## Initial Target Sources

- Claude Code
- Codex

## Out Of Scope For Now

- GitHub Copilot
- MLflow
- Grafana
- LangSmith
- OpenTelemetry
- Rust implementation
- cloud sync
- team SaaS

## Success Definition

The initial version is useful if it can capture local signals from Claude Code and Codex where available, preserve raw observations, normalize them into a local queryable model, and produce a trustworthy local session summary without pretending missing data exists.

## Name Rationale

logbee observes local agent activity like a small worker bee: lightweight, local-first, useful, and focused on collecting signals without getting in the developer's way.
