# Repository Instructions

## Build and run

- Python 3.11+ is required.
- Install the editable package and its dependencies: `python -m pip install -e .`
- Run the CLI after installation: `haiku_you examples/source.txt`
- Use `--seed 42` for reproducible output, `--recipe phonetic|observational|ambiguous|playful` to select composition, and `--poetic-twist` for the separate final-line transformation.
- `.roller` inputs and local text-file inputs are separate modes: the CLI rejects mixing them in one invocation.

## Tests

The suite uses `unittest`; it is not configured for pytest.

- Full suite: `python -m unittest discover -s tests -v`
- One test file: `python -m unittest discover -s tests -p 'test_pipeline.py' -v`
- One test method: `python -m unittest discover -s tests -p 'test_pipeline.py' -k test_pool_round_trip -v`

There is no configured lint or formatting command in `pyproject.toml` or the repository.

## Architecture

The pipeline is:

`source text or .roller file -> TokenRoll -> Pool -> CompositionRecipe -> HaikuGenerator -> Haiku`

- `haiku_you/__main__.py` owns CLI parsing, source/roller dispatch, adapter construction, and output ordering.
- `haiku_you/recipes/` contains source adapters. `TokenRollPoolRecipe` converts `TokenRoll` data into the shared `Pool` model; `TextFileRecipe` adapts local text through TokenRoll.
- `haiku_you/pools.py` is the serializable boundary data model: `Pool` contains `PoolEntry` objects plus metadata.
- `haiku_you/composition/recipes.py` defines immutable named composition directions.
- `haiku_you/composition/generator.py` dispatches between template-based recipes and the phonetic search, and owns seeded random selection.
- `haiku_you/composition/phonetics.py` maps English words to CMU pronunciations and provides fallback syllable/stress/sound profiles.
- `haiku_you/poetic_twist.py` applies an independent, copy-preserving final-line transformation.

## Repository conventions

- Preserve the two-layer separation: TokenRoll retrieves and processes source material; haiku_you adapts it into pools and composes poetry. Do not duplicate TokenRoll extraction in composition code.
- `Pool` and `PoolEntry` are data contracts. Keep their fields serializable and update `to_dict()`/`from_dict()` together if the schema changes.
- Source provenance belongs in `PoolEntry.source`, context and idea text belong in `context`/pool metadata, and frequency/syllable estimates belong in `linguistic`.
- Composition recipes are registered in `RECIPES`; new CLI recipe names must also be exposed through `get_composition_recipe()` and the argparse choices.
- The default `phonetic` recipe is source-only and must retain the 5-7-5 pattern and avoid repeated words in a generated poem.
- For unknown pronunciations, `profile_word()` falls back to the TokenRoll syllable estimate and then a spelling-based estimate; preserve this fallback behavior.
- `HaikuGenerator(seed=...)` uses a private `random.Random(seed)` instance so each seed should produce repeatable selections. Tests rely on this for reproducibility.
- `twist_haiku()` must return a transformed copy and leave the original `Haiku` unchanged.
- When using multiple roller files, one request is fetched once and the final URL is printed once; preserve CLI URL deduplication behavior.
