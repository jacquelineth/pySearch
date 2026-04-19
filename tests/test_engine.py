from __future__ import annotations

from io import BytesIO
from pathlib import Path
import zipfile

from pysearch.engine import SearchEngine
from pysearch.events import EventType


def test_engine_finds_file_match(tmp_path: Path) -> None:
    file_path = tmp_path / "hello.txt"
    file_path.write_text("hello listener", encoding="utf-8")

    events: list[str] = []

    def listener(event) -> None:
        if event.type == EventType.MATCH:
            events.append(str(event.element))

    engine = SearchEngine(str(tmp_path), "*.txt", "listener")
    engine.add_search_engine_listener(listener)
    engine.search()

    assert len(events) == 1
    assert "hello.txt" in events[0]


def test_engine_finds_nested_zip_match(tmp_path: Path) -> None:
    nested_payload = BytesIO()
    with zipfile.ZipFile(nested_payload, "w", compression=zipfile.ZIP_DEFLATED) as nested:
        nested.writestr("inside.txt", "needle in nested archive")

    outer_zip_path = tmp_path / "outer.zip"
    with zipfile.ZipFile(outer_zip_path, "w", compression=zipfile.ZIP_DEFLATED) as outer:
        outer.writestr("nested.zip", nested_payload.getvalue())

    matches: list[str] = []

    def listener(event) -> None:
        if event.type == EventType.MATCH:
            matches.append(str(event.element))

    engine = SearchEngine(str(tmp_path), "*.txt", "needle")
    engine.add_search_engine_listener(listener)
    engine.search()

    assert any("inside.txt" in match for match in matches)
