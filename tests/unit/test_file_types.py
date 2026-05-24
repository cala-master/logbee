from logbee_codex_diff_capture.file_types import classify_file_type


def test_classify_python():
    assert classify_file_type("a/b/c.py") == (".py", "python")


def test_classify_json():
    assert classify_file_type("config.json") == (".json", "json")


def test_classify_markdown():
    assert classify_file_type("README.md") == (".md", "markdown")


def test_classify_unknown_extension():
    assert classify_file_type("file.custom") == (".custom", "unknown")


def test_classify_no_extension():
    assert classify_file_type("Makefile") == ("", "unknown")
