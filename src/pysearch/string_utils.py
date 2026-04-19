from __future__ import annotations

import re


def wildcard_to_regex(pattern_string: str) -> str:
    parts: list[str] = []
    for char in pattern_string:
        if char in ("*", "?"):
            parts.append(f".{char}")
        elif char == ".":
            parts.append(r"\.")
        else:
            parts.append(char.lower())
    return "".join(parts)


def compile_file_pattern(pattern_string: str) -> re.Pattern[str]:
    value = pattern_string.strip() or "*"
    return re.compile(wildcard_to_regex(value))
