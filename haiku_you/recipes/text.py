"""A small, dependency-free recipe for extracting material from text files."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from pathlib import Path

from haiku_you.pools import Pool, PoolEntry
from haiku_you.recipes.base import PoolRecipe

_WORD_RE = re.compile(r"[A-Za-z][A-Za-z'-]*")
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
_STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "for",
    "from", "had", "has", "have", "he", "her", "his", "i", "in", "is", "it",
    "its", "of", "on", "or", "our", "she", "that", "the", "their", "them",
    "there", "they", "this", "to", "was", "we", "were", "what", "when",
    "where", "which", "who", "will", "with", "you", "your",
}


def estimate_syllables(word: str) -> int:
    """Return a deliberately rough English syllable estimate."""
    cleaned = re.sub(r"[^a-z]", "", word.lower())
    if not cleaned:
        return 0
    groups = re.findall(r"[aeiouy]+", cleaned)
    count = len(groups)
    if cleaned.endswith("e") and count > 1 and not cleaned.endswith(("le", "ye")):
        count -= 1
    return max(1, count)


class TextFileRecipe(PoolRecipe):
    """Extract distinct terms and same-sentence associations from a text file."""

    name = "text_file"

    def build(self, source: str | Path, **options: object) -> Pool:
        path = Path(source)
        text = path.read_text(encoding="utf-8")
        max_entries = int(options.get("max_entries", 100))
        min_length = int(options.get("min_length", 3))

        frequencies: Counter[str] = Counter()
        associations: dict[str, Counter[str]] = defaultdict(Counter)
        contexts: dict[str, list[str]] = defaultdict(list)

        for sentence in _SENTENCE_RE.split(text):
            words = [
                match.group(0).lower()
                for match in _WORD_RE.finditer(sentence)
                if len(match.group(0)) >= min_length
                and match.group(0).lower() not in _STOP_WORDS
            ]
            frequencies.update(words)
            unique_words = list(dict.fromkeys(words))
            for word in unique_words:
                for related in unique_words:
                    if related != word:
                        associations[word][related] += 1
                if sentence.strip() and sentence.strip() not in contexts[word]:
                    contexts[word].append(sentence.strip())

        entries = []
        for term, frequency in frequencies.most_common(max_entries):
            entries.append(
                PoolEntry(
                    id=f"text:{term}",
                    term=term,
                    kind="word",
                    source={"recipe": self.name, "path": str(path)},
                    associations=[
                        word for word, _ in associations[term].most_common(8)
                    ],
                    linguistic={
                        "syllables_estimate": estimate_syllables(term),
                        "frequency": frequency,
                    },
                    context=contexts[term][:3],
                )
            )

        return Pool(
            pool_id=options.get("pool_id", path.stem).__str__(),
            description=f"Terms and sentence-level associations extracted from {path.name}.",
            entries=entries,
            metadata={
                "recipe": self.name,
                "source": str(path),
                "entry_count": len(entries),
            },
        )
