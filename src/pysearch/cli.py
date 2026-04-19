from __future__ import annotations

import argparse
from pathlib import Path

from .config_loader import load_config
from .engine import SearchEngine
from .events import EventType, SearchEngineEvent


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pysearch",
        description="Usage: pysearch <rootPath> <filePattern> [<searchString>]",
    )
    parser.add_argument("rootPath", help="Path to a folder or archive")
    parser.add_argument("filePattern", help="Wildcard pattern, supports * and ?")
    parser.add_argument("searchString", nargs="?", default="", help="Optional literal content to search")
    parser.add_argument(
        "--config",
        default="config/config.yaml",
        help="Path to YAML config file",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    config = load_config(Path(args.config))
    extensions = set(config.get("archives", {}).get("extensions", []))

    matches: list[str] = []

    def listener(event: SearchEngineEvent) -> None:
        if event.type == EventType.MATCH:
            text = str(event.element)
            matches.append(text)
            print(text)

    engine = SearchEngine(
        root_path=args.rootPath,
        file_pattern=args.filePattern,
        search_string=args.searchString,
        archive_extensions=extensions,
    )
    engine.add_search_engine_listener(listener)
    engine.search()

    if not matches:
        print("No matches found")
    else:
        suffix = "es" if len(matches) != 1 else ""
        print(f"Found {len(matches)} match{suffix}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
