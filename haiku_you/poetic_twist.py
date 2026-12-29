"""Small, conservative poetic transformations for generated haiku."""

from __future__ import annotations

import re
from dataclasses import replace

from haiku_you.composition.generator import Haiku


def _match_case(source: str, replacement: str) -> str:
    if source.isupper():
        return replacement.upper()
    if source[:1].isupper():
        return replacement.capitalize()
    return replacement


def twist_haiku(haiku: Haiku) -> Haiku:
    """Return a copy with a recognized poetic turn applied to its final line.

    The initial rule turns the accidental phrase "the and" into "the end"
    when it occurs at the end of the final line. This is intentionally
    conservative: it does not rewrite other words or alter the line structure.
    """
    lines = list(haiku.lines)
    changes: list[dict[str, str]] = []

    if lines:
        pattern = re.compile(r"(\bthe\s+)(and)(?=[.!?,;:]?$)", re.IGNORECASE)
        line = lines[-1]

        def replace_ending(match: re.Match[str]) -> str:
            original = match.group(2)
            replacement = _match_case(original, "end")
            changes.append({"from": original, "to": replacement, "line": str(len(lines))})
            return match.group(1) + replacement

        lines[-1] = pattern.sub(replace_ending, line, count=1)

    instructions = dict(haiku.instructions)
    instructions["poetic_twist"] = {
        "applied": bool(changes),
        "changes": changes,
    }
    return replace(haiku, lines=lines, instructions=instructions)
