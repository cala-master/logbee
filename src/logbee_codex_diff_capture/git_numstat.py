
def _parse_count(value: str) -> int:
    if value == "-":
        return 0
    return int(value)


def parse_numstat_output(output: str) -> list[dict[str, int | str]]:
    rows: list[dict[str, int | str]] = []
    for line in output.splitlines():
        if not line.strip():
            continue
        added_str, deleted_str, file_path = line.split("\t", 2)
        rows.append(
            {
                "file_path": file_path,
                "lines_added": _parse_count(added_str),
                "lines_deleted": _parse_count(deleted_str),
            }
        )
    return rows
