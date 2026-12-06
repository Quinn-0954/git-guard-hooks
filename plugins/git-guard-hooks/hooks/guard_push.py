#!/usr/bin/env python3
"""Block the two git habits that lose other people's work.

``git push --force`` overwrites the remote branch with no check, and ``--no-verify`` skips the
hooks that were put there on purpose. Both are sometimes right; neither should happen because a
command was typed from memory. The hook exits 2 and says what to run instead.

``--force-with-lease`` is allowed: it refuses to overwrite a branch that moved since the last
fetch, which is the property a force-push needs.
"""

from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hook_io import block, command, read_event  # noqa: E402

#: ``--force`` and ``-f``, but not ``--force-with-lease`` and not a ``-f`` that belongs to a
#: longer flag such as ``--follow-tags``.
BARE_FORCE = re.compile(r"(?:^|\s)(?:--force|-f)(?:\s|$)")

#: The flag that skips the hooks someone configured on purpose.
NO_VERIFY = re.compile(r"(?:^|\s)--no-verify(?:\s|$)")


def check(cmd: str) -> str:
    """The reason to block ``cmd``, or an empty string when it is allowed."""
    if not re.search(r"(?:^|[;&|\s])git\s+(?:push|commit|merge|rebase)\b", cmd):
        return ""
    if NO_VERIFY.search(cmd):
        return (
            "Blocked: --no-verify skips the hooks this repository runs on purpose.\n"
            "Run the command without it, or fix the hook that is failing."
        )
    if re.search(r"(?:^|[;&|\s])git\s+push\b", cmd) and BARE_FORCE.search(cmd):
        return (
            "Blocked: a bare --force overwrites the remote branch with no check.\n"
            "Use --force-with-lease, which refuses if the branch moved since your last fetch."
        )
    return ""


def main() -> int:
    reason = check(command(read_event()))
    if not reason:
        return 0
    return block(reason)


if __name__ == "__main__":
    raise SystemExit(main())
