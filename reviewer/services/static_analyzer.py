"""
static_analyzer.py

Lightweight, dependency-free static analysis that runs locally (no API
call) to provide fast, deterministic metadata about the submitted code,
complementing the AI-generated review.
"""

import re
from dataclasses import dataclass, field
from typing import List


@dataclass
class StaticReport:
    line_count: int = 0
    blank_line_count: int = 0
    comment_line_count: int = 0
    longest_line_length: int = 0
    long_lines: List[int] = field(default_factory=list)
    function_count: int = 0
    class_count: int = 0
    todo_count: int = 0
    trailing_whitespace_lines: List[int] = field(default_factory=list)
    tab_usage_detected: bool = False

    def to_dict(self) -> dict:
        return {
            "line_count": self.line_count,
            "blank_line_count": self.blank_line_count,
            "comment_line_count": self.comment_line_count,
            "longest_line_length": self.longest_line_length,
            "long_lines": self.long_lines,
            "function_count": self.function_count,
            "class_count": self.class_count,
            "todo_count": self.todo_count,
            "trailing_whitespace_lines": self.trailing_whitespace_lines,
            "tab_usage_detected": self.tab_usage_detected,
        }


PY_FUNC_RE = re.compile(r"^\s*def\s+\w+\s*\(")
PY_CLASS_RE = re.compile(r"^\s*class\s+\w+")
JS_FUNC_RE = re.compile(r"\bfunction\s+\w+\s*\(|=>\s*{|\w+\s*\([^)]*\)\s*{")
GENERIC_COMMENT_RE = re.compile(r"^\s*(#|//|/\*|\*)")
TODO_RE = re.compile(r"TODO|FIXME|XXX", re.IGNORECASE)

MAX_LINE_LENGTH = 79


def analyze_source(code: str, language: str = "Python") -> dict:
    """
    Run fast local static analysis on the given source code.
    """
    report = StaticReport()
    if not code:
        return report.to_dict()

    lines = code.splitlines()
    report.line_count = len(lines)

    lang = (language or "").lower()

    for idx, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()

        if stripped == "":
            report.blank_line_count += 1

        if GENERIC_COMMENT_RE.match(raw_line):
            report.comment_line_count += 1

        line_len = len(raw_line)
        if line_len > report.longest_line_length:
            report.longest_line_length = line_len
        if line_len > MAX_LINE_LENGTH:
            report.long_lines.append(idx)

        if raw_line != raw_line.rstrip():
            report.trailing_whitespace_lines.append(idx)

        if "\t" in raw_line:
            report.tab_usage_detected = True

        if TODO_RE.search(raw_line):
            report.todo_count += 1

        if lang in ("python", ""):
            if PY_FUNC_RE.match(raw_line):
                report.function_count += 1
            if PY_CLASS_RE.match(raw_line):
                report.class_count += 1
        elif lang in ("javascript", "typescript", "js", "ts"):
            if JS_FUNC_RE.search(raw_line):
                report.function_count += 1
            if re.match(r"^\s*class\s+\w+", raw_line):
                report.class_count += 1

    return report.to_dict()
