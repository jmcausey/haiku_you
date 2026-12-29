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


def line_resonance(profiles: list[SoundProfile]) -> float:
    """Score cadence, alliteration, assonance, and consonant transitions."""
    if not profiles:
        return 0.0
    stresses = [value for profile in profiles for value in profile.stress]
    transitions = sum(a != b for a, b in zip(stresses, stresses[1:]))
    cadence = transitions / max(1, len(stresses) - 1)
    score = 2.0 * (1.0 - abs(cadence - 0.48))
    for left, right in zip(profiles, profiles[1:]):
        if left.consonants and right.consonants:
            if left.consonants[0] == right.consonants[0]:
                score += 1.15
        if left.vowels and right.vowels and left.vowels[-1] == right.vowels[0]:
            score += 0.8
        if left.rhyme and left.rhyme == right.rhyme:
            score -= 0.65
    if len({profile.stress for profile in profiles}) > 1:
        score += 0.35
    return score + sum(word_resonance(profile) for profile in profiles) * 0.2
