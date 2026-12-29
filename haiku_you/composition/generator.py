"""Source-aware, varied generator that combines a Pool and composition recipe."""

from __future__ import annotations

import math
import random
from dataclasses import asdict, dataclass
from typing import Any

from haiku_you.composition.recipes import CompositionRecipe
from haiku_you.pools import Pool, PoolEntry


# Function words carry grammatical value but usually make weak image-bearing
# selections when a source provides enough substantive vocabulary.
_FUNCTION_WORDS = frozenset(
    """
    a about above after again against all am an and any are as at be because
    been before being below between both but by can could did do does doing
    down during each few for from further had has have having he her here
    hers herself him himself his how i if in into is it its itself just me
    more most my myself no nor not of off on once only or other our ours
    ourselves out over own same she should so some such than that the their
    theirs them themselves then there these they this those through to too
    under until up very was we were what when where which while who whom why
    will with would you your yours yourself yourselves
    """.split()
)


@dataclass(slots=True)
class Haiku:
    lines: list[str]
    pool_id: str
    composition_recipe: str
    source_entries: list[dict[str, Any]]
    instructions: dict[str, Any]

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class HaikuGenerator:
    """Select source-relevant entries and realize them with transparent templates.

    Selection is weighted rather than fixed: source frequency, idea
    relationships, recipe qualities, and lexical usefulness influence the
    odds, while a random generator supplies controlled variation. Pass a seed
    to reproduce a sequence exactly.
    """

    def __init__(self, seed: int | None = None) -> None:
        self._random = random.Random(seed)

    def generate(self, pool: Pool, recipe: CompositionRecipe) -> Haiku:
        if len(pool.entries) < 3:
            raise ValueError("A pool needs at least three entries to generate a haiku.")

        selected = self._select_entries(pool.entries, recipe)
        first, second, third = selected
        first_association = self._association(first, second.term)
        second_association = self._association(second, third.term)

        if recipe.clarity in {"ambiguous", "oblique"}:
            lines = [
                f"{first.term} keeps another name",
                f"{second.term} falls through {second_association}",
                f"{third.term} remembers the {first.term}",
            ]
        elif recipe.direction == "narrative":
            lines = [
                f"{first.term} follows {first_association}",
                f"{second.term} carries the {third.term}",
                f"then {first.term} is gone",
            ]
        else:
            lines = [
                f"{first.term} beside {first_association}",
                f"{second.term} among {second_association}",
                f"{third.term} in the still air",
            ]

        return Haiku(
            lines=lines,
            pool_id=pool.pool_id,
            composition_recipe=recipe.name,
            source_entries=[entry.to_dict() for entry in selected],
            instructions={
                "direction": recipe.direction,
                "sentiment": recipe.sentiment,
                "clarity": recipe.clarity,
                "imagery": recipe.imagery,
                "semantic_treatment": recipe.semantic_treatment,
                "structure": recipe.structure,
                "strength": recipe.strength,
                "selection": "weighted_random_without_replacement",
            },
        )

    def _association(self, entry: PoolEntry, fallback: str) -> str:
        if not entry.associations:
            return fallback
        useful = [
            term for term in entry.associations
            if term.lower() not in _FUNCTION_WORDS and len(term) > 2
        ]
        choices = useful or entry.associations
        return self._random.choice(choices)

    def _select_entries(
        self, entries: list[PoolEntry], recipe: CompositionRecipe
    ) -> list[PoolEntry]:
        preferred = {quality.lower() for quality in recipe.preferred_qualities}

        # Exclude grammatical function words when there are enough substantive
        # candidates. Small or unusual pools still retain a graceful fallback.
        substantive = [
            entry for entry in entries
            if entry.term.lower() not in _FUNCTION_WORDS and len(entry.term) > 2
        ]
        candidates = substantive if len(substantive) >= 3 else list(entries)

        selected: list[PoolEntry] = []
        remaining = list(candidates)
        while len(selected) < 3:
            weights = [self._weight(entry, preferred) for entry in remaining]
            chosen = self._random.choices(remaining, weights=weights, k=1)[0]
            selected.append(chosen)
            remaining.remove(chosen)
        return selected

    @staticmethod
    def _weight(entry: PoolEntry, preferred: set[str]) -> float:
        quality_matches = sum(
            1 for quality in entry.qualities if quality.lower() in preferred
        )
        frequency = max(0, int(entry.linguistic.get("frequency", 0) or 0))
        association_count = len(entry.associations)
        context_count = len(entry.context)

        # Log frequency keeps very common words from overwhelming the pool;
        # idea relationships and recipe qualities contribute independently.
        weight = (
            1.0
            + quality_matches * 3.0
            + min(association_count, 12) * 0.65
            + min(context_count, 4) * 0.5
            + min(math.log1p(frequency), 3.0) * 0.8
        )
        if entry.term.lower() in _FUNCTION_WORDS or len(entry.term) <= 2:
            weight *= 0.05
        return max(weight, 0.01)
