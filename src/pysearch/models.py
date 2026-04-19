from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import IntFlag
from pathlib import Path
from typing import Iterable
import os


class ElementType(IntFlag):
    FILE = 1
    FOLDER = 2
    ARCHIVE = 4
    ENTRY = 8


@dataclass(frozen=True)
class SearchElement:
    name: str
    type: ElementType
    path: tuple["SearchElement", ...] = field(default_factory=tuple)
    size: int = -1
    compressed_size: int = -1
    last_modified: datetime | None = None
    attributes: str = "...."

    @classmethod
    def from_fs_path(
        cls,
        fs_path: Path,
        type_bits: ElementType,
        path: Iterable["SearchElement"] | None = None,
    ) -> "SearchElement":
        stat = fs_path.stat()
        attrs = [
            "R" if os.access(fs_path, os.R_OK) else ".",
            "W" if os.access(fs_path, os.W_OK) else ".",
            "X" if os.access(fs_path, os.X_OK) else ".",
            "H" if fs_path.name.startswith(".") else ".",
        ]
        return cls(
            name=str(fs_path),
            type=type_bits,
            path=tuple(path or ()),
            size=stat.st_size,
            compressed_size=-1,
            last_modified=datetime.fromtimestamp(stat.st_mtime),
            attributes="".join(attrs),
        )

    @classmethod
    def from_archive_entry(
        cls,
        entry_name: str,
        size: int,
        compressed_size: int,
        mtime_epoch: float | None,
        type_bits: ElementType,
        path: Iterable["SearchElement"] | None = None,
    ) -> "SearchElement":
        modified = datetime.fromtimestamp(mtime_epoch) if mtime_epoch else None
        return cls(
            name=entry_name,
            type=type_bits,
            path=tuple(path or ()),
            size=size,
            compressed_size=compressed_size,
            last_modified=modified,
            attributes="R...",
        )

    def is_file(self) -> bool:
        return bool(self.type & ElementType.FILE)

    def is_folder(self) -> bool:
        return bool(self.type & ElementType.FOLDER)

    def is_archive(self) -> bool:
        return bool(self.type & ElementType.ARCHIVE)

    def is_archive_entry(self) -> bool:
        return bool(self.type & ElementType.ENTRY)

    def __str__(self) -> str:
        if not self.path:
            return self.name
        prefix = os.sep.join(elt.name for elt in self.path)
        return f"{prefix}{os.sep}{self.name}"
