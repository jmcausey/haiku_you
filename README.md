# haiku_you

A modular haiku-generation system built around two independent layers:

- **TokenRoll** retrieves source material and extracts ideas, tokens, frequency, syllable estimates, and source provenance.
- **haiku_you** adapts that structured material into reusable pools and applies composition recipes to generate haiku.

The separation is:

`source material → TokenRoll → haiku_you Pool → composition recipe + generator → haiku`

TokenRoll does not compose poetry. haiku_you does not duplicate source retrieval or tokenization.

## Install

Python 3.11 or newer:

```bash
python -m pip install -e .
```

The package installs TokenRoll directly from its GitHub repository as a dependency.

## Quick start: local text

```bash
python -m haiku_you examples/source.txt
python -m haiku_you examples/source.txt --recipe ambiguous
```

## Use TokenRoll roller files

A `.roller` file defines a source and the extraction settings. You can pass one or more consumer files to haiku_you:

```bash
python -m haiku_you \
  examples/poetry_com_request.roller \
  examples/poetry_com_poem.roller \
  examples/poetry_com_comments.roller
```

The request definition is shared by the poem and comments consumers. TokenRoll fetches the named request once during that invocation, then creates separate TokenRoll objects for the two sections. haiku_you adapts each result into a pool and generates one haiku per pool.

To select a composition style:

```bash
python -m haiku_you \
  examples/poetry_com_request.roller \
  examples/poetry_com_poem.roller \
  examples/poetry_com_comments.roller \
  --recipe playful
```

## Python API

```python
from tokenroll import load_rollers
from haiku_you import HaikuGenerator, TokenRollPoolRecipe, get_composition_recipe

rolls = load_rollers([
    "examples/poetry_com_request.roller",
    "examples/poetry_com_poem.roller",
    "examples/poetry_com_comments.roller",
])

adapter = TokenRollPoolRecipe()
generator = HaikuGenerator()
recipe = get_composition_recipe("observational")

for roll in rolls:
    pool = adapter.build(roll)
    haiku = generator.generate(pool, recipe)
    print(haiku.text)
```

## Composition recipes

Composition recipes describe poetic behavior independently of source retrieval:

- **observational** — restrained, concrete observation.
- **ambiguous** — reflective imagery with competing interpretations.
- **playful** — unexpected associations and semantic displacement.

The initial generator uses transparent templates. It is an architectural baseline, not a claim to solve natural-language composition.

## Data and provenance

The TokenRoll adapter preserves token frequency, syllable estimates, associated idea text, source references, and the original idea records in the resulting Pool. The existing Pool serialization contract remains available to downstream composition code.

## Tests

```bash
python -m unittest discover -s tests -v
```
