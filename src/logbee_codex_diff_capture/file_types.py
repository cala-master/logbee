from pathlib import Path

_EXTENSION_MAP = {
    ".py": "python",
    ".json": "json",
    ".md": "markdown",
}


def classify_file_type(file_path: str) -> tuple[str, str]:
    ext = Path(file_path).suffix.lower()
    return ext, _EXTENSION_MAP.get(ext, "unknown")
