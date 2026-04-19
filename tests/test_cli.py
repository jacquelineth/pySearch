from __future__ import annotations

from pathlib import Path

from pysearch.cli import main


def test_cli_runs_and_finds_match(tmp_path: Path, capsys) -> None:
    test_file = tmp_path / "demo.txt"
    test_file.write_text("hello world", encoding="utf-8")

    code = main([str(tmp_path), "*.txt", "world"])
    captured = capsys.readouterr()

    assert code == 0
    assert "demo.txt" in captured.out
    assert "Found 1 match" in captured.out
