#!/usr/bin/env python3
"""Flag a file the model just wrote that will break a tool downstream.

Two things bite immediately and are invisible in an editor: a UTF-8 byte order mark in a file
that a parser reads (it turns up inside the first token), and an indentation line that mixes tabs
and spaces. The hook reads the path from the event, checks those two, and exits 2 with the line
numbers so the model can fix it in the same turn.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hook_io import block, file_path, read_event  # noqa: E402

#: Extensions where a leading byte order mark breaks a parser or a test comparison.
BOM_SENSITIVE = (".py", ".json", ".toml", ".yml", ".yaml", ".sh", ".js", ".ts", ".cfg", ".ini")

#: Extensions where indentation is syntax.
INDENTED = (".py", ".yml", ".yaml", ".sh")

MAX_BYTES = 1024 * 1024


def problems(path: str) -> list:
    """What is wrong with the file at ``path``, as short messages."""
    found = []
    if not os.path.isfile(path) or os.path.getsize(path) > MAX_BYTES:
        return found
    with open(path, "rb") as handle:
        raw = handle.read()
    if raw.startswith(b"\xef\xbb\xbf") and path.endswith(BOM_SENSITIVE):
        found.append("it starts with a UTF-8 byte order mark, which breaks parsers that read it")
    if path.endswith(INDENTED):
        mixed = []
        for number, line in enumerate(raw.decode("utf-8", "replace").splitlines(), 1):
            leading = line[: len(line) - len(line.lstrip(" \t"))]
            if " " in leading and "\t" in leading:
                mixed.append(number)
        if mixed:
            found.append("it mixes tabs and spaces for indentation on line(s) %s" % _ranges(mixed))
    return found


def _ranges(numbers: list) -> str:
    """Compress line numbers into ``3, 7-9`` for a message a person reads."""
    parts = []
    start = previous = numbers[0]
    for number in numbers[1:]:
        if number == previous + 1:
            previous = number
            continue
        parts.append(str(start) if start == previous else "%d-%d" % (start, previous))
        start = previous = number
    parts.append(str(start) if start == previous else "%d-%d" % (start, previous))
    return ", ".join(parts)


def main() -> int:
    path = file_path(read_event())
    if not path:
        return 0
    found = problems(path)
    if not found:
        return 0
    lines = ["Fix %s before moving on:" % path] + ["  - " + item for item in found]
    return block("\n".join(lines))


if __name__ == "__main__":
    raise SystemExit(main())
