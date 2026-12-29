"""Pronunciation and sound scoring for source-word composition."""

from __future__ import annotations

import re
from dataclasses import dataclass

import pronouncing


_VOWEL_PHONE = re.compile(r"^[A-Z]+[0-2]$")
_WORD_CLEAN = re.compile(r"[^a-z']+")


@dataclass(frozen=True, slots=True)
class SoundProfile:
    word: str
    syllables: int
    stress: tuple[int, ...]
    vowels: tuple[str, ...]
    consonants: tuple[str, ...]
    rhyme: str


def profile_word(word: str, syllable_fallback: int = 0) -> SoundProfile:
    """Return a CMU pronunciation profile, with a spelling-based fallback."""
    cleaned = _WORD_CLEAN.sub("", word.lower()).strip("'")
    pronunciations = pronouncing.phones_for_word(cleaned) if cleaned else []
    if pronunciations:
        phones = pronunciations[0].split()
        vowel_phones = [phone for phone in phones if _VOWEL_PHONE.match(phone)]
        stresses = tuple(int(phone[-1]) for phone in vowel_phones)
        vowels = tuple(phone[:-1] for phone in vowel_phones)
        consonants = tuple(phone for phone in phones if phone not in vowel_phones)
        return SoundProfile(
            word=word,
            syllables=max(1, len(vowel_phones)),
            stress=stresses or (1,),
            vowels=vowels,
            consonants=consonants,
            rhyme=pronouncing.rhyming_part(pronunciations[0]) or "",
        )

    groups = re.findall(r"[aeiouy]+", cleaned)
    estimated = syllable_fallback or max(1, len(groups))
    letters = [char for char in cleaned if char.isalpha()]
    vowels = tuple(groups[:estimated]) or (cleaned[-1:] or "a",)
    consonants = tuple(char for char in letters if char not in "aeiouy")
    stress = tuple(1 if index == 0 else 0 for index in range(estimated))
    return SoundProfile(
        word=word,
        syllables=max(1, estimated),
        stress=stress,
        vowels=vowels,
        consonants=consonants,
        rhyme=(cleaned[-3:] if len(cleaned) >= 3 else cleaned),
    )


def word_resonance(profile: SoundProfile) -> float:
    """A small intrinsic score for stress shape and phonetic texture."""
    stress = profile.stress
    stress_balance = 1.0 - abs(sum(value > 0 for value in stress) / len(stress) - 0.5)
    vowel_variety = len(set(profile.vowels)) / max(1, len(profile.vowels))
    consonant_variety = len(set(profile.consonants)) / max(1, len(profile.consonants))
    return 1.2 * stress_balance + 0.8 * vowel_variety + 0.5 * consonant_variety

    def _line_candidates(
        self,
        candidates: list[tuple[PoolEntry, SoundProfile]],
        target: int,
        used: set[str],
        limit: int,
    ) -> list[list[tuple[PoolEntry, SoundProfile]]]:
        """Find valid lines, exploring candidates in weighted random order."""
        found: dict[
            tuple[str, ...],
            tuple[float, list[tuple[PoolEntry, SoundProfile]]],
        ] = {}

        # Gather more candidates than the final limit so resonance
        # scoring has a meaningful selection to rank.
        candidate_cap = max(limit * 20, 360)

        def search(
            chosen: list[tuple[PoolEntry, SoundProfile]],
            remaining: int,
            unavailable: set[str],
        ) -> None:
            if len(found) >= candidate_cap:
                return

            if remaining == 0:
                key = tuple(entry.term.lower() for entry, _ in chosen)
                found[key] = (
                    line_resonance([profile for _, profile in chosen]),
                    list(chosen),
                )
                return

            options = [
                pair
                for pair in candidates
                if pair[0].term.lower() not in unavailable
                and pair[1].syllables <= remaining
            ]

            if not options:
                return

            # Weighted random ordering without replacement.
            # Higher-weight words are more likely to be explored first.
            weighted_options = []
            for pair in options:
                weight = 1.0 + self._word_weight(*pair)
                key = self._random.random() ** (1.0 / weight)
                weighted_options.append((key, pair))

            weighted_options.sort(key=lambda item: item[0], reverse=True)

            for _, pair in weighted_options:
                search(
                    chosen + [pair],
                    remaining - pair[1].syllables,
                    unavailable | {pair[0].term.lower()},
                )

                if len(found) >= candidate_cap:
                    return

        search([], target, set(used))

        ranked = sorted(
            found.values(),
            key=lambda item: item[0],
            reverse=True,
        )
        return [line for _, line in ranked[:limit]]

