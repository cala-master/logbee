from pathlib import Path


def test_hook_setup_doc_contains_post_edit_command():
    text = Path("docs/sources/codex-hook-setup.md").read_text()
    assert "post-edit" in text
    assert "uv run -m logbee_codex_diff_capture.collector" in text
