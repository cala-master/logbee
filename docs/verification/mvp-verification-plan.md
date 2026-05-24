# MVP Verification Plan

## Scenarios

1. Claude Code-like hook event is captured.
2. Codex-like hook event is captured.
3. Raw event is persisted.
4. Session is identified.
5. Tool event duration is calculated.
6. Git diff stats are collected.
7. Lines added and deleted are correct.
8. Token usage is stored when present.
9. Missing token usage does not break the flow.
10. Missing tool-call detail does not break the flow.
11. Dashboard or report can show a session summary.
12. All data remains local.
13. Source adapter can mark fields as unavailable, inferred, or confirmed.
14. Raw input remains available for debugging.

## Expected Verification Methods

- fixture replay for source-specific inputs
- normalization checks for confirmed, inferred, and unavailable fields
- git diff fixture validation
- local-only storage checks
- smoke checks for the first reporting surface
