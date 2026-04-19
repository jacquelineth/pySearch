from __future__ import annotations

from collections.abc import Callable
from io import BytesIO
from pathlib import Path
import os
import re
import zipfile

from .archive import is_archive_name, short_name
from .events import EventType, SearchEngineEvent, SearchEngineListener
from .models import ElementType, SearchElement
from .string_utils import compile_file_pattern


class SearchEngine:
    def __init__(
        self,
        root_path: str,
        file_pattern: str,
        search_string: str = "",
        archive_extensions: set[str] | None = None,
    ) -> None:
        self.root_path = root_path
        self.file_pattern = compile_file_pattern(file_pattern)
        self.content_pattern = (
            re.compile(re.escape(search_string), re.IGNORECASE)
            if search_string and search_string.strip()
            else None
        )
        self.archive_extensions = {
            ext.lower().lstrip(".") for ext in (archive_extensions or {"zip", "jar", "war", "ear", "rar", "pak", "ods", "odp", "odg", "odt"})
        }
        self.current_path: list[SearchElement] = []
        self.listeners: list[SearchEngineListener | Callable[[SearchEngineEvent], None]] = []
        self.stopped = False

    def add_search_engine_listener(
        self, listener: SearchEngineListener | Callable[[SearchEngineEvent], None]
    ) -> None:
        self.listeners.append(listener)

    def remove_search_engine_listener(
        self, listener: SearchEngineListener | Callable[[SearchEngineEvent], None]
    ) -> None:
        self.listeners = [item for item in self.listeners if item != listener]

    def fire_event(self, event_type: EventType, element: SearchElement) -> None:
        event = SearchEngineEvent(event_type, element)
        for listener in self.listeners:
            if hasattr(listener, "new_message"):
                listener.new_message(event)
            else:
                listener(event)

    def set_stopped(self, stopped: bool) -> None:
        self.stopped = stopped

    def is_stopped(self) -> bool:
        return self.stopped

    def add_element_to_path(self, elt: SearchElement) -> None:
        self.current_path.append(elt)

    def remove_last_path_element(self) -> None:
        if self.current_path:
            self.current_path.pop()

    def get_current_path(self) -> list[SearchElement]:
        return list(self.current_path)

    def search(self) -> None:
        start = SearchElement(self.root_path, ElementType(0))
        self.fire_event(EventType.START, start)
        try:
            for path_str in self.root_path.split(os.pathsep):
                path_str = path_str.strip()
                if not path_str:
                    continue
                self.search_path(Path(path_str))
        finally:
            self.fire_event(EventType.END, start)

    def search_path(self, path: Path) -> None:
        if self.is_stopped() or not path.exists():
            return

        if path.is_dir():
            elt = SearchElement(str(path), ElementType.FOLDER)
            self.fire_event(EventType.EXPLORING, elt)
            for child in path.iterdir():
                if self.is_stopped():
                    return
                self.search_path(child)
            return

        match = bool(self.file_pattern.match(path.name.lower()))
        ext_is_archive = is_archive_name(path.name, self.archive_extensions)

        if ext_is_archive:
            elt = SearchElement.from_fs_path(path, ElementType.ARCHIVE | ElementType.FILE)
            self.fire_event(EventType.EXPLORING, elt)
            if self.content_pattern is not None:
                match = False
            self.add_element_to_path(elt)
            try:
                self.search_archive_bytes(path.read_bytes())
            finally:
                self.remove_last_path_element()
        else:
            elt = SearchElement.from_fs_path(path, ElementType.FILE)
            if match and self.content_pattern is not None and self.check_enough_memory(path.stat().st_size):
                try:
                    content = path.read_text(encoding="utf-8", errors="ignore")
                    match = bool(self.content_pattern.search(content))
                except OSError:
                    match = False

        if match:
            self.fire_event(EventType.MATCH, elt)

    def search_archive_bytes(self, content: bytes) -> None:
        if self.is_stopped():
            return

        try:
            with zipfile.ZipFile(BytesIO(content)) as archive:
                for entry in archive.infolist():
                    if self.is_stopped():
                        return

                    cpath = self.get_current_path()
                    entry_basename = short_name(entry.filename)
                    match = bool(self.file_pattern.match(entry_basename.lower()))

                    if entry.is_dir():
                        elt = SearchElement.from_archive_entry(
                            entry_name=entry.filename,
                            size=entry.file_size,
                            compressed_size=entry.compress_size,
                            mtime_epoch=None,
                            type_bits=ElementType.ENTRY | ElementType.FOLDER,
                            path=cpath,
                        )
                        if self.content_pattern is not None:
                            match = False
                    else:
                        entry_bytes = archive.read(entry)
                        if is_archive_name(entry.filename, self.archive_extensions):
                            elt = SearchElement.from_archive_entry(
                                entry_name=entry.filename,
                                size=entry.file_size,
                                compressed_size=entry.compress_size,
                                mtime_epoch=None,
                                type_bits=ElementType.ARCHIVE | ElementType.ENTRY,
                                path=cpath,
                            )
                            if self.content_pattern is not None:
                                match = False
                            self.add_element_to_path(elt)
                            try:
                                self.fire_event(EventType.EXPLORING, elt)
                                self.search_archive_bytes(entry_bytes)
                            finally:
                                self.remove_last_path_element()
                        else:
                            elt = SearchElement.from_archive_entry(
                                entry_name=entry.filename,
                                size=entry.file_size,
                                compressed_size=entry.compress_size,
                                mtime_epoch=None,
                                type_bits=ElementType.ENTRY,
                                path=cpath,
                            )
                            if (
                                match
                                and self.content_pattern is not None
                                and self.check_enough_memory(len(entry_bytes))
                            ):
                                try:
                                    text = entry_bytes.decode("utf-8", errors="ignore")
                                    match = bool(self.content_pattern.search(text))
                                except UnicodeDecodeError:
                                    match = False

                    if match:
                        self.fire_event(EventType.MATCH, elt)
        except (zipfile.BadZipFile, OSError):
            return

    def check_enough_memory(self, size: int) -> bool:
        if size <= 0:
            return True
        # Conservative fallback when platform memory inspection is unavailable.
        return size <= 128 * 1024 * 1024
