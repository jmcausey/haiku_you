"""Command-line entry point for TokenRoll-backed haiku generation."""

import argparse
from pathlib import Path

from tokenroll import TokenRoller, load_rollers

from haiku_you.composition.generator import HaikuGenerator
from haiku_you.composition.recipes import get_composition_recipe
from haiku_you.poetic_twist import twist_haiku
from haiku_you.recipes.tokenroll import TokenRollPoolRecipe


def main() -> None:
    parser = argparse.ArgumentParser(description="Build pools with TokenRoll and generate haiku.")
    parser.add_argument("sources", nargs="+", help="UTF-8 text files or TokenRoll .roller files")
    parser.add_argument(
        "--recipe", default="phonetic",
        choices=("phonetic", "observational", "ambiguous", "playful"),
        help="composition recipe to apply (default: phonetic)",
    )
    parser.add_argument("--pool-id", help="optional pool name (for a single source)")
    parser.add_argument("--seed", type=int, help="optional random seed for reproducible output")
    parser.add_argument(
        "--poetic-twist", action="store_true",
        help="apply a conservative poetic transformation to the final line",
    )
    args = parser.parse_args()

    paths = [Path(item) for item in args.sources]
    roller_paths = [path for path in paths if path.suffix == ".roller"]
    if roller_paths and len(roller_paths) != len(paths):
        parser.error("Use either .roller files or text files in one invocation, not both.")
    if roller_paths:
        rolls = load_rollers(roller_paths)
    else:
        rolls = [
            TokenRoller().roll_text(
                path.read_text(encoding="utf-8"),
                name=args.pool_id or path.stem,
                source=str(path),
            )
            for path in paths
        ]

    adapter = TokenRollPoolRecipe()
    generator = HaikuGenerator(seed=args.seed)
    composition = get_composition_recipe(args.recipe)
    printed_urls: set[str] = set()
    for index, roll in enumerate(rolls):
        pool_id = args.pool_id if args.pool_id and len(rolls) == 1 else roll.name
        pool = adapter.build(roll, pool_id=pool_id)
        try:
            haiku = generator.generate(pool, composition)
        except ValueError as exc:
            parser.error(f"{roll.name}: {exc}")
        if args.poetic_twist:
            haiku = twist_haiku(haiku)
        if roll.url and roll.url not in printed_urls:
            if index:
                print()
            print(roll.url)
            printed_urls.add(roll.url)
        elif index:
            print()
        print(haiku.text)


if __name__ == "__main__":
    main()
