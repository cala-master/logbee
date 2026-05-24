# Verification

Verification for logbee should stay close to the product claims. The project should prove that it captures source signals honestly, preserves raw inputs, normalizes data predictably, and keeps data local by default.

## Verification Areas

- documentation review
- source-adapter assumptions review
- schema review
- fixture-based tests
- hook event replay
- git diff validation
- dashboard smoke checks
- privacy checks
- regression checks
- source-specific verification for Claude Code and Codex

## Notes

- Verification should confirm missing data is represented explicitly.
- Verification should confirm raw inputs remain available for debugging.
- Verification should confirm file-change metrics come from git-derived data.
