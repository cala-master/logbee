# Codex Git Diff Capture Manual Checks

## Environment
- Date: 2026-05-24
- Branch: codex-git-diff-capture-spec
- Python version: 3.12.13
- DuckDB version: v1.5.3

## Step 1: .py edit
- git numstat output: `1  0  examples/verify_step.py`
- duckdb row output: `{"file_path":"examples/verify_step.py","file_type":"python","lines_added":1,"lines_deleted":0,"total_changed_lines":1}`
- match: yes

## Step 2: .json edit
- git numstat output: `1  1  examples/verify_step.json`
- duckdb row output: `{"file_path":"examples/verify_step.json","file_type":"json","lines_added":1,"lines_deleted":1,"total_changed_lines":2}`
- match: yes

## Step 3: .md edit
- git numstat output: `2  0  examples/verify_step.md`
- duckdb row output: `{"file_path":"examples/verify_step.md","file_type":"markdown","lines_added":2,"lines_deleted":0,"total_changed_lines":2}`
- match: yes

## Raw Payload Preservation
- sample capture row: `{"capture_id":3,"source":"codex","hook_name":"post-edit","session_id":"manual-3","status":"success","raw_payload_json":"{\"session_id\":\"manual-3\"}"}`
- missing fields verified NULL: yes (`session_id` is `NULL` for payload `{}` in `capture_id=4`)

## Result
- Pass/Fail: Pass
- Notes: Initial manual attempt with untracked files produced no file rows because `git diff --numstat` excludes untracked files. Verification was rerun with tracked baseline files and succeeded.
