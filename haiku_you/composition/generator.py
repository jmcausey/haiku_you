"""Source-aware haiku generation with an optional sound-first search strategy."""

from __future__ import annotations

import math
import random
from dataclasses import asdict, dataclass
from typing import Any

from haiku_you.composition.phonetics import SoundProfile, line_resonance, profile_word
from haiku_you.composition.recipes import CompositionRecipe
from haiku_you.pools import Pool, PoolEntry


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
    """Generate haiku from a Pool; seeds make randomized searches reproducible."""

    def __init__(self, seed: int | None = None) -> None:
        self._random = random.Random(seed)

    def generate(self, pool: Pool, recipe: CompositionRecipe) -> Haiku:
        if len(pool.entries) < 3:
            raise ValueError("A pool needs at least three entries to generate a haiku.")
        if recipe.name == "phonetic":
            return self._generate_phonetic(pool, recipe)
        return self._generate_template(pool, recipe)

    def _generate_template(self, pool: Pool, recipe: CompositionRecipe) -> Haiku:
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
            instructions=self._recipe_instructions(recipe) | {
                "selection": "weighted_random_without_replacement",
            },
        )

    def _generate_phonetic(self, pool: Pool, recipe: CompositionRecipe) -> Haiku:
        """Search source vocabulary for resonant, non-repeating 5-7-5 lines."""
        candidates: list[tuple[PoolEntry, SoundProfile]] = []
        for entry in pool.entries:
            term = entry.term.strip()
            if not term or any(char.isspace() for char in term):
                continue
            if term.lower() in _FUNCTION_WORDS or len(term) < 3:
                continue
            fallback = int(entry.linguistic.get("syllables_estimate", 0) or 0)
            profile = profile_word(term, fallback)
            if profile.syllables <= 7:
                candidates.append((entry, profile))
        if len(candidates) < 3:
            raise ValueError("Phonetic composition needs at least three usable source words.")

        best: tuple[float, list[list[tuple[PoolEntry, SoundProfile]]]] | None = None
        first_options = self._line_candidates(candidates, 5, set(), limit=18)
        for first in first_options:
            first_used = {entry.term.lower() for entry, _ in first}
            second_options = self._line_candidates(
                candidates, 7, first_used, limit=18
            )
            for second in second_options:
                used = first_used | {
                    entry.term.lower() for entry, _ in second
                }
                third_options = self._line_candidates(
                    candidates, 5, used, limit=18
                )
                for third in third_options:
                    poem = [first, second, third]
                    score = sum(
                        line_resonance([p for _, p in line])
                        for line in poem
                    )
                    patterns = [
                        tuple(
                            value
                            for _, profile in line
                            for value in profile.stress
                        )
                        for line in poem
                    ]
                    if len(set(patterns)) > 1:
                        score += 0.75
                    endings = [line[-1][1].rhyme for line in poem]
                    if endings[0] and endings[2] and endings[0] == endings[2]:
                        score += 0.35
                    if best is None or score > best[0]:
                        best = (score, poem)

        if best is None:
            available = sum(profile.syllables for _, profile in candidates)
            raise ValueError(
                "Could not form source-only 5-7-5 lines without reusing words. "
                f"The usable source vocabulary contains {available} estimated syllables; "
                "provide a larger or more varied source."
            )
        score, poem = best
        selected = [entry for line in poem for entry, _ in line]
        lines = [" ".join(entry.term for entry, _ in line) for line in poem]
        return Haiku(
            lines=lines,
            pool_id=pool.pool_id,
            composition_recipe=recipe.name,
            source_entries=[entry.to_dict() for entry in selected],
            instructions=self._recipe_instructions(recipe) | {
                "composition_strategy": "phonetic_candidate_search",
                "syllable_pattern": [5, 7, 5],
                "phonetic_score": round(score, 3),
                "sound_features": [
                    "lexical_stress", "assonance", "alliteration",
                    "consonant_texture", "cadence",
                ],
                "selection": "source_words_only_without_repetition",
            },
        )

    def _line_candidates(
        self,
        candidates: list[tuple[PoolEntry, SoundProfile]],
        target: int,
        used: set[str],
        limit: int,
    ) -> list[list[tuple[PoolEntry, SoundProfile]]]:
        found: dict[tuple[str, ...], tuple[float, list[tuple[PoolEntry, SoundProfile]]]] = {}
        failed_states: set[tuple[int, frozenset[str]]] = set()
        visits = 0

        def search(
            chosen: list[tuple[PoolEntry, SoundProfile]],
            remaining: int,
            unavailable: set[str],
        ) -> None:
            nonlocal visits
            visits += 1
            if visits > 6500 or len(found) >= limit * 8:
                return
            if remaining == 0:
                key = tuple(entry.term.lower() for entry, _ in chosen)
                found[key] = (
                    line_resonance([profile for _, profile in chosen]),
                    list(chosen),
                )
                return
            state = (remaining, frozenset(unavailable))
            if state in failed_states:
                return
            options = [
                pair for pair in candidates
                if pair[0].term.lower() not in unavailable
                and pair[1].syllables <= remaining
            ]
            if not options:
                failed_states.add(state)
                return

            weighted_options = [
                (
                    self._random.random() ** (1.0 / (1.0 + self._word_weight(*pair))),
                    pair,
                )
                for pair in options
            ]
            weighted_options.sort(key=lambda item: item[0], reverse=True)

            found_before = len(found)
            for _, pair in weighted_options:
                search(
                    chosen + [pair],
                    remaining - pair[1].syllables,
                    unavailable | {pair[0].term.lower()},
                )
                if visits > 6500 or len(found) >= limit * 8:
                    break
            if len(found) == found_before:
                failed_states.add(state)

        search([], target, set(used))
        ranked = sorted(found.values(), key=lambda item: item[0], reverse=True)
        return [line for _, line in ranked[:limit]]

    @staticmethod
    def _word_weight(entry: PoolEntry, profile: SoundProfile) -> float:
        frequency = max(0, int(entry.linguistic.get("frequency", 0) or 0))
        return (
            profile.syllables * 0.15
            + min(math.log1p(frequency), 3.0) * 0.12
            + len(set(profile.vowels)) * 0.2
            + len(set(profile.consonants)) * 0.12
        )

    def _association(self, entry: PoolEntry, fallback: str) -> str:
        if not entry.associations:
            return fallback
        useful = [
            term for term in entry.associations
            if term.lower() not in _FUNCTION_WORDS and len(term) > 2
        ]
        return self._random.choice(useful or entry.associations)

    def _select_entries(
        self, entries: list[PoolEntry], recipe: CompositionRecipe
    ) -> list[PoolEntry]:
        preferred = {quality.lower() for quality in recipe.preferred_qualities}
        substantive = [
            entry for entry in entries
            if entry.term.lower() not in _FUNCTION_WORDS and len(entry.term) > 2
        ]
        remaining = list(substantive if len(substantive) >= 3 else entries)
        selected = []
        while len(selected) < 3:
            weights = [self._weight(entry, preferred) for entry in remaining]
            chosen = self._random.choices(remaining, weights=weights, k=1)[0]
            selected.append(chosen)
            remaining.remove(chosen)
        return selected

    @staticmethod
    def _weight(entry: PoolEntry, preferred: set[str]) -> float:
        quality_matches = sum(1 for quality in entry.qualities if quality.lower() in preferred)
        frequency = max(0, int(entry.linguistic.get("frequency", 0) or 0))
        weight = (
            1.0 + quality_matches * 3.0
            + min(len(entry.associations), 12) * 0.65
            + min(len(entry.context), 4) * 0.5
            + min(math.log1p(frequency), 3.0) * 0.8
        )
        if entry.term.lower() in _FUNCTION_WORDS or len(entry.term) <= 2:
            weight *= 0.05
        return max(weight, 0.01)

    @staticmethod
    def _recipe_instructions(recipe: CompositionRecipe) -> dict[str, Any]:
        return {
            "direction": recipe.direction,
            "sentiment": recipe.sentiment,
            "clarity": recipe.clarity,
            "imagery": recipe.imagery,
            "semantic_treatment": recipe.semantic_treatment,
            "structure": recipe.structure,
            "strength": recipe.strength,
        }
