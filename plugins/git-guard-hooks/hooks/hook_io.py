"""Read the hook input the way Claude Code sends it, and answer the way it reads.

A hook is a command. Claude Code writes a JSON object to its standard input describing the
event, and reads the exit code: 0 lets the action go ahead, 2 blocks it and shows the hook's
standard error to the model. Anything else is an error the user sees. Every script here follows
that contract, and this module is the one place that knows it.
"""

from __future__ import annotations

import json
import sys


def read_event():
    """The event object from standard input, or an empty dict when there is nothing to read.

    A hook is run by another program, so a malformed payload must not crash it with a traceback:
    a hook that crashes is a hook that blocks the user's work for no reason.
    """
    try:
        raw = sys.stdin.read()
    except OSError:
        return {}
    if not raw.strip():
        return {}
    try:
        event = json.loads(raw)
    except ValueError:
        return {}
    return event if isinstance(event, dict) else {}


def tool_input(event):
    """The ``tool_input`` object of an event, or an empty dict."""
    value = event.get("tool_input")
    return value if isinstance(value, dict) else {}


def command(event) -> str:
    """The shell command of a Bash event, or an empty string."""
    value = tool_input(event).get("command")
    return value if isinstance(value, str) else ""


def file_path(event) -> str:
    """The path a Write or Edit event touches, or an empty string."""
    for key in ("file_path", "path", "notebook_path"):
        value = tool_input(event).get(key)
        if isinstance(value, str) and value:
            return value
    return ""


def allow() -> int:
    """Let the action go ahead."""
    return 0


def block(message: str) -> int:
    """Stop the action and tell the model why, on standard error.

    Exit code 2 is the documented way to block: the message reaches the model so it can change
    course instead of retrying the same command.
    """
    sys.stderr.write(message.rstrip("\n") + "\n")
    return 2


def note(message: str) -> int:
    """Say something without stopping anything."""
    sys.stdout.write(message.rstrip("\n") + "\n")
    return 0
