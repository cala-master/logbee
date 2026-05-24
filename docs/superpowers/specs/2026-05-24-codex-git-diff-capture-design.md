# Codex Git Diff Capture Design

## Status

Proposed design for the first implementation slice.

## Goal

Implement a Codex-only first slice that captures git-based file change stats after edit steps, preserves the raw observation, and stores normalized per-file metrics in a minimal local DuckDB database.

## Scope

In scope:
- Codex only
- One hook surface to prove the collector path
- Post-edit style capture timing
- Raw capture preservation
- Per-file git diff stats
- File type classification from extension
- Manual verification using `.py`, `.json`, and `.md` edits

Out of scope:
- Claude Code support
- Transcript parsing
- Token usage capture
- Tool-level normalization beyond the capture event
- Semantic edited-line inference
- AST parsing
- Cloud sync or remote telemetry

## Assumptions

- Codex exposes at least one usable post-edit or post-tool hook surface for local execution.
- Git is available in the target repository and remains the source of truth for file change counts.
- Some hook payload fields may be absent. Missing fields must be stored as unavailable rather than fabricated.
- Python execution and dependency management for this slice are standardized on `uv` (`uv sync`, `uv run ...`).
- The first slice should prove end-to-end capture behavior, not finalize long-term storage or UI architecture.

## Done Definition

This slice is done when:
- a Codex hook invokes a local collector after an edit step
- the collector stores one raw capture row per invocation in DuckDB
- the collector stores normalized per-file added and deleted line stats for changed files seen at capture time
- file type is classified from extension with an explicit unknown fallback
- verification notes show git-based diff stats after each edit step for touched files
- manual verification confirms stored counts match git output for `.py`, `.json`, and `.md` examples

## Architecture

The first slice adds a Codex-specific adapter path only. A Codex hook invokes a local Python collector script. The collector receives the raw hook payload, records the capture immediately, computes current git diff stats for changed files, classifies file type from extension, and writes normalized per-file rows to DuckDB.

The important boundary is between the Codex-specific hook adapter and the normalized storage model. The adapter knows the Codex payload shape. The storage layer only knows about captures and file change stats. This keeps the first slice honest while leaving a clean seam for a later Claude Code adapter.

High-level flow:

`Codex hook -> collector -> raw capture row -> git diff stat extraction -> normalized file change rows -> DuckDB`

## Capture Timing

The preferred trigger is a post-edit hook where available. If Codex exposes multiple relevant hook surfaces, V1 should choose one concrete surface and document that choice explicitly.

Each hook invocation creates a new capture event. The capture represents what git reports at that moment, not an attempt to reconstruct a full semantic edit history.

Collector and verification commands should be executed through `uv run ...` to keep Python runtime behavior and dependency resolution consistent.

## Data Model

Use two tables in V1.

### `captures`

One row per hook invocation.

Suggested fields:
- `capture_id`
- `captured_at`
- `source` with value `codex`
- `hook_name`
- `session_id` when available, otherwise `NULL`
- `git_root`
- `status`
- `raw_payload_json`

Purpose:
- preserve the raw observation
- retain enough context to debug normalization behavior
- make missing source fields explicit

### `file_change_stats`

One row per changed file observed in a capture.

Suggested fields:
- `capture_id`
- `file_path`
- `file_extension`
- `file_type`
- `lines_added`
- `lines_deleted`
- `total_changed_lines`

Rules:
- `total_changed_lines = lines_added + lines_deleted`
- do not store `edited_lines` in V1
- create rows only for files that git reports as changed at capture time

## Git Diff Rules

Git is the source of truth for file change metrics. V1 should track:
- file path
- file extension
- normalized file type
- lines added
- lines deleted
- total changed lines

V1 should not claim a native edited-line metric because git does not provide one directly. If a replacement approximation is ever added later, it must be defined explicitly and documented as inferred.

The collector should use git output that is stable and easy to verify, such as numstat-style counts, rather than parsing full patch bodies unless necessary.

## File Type Classification

File type classification should be simple and extension-based. Initial examples:
- `.py -> python`
- `.json -> json`
- `.md -> markdown`

Requirements:
- preserve the raw extension
- map known extensions to a small normalized vocabulary
- use `unknown` for unmapped extensions

Do not attempt content-based language detection in this slice.

## Error Handling

The collector must prefer partial truth over failure amplification.

Rules:
- if optional hook fields are missing, store `NULL` and continue
- if the repository is not a git repo or git diff fails, still write the `captures` row with a failure status and no file rows
- if a file extension is unknown, store the raw extension and `file_type = unknown`
- do not fabricate session lifecycle, token usage, or edited-line metrics

## Verification

Manual verification should prove the slice with concrete file changes.

Verification steps:
1. Make a `.py` edit that changes git line counts.
2. Trigger the hook capture.
3. Record git-based diff stats for the touched file immediately after that edit step.
4. Repeat for `.json` and `.md`.
5. Query DuckDB and confirm the stored `lines_added` and `lines_deleted` values match git output.
6. Confirm the raw payload is preserved in `captures`.
7. Confirm missing optional fields remain `NULL` or unavailable instead of being inferred.

The workflow requirement is specific: capture git-based diff stats after each edit step for the files touched in that step, not only once at the end.

## Open Decisions Deferred

These are intentionally deferred beyond V1:
- exact long-term normalized session model
- Claude Code adapter design
- token usage ingestion
- transcript ingestion
- dashboard choice
- edited-line approximation
- multi-hook aggregation strategy

## Recommended Implementation Shape

Keep the first slice small:
- one Codex hook integration
- one Python collector entry point
- one minimal DuckDB schema for `captures` and `file_change_stats`
- one extension classifier module or function
- one manual verification note covering `.py`, `.json`, and `.md`
- one `uv`-based developer workflow for install, run, and test commands

This shape is local-first, easy to verify, and useful before broader event normalization exists.
