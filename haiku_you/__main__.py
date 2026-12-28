"""Command-line entry point for the initial text-to-haiku pipeline."""

import argparse

from haiku_you.composition.generator import HaikuGenerator
from haiku_you.composition.recipes import get_composition_recipe
from haiku_you.recipes.text import TextFileRecipe


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a word pool and generate a haiku.")
    parser.add_argument("source", help="UTF-8 text file used to build a pool")
    parser.add_argument(
        "--recipe",
        default="observational",
        choices=("observational", "ambiguous", "playful"),
        help="composition recipe to apply",
    )
    parser.add_argument("--pool-id", help="optional name for the generated pool")
    args = parser.parse_args()

    pool = TextFileRecipe().build(args.source, pool_id=args.pool_id or "source_text")
    haiku = HaikuGenerator().generate(pool, get_composition_recipe(args.recipe))
    print(haiku.text)


if __name__ == "__main__":
    main()
