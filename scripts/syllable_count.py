import argparse
import re
import sys
from dataclasses import dataclass
from typing import Callable

WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
VOWEL_GROUP_RE = re.compile(r"[aeiouy]+", re.IGNORECASE)


@dataclass
class Backend:
    name: str
    count_variants: Callable[[str], tuple[int, ...] | None]
    estimate: Callable[[str], int]


def _cmu_variants_from_dict(word: str, cmu_dict: dict) -> tuple[int, ...] | None:
    pronunciations = cmu_dict.get(word.lower())
    if not pronunciations:
        return None
    counts = tuple(
        sum(1 for phoneme in phones if phoneme and phoneme[-1].isdigit())
        for phones in pronunciations
    )
    return counts or None


def _heuristic_estimate(word: str) -> int:
    cleaned = re.sub(r"[^a-z]", "", word.lower())
    if not cleaned:
        return 0
    groups = VOWEL_GROUP_RE.findall(cleaned)
    count = len(groups)
    if cleaned.endswith("e") and not cleaned.endswith(("le", "ye")) and count > 1:
        count -= 1
    return max(1, count)


def build_backend() -> Backend:
    # 1. Preferred: meooow25/syllable
    try:
        from syllable import (  # type: ignore[import-not-found]
            CmudictSyllableCounter,
            CompositeSyllableCounter,
            ModelSyllableCounter,
        )

        csc = CmudictSyllableCounter()
        msc = ModelSyllableCounter()
        composite = CompositeSyllableCounter([csc, msc])

        def count_variants(word: str) -> tuple[int, ...] | None:
            for counter in (csc, composite, msc):
                try:
                    result = counter.count_syllables(word)
                    if result:
                        return tuple(result)
                except Exception:
                    continue
            return None

        def estimate(word: str) -> int:
            variants = count_variants(word)
            return variants[0] if variants else _heuristic_estimate(word)

        return Backend(
            name="syllable (meooow25)",
            count_variants=count_variants,
            estimate=estimate,
        )
    except ImportError:
        pass

    # 2. Fallback: cmudict + optional syllables estimator
    cmu_dict: dict | None = None
    try:
        import cmudict  # type: ignore[import-not-found]

        cmu_dict = cmudict.dict()
    except Exception:
        cmu_dict = None

    syllables_estimate: Callable[[str], int] | None = None
    try:
        import syllables as syllables_pkg  # type: ignore[import-not-found]

        syllables_estimate = syllables_pkg.estimate
    except Exception:
        syllables_estimate = None

    if cmu_dict is not None or syllables_estimate is not None:
        parts = []
        if cmu_dict is not None:
            parts.append("cmudict")
        if syllables_estimate is not None:
            parts.append("syllables")
        backend_name = f"fallback ({' + '.join(parts)})"

        def count_variants(word: str) -> tuple[int, ...] | None:
            if cmu_dict is not None:
                variants = _cmu_variants_from_dict(word, cmu_dict)
                if variants:
                    return variants
            if syllables_estimate is not None:
                return (int(syllables_estimate(word)),)
            return None

        def estimate(word: str) -> int:
            variants = count_variants(word)
            if variants:
                return variants[0]
            return _heuristic_estimate(word)

        return Backend(
            name=backend_name,
            count_variants=count_variants,
            estimate=estimate,
        )

    # 3. Last-resort stdlib-only heuristic
    return Backend(
        name="fallback (regex-heuristic)",
        count_variants=lambda word: (_heuristic_estimate(word),),
        estimate=_heuristic_estimate,
    )


def analyze_text(text: str, backend: Backend) -> None:
    tokens = WORD_RE.findall(text)
    if not tokens:
        print("No alphabetic words found to analyze.")
        return

    rows = []
    for token in tokens:
        cleaned = token.lower().strip("'")
        variants = backend.count_variants(cleaned)
        primary = backend.estimate(cleaned)
        rows.append((token, variants, primary))

    print(f"\nInput: {text!r}  [backend: {backend.name}]")
    print(f"{'Word':<18} {'Variants':<18} {'Est.'}")
    print("-" * 44)
    for token, variants, primary in rows:
        print(f"{token:<18} {str(variants):<18} {primary}")

    total = sum(r[2] for r in rows)
    print("-" * 44)
    print(f"Total words: {len(rows)} | Estimated total syllables: {total}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze syllable counts with automatic fallback backends."
    )
    parser.add_argument(
        "text",
        nargs="*",
        help="Word or phrase to analyze. Omit to enter interactive mode.",
    )
    parser.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Run an interactive loop until you type 'quit' or press Ctrl+D.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    backend = build_backend()

    if args.text:
        analyze_text(" ".join(args.text), backend)
        if not args.interactive:
            return 0

    print(
        f"Interactive syllable analyzer using {backend.name} "
        "(type 'quit' or press Ctrl+C/Ctrl+D):"
    )
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        if line.lower() in {"quit", "exit", ":q"}:
            break
        analyze_text(line, backend)

    return 0


if __name__ == "__main__":
    sys.exit(main())
