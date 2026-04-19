# pySearch

Python port of the Java Find4j project in ../JavaSearch.

## Migration Plan and Process Notes

This file tracks the conversion process from Java to Python.

### Scope Decisions

- Target runtime: Python 3.12+
- Interfaces: CLI first baseline implemented, GUI to follow
- Configuration format: YAML
- Archive support goal: full parity, including nested archives
- Testing approach: pytest with integration-oriented scenarios

### Java to Python Mapping

- SearchEngine -> pysearch.engine.SearchEngine
- SearchElement -> pysearch.models.SearchElement
- SearchEngineEvent / Listener -> pysearch.events.SearchEngineEvent and listener protocol
- Search (CLI) -> pysearch.cli.main()
- config.properties -> config/config.yaml

### Progress Log

- [x] Project scaffold (pyproject, package layout, config folder)
- [x] Core model and event primitives
- [x] Baseline recursive search engine with nested zip support
- [x] CLI entry point with usage-compatible arguments
- [x] Initial GUI launcher scaffold with background search and stop support
- [x] Baseline pytest tests for pattern conversion and archive search
- [ ] Result renderer parity (table/list)
- [ ] Preferences persistence and history
- [ ] Extended archive parity beyond zip family

## Current Usage

Install editable package:

```bash
pip install -e .[dev]
```

Run CLI:

```bash
python -m pysearch <rootPath> <filePattern> [searchString]
```

Example:

```bash
python -m pysearch . "*.py" "listener"
```

## Configuration

Default config is in config/config.yaml.
