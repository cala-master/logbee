# Logbee Agent Guide

## Project Purpose

logbee exists to help developers understand what local coding agents do: what actions they take, how long they take, what they change, and what usage signals are observable locally.

## MVP Goal

Initialize a local-first product that can ingest observable local signals from Claude Code and Codex, preserve raw inputs, normalize useful session data, and present local summaries without overcommitting to architecture too early.

## Important Scope Boundaries

- In scope for the initial version: Claude Code and Codex.
- Out of scope for now: GitHub Copilot.
- Not selected for MVP: MLflow, Grafana, LangSmith, OpenTelemetry, Rust, cloud sync, team SaaS.
- Architecture is intentionally still open.

## Behavioral Rules For Coding Agents

This repository is influenced by the working style described in the Andrej Karpathy skills repository:
https://github.com/multica-ai/andrej-karpathy-skills/tree/main

Use the ideas, not large copied text.

- Think before coding.
- State assumptions and uncertainties explicitly.
- Simplicity first.
- Prefer minimum useful structure over speculative abstractions.
- Make surgical changes.
- Create only files and code that clearly serve the current goal.
- Stay goal-driven.
- Define what done means before changing files.
- Verification before completion.

## Repository-Specific Rules

- Do not implement architecture before requirements are clarified.
- Preserve docs as the source of truth for scope and terminology.
- Do not introduce heavy dependencies without a decision-log entry.
- Use `uv` as the default Python dependency manager and runner for this repository.
- Run Python tools, scripts, and tests through `uv run ...` rather than calling `python`/`python3` directly.
- Do not add MLflow, Grafana, LangSmith, OpenTelemetry, or Rust unless explicitly decided.
- Do not add GitHub Copilot support unless scope changes explicitly.
- Keep MVP local-first.
- Prefer small, reviewable changes.
- Do not assume Claude Code and Codex expose identical event models.
- Document source-specific assumptions clearly.

## Required Workflow

1. Read `README.md`, `docs/product-brief.md`, `docs/requirements.md`, and `docs/principles.md`.
2. State assumptions.
3. Propose a small plan.
4. Make focused changes.
5. Update docs if decisions changed.
6. Add or update verification notes.

## Do Not Add Without Explicit Human Approval

- Runtime dependencies beyond what is needed for the currently approved slice
- Python packaging or dependency tooling other than `uv` for active MVP implementation work
- New source integrations outside Claude Code and Codex
- Cloud services, telemetry backends, or hosted sync
- Large framework scaffolds or plugin systems

## Privacy And Security Expectations

- Keep all data local by default.
- Preserve raw source data carefully and document retention assumptions.
- Prefer explicit unavailable or inferred fields over fabricated values.
- Treat transcripts, logs, prompts, commands, and repository paths as potentially sensitive.

## Keep It Simple

- Favor a documentation-first repo shape until the MVP requirements are stable.
- Prefer placeholders for undecided architecture over premature implementation.
- Use Git-derived file change data as the source of truth for change metrics.
