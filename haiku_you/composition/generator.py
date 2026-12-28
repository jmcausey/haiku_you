"""Initial deterministic generator that combines a Pool and composition recipe."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from haiku_you.composition.recipes import CompositionRecipe
from haiku_you.pools import Pool, PoolEntry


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
    """Select pool entries and realize them under compositional instructions.

    This first implementation uses transparent templates. It is a testable
    baseline for the architecture, not a full natural-language model.
    """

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
            },
        )

    @staticmethod
    def _association(entry: PoolEntry, fallback: str) -> str:
        return entry.associations[0] if entry.associations else fallback

    @staticmethod
    def _select_entries(entries: list[PoolEntry], recipe: CompositionRecipe) -> list[PoolEntry]:
        preferred = {quality.lower() for quality in recipe.preferred_qualities}

        def score(entry: PoolEntry) -> tuple[int, int, str]:
            quality_matches = sum(
                1 for quality in entry.qualities if quality.lower() in preferred
            )
            association_count = len(entry.associations)
            return (-quality_matches, -association_count, entry.term.lower())

        return sorted(entries, key=score)[:3]
