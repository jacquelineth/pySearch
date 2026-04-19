from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


DEFAULT_CONFIG: dict[str, Any] = {
    "archives": {
        "extensions": ["zip", "jar", "war", "ear", "rar", "pak", "ods", "odp", "odg", "odt"],
    },
    "ui": {
        "history_size": 10,
        "result_renderer": "table",
    },
    "logging": {
        "level": "INFO",
        "file": "pysearch.log",
    },
}


def load_config(config_path: Path) -> dict[str, Any]:
    if not config_path.exists():
        return DEFAULT_CONFIG.copy()

    with config_path.open("r", encoding="utf-8") as handle:
        loaded = yaml.safe_load(handle) or {}

    merged = DEFAULT_CONFIG.copy()
    for key, value in loaded.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = {**merged[key], **value}
        else:
            merged[key] = value
    return merged
