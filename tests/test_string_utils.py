from pysearch.string_utils import compile_file_pattern, wildcard_to_regex


def test_wildcard_to_regex_matches_java_style() -> None:
    assert wildcard_to_regex("*.class") == ".*\\.class"
    assert wildcard_to_regex("a?c") == "a.?c"


def test_compile_file_pattern() -> None:
    pattern = compile_file_pattern("*.py")
    assert pattern.match("main.py")
    assert not pattern.match("main.java")
