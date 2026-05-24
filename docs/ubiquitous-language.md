# Ubiquitous Language

## Agent Session

A bounded period of work performed by a source agent that logbee treats as one trackable unit.

## Source Agent

An external coding agent that produces local signals. Claude Code and Codex are source agents.

## Source Adapter

A source-specific component that converts source-specific data into logbee's normalized model while preserving raw input.

## Hook Event

An event emitted by a local hook or equivalent callback surface when available.

## Tool Event

A source-specific record that indicates a tool-related action occurred.

## Tool Call

A concrete invocation of a tool or equivalent action when the source exposes that level of detail.

## Raw Event

An event captured directly from a source with minimal transformation.

## Raw Observation

Any captured source signal, even if it is not a clean event record. This may include logs, transcript fragments, or derived observations from local files.

## Normalized Event

A logbee-defined event shape used for cross-source querying and reporting.

## Session Summary

A compact view of a session including timing, actions, change metrics, and signal availability.

## Token Usage

Any observable token-count metadata associated with a session, step, tool, or event.

## File Change

A changed file associated with a session, ideally backed by git diff data.

## Git Diff Stats

Added and deleted line counts derived from git output. These are the source of truth for file-change metrics.

## Iteration

One focused pass of work on the repo, requirements, or implementation.

## Dashboard

A local interface that explains session behavior and metrics.

## Collector

The logbee component that ingests local source signals and stores raw observations.

## Verification

The checks used to prove that collection, normalization, and reporting behave as intended.

## Signal Quality

An explicit statement of whether a field is confirmed, inferred, or unavailable.

## Notes

- Claude Code and Codex are Source Agents.
- A Source Adapter converts source-specific data into logbee's normalized model.
- Some Source Agents may not provide all fields.
- Missing data should be represented explicitly, not guessed.
- Git diff stats are the source of truth for file-change metrics.
