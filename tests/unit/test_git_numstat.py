from logbee_codex_diff_capture.git_numstat import parse_numstat_output


def test_parse_regular_numstat_rows():
    text = "3\t1\tsrc/app.py\n2\t0\tREADME.md\n"
    rows = parse_numstat_output(text)
    assert rows == [
        {"file_path": "src/app.py", "lines_added": 3, "lines_deleted": 1},
        {"file_path": "README.md", "lines_added": 2, "lines_deleted": 0},
    ]


def test_parse_binary_row_normalizes_to_zero():
    text = "-\t-\tassets/logo.png\n"
    rows = parse_numstat_output(text)
    assert rows == [{"file_path": "assets/logo.png", "lines_added": 0, "lines_deleted": 0}]
