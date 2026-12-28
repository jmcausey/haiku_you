"""Compatibility adapter for local text files, processed by TokenRoll."""

from __future__ import annotations

from pathlib import Path

from tokenroll import TokenRoller
from tokenroll.linguistics import estimate_syllables

from haiku_you.pools import Pool
from haiku_you.recipes.tokenroll import TokenRollPoolRecipe


class TextFileRecipe:
    """Read a local text file with TokenRoll and adapt its result into a Pool."""

    name = "text_file"

    def build(self, source: str | Path, **options: object) -> Pool:
        path = Path(source)
        text = path.read_text(encoding="utf-8")
        roll = TokenRoller().roll_text(
            text,
            name=str(options.get("pool_id") or path.stem),
            source=str(path),
            token_scope=options.get("token_scope"),
            syllable_scope=options.get("syllable_scope"),
            min_token_length=int(options.get("min_length", 3)),
            stop_words=options.get("stop_words", ()),
        )
        pool_options = {"pool_id": options["pool_id"]} if options.get("pool_id") else {}
        return TokenRollPoolRecipe().build(roll, **pool_options)


__all__ = ["TextFileRecipe", "estimate_syllables"]
