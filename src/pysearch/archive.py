from __future__ import annotations

from pathlib import Path


def file_extension(name: str) -> str | None:
    path = Path(name)
    suffix = path.suffix.lower().lstrip(".")
    return suffix or None


def short_name(name: str) -> str:
    return Path(name).name


def is_archive_name(name: str, archive_extensions: set[str]) -> bool:
    ext = file_extension(name)
    if ext is None:
        return False
    return ext in archive_extensions
