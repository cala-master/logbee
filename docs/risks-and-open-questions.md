# Risks And Open Questions

## Risks

- Claude Code and Codex may expose very different local observability surfaces.
- Token usage may be missing, inconsistent, or only available at some levels.
- Transcript parsing may be required where hooks are incomplete.
- Raw data retention may create local privacy concerns if not designed carefully.
- Git attribution to a session may be less direct than event attribution.

## Open Questions

- What is the first trustworthy local signal path for each source?
- What is the normalized session boundary if the source does not expose one directly?
- Which fields should be required vs optional in the first normalized model?
- Is a terminal report enough for the first useful MVP, or is a lightweight dashboard required?
