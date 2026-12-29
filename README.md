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

This installs the `haiku_you` command and TokenRoll dependency.

## Quick start: local text

```bash
haiku_you examples/source.txt
haiku_you examples/source.txt --recipe ambiguous
```

## Use TokenRoll roller files

A `.roller` request can be shared by any number of consumer rollers. Pass the request and consumers together:

```bash
haiku_you \
  examples/poetry_com_request.roller \
  examples/poetry_com_poem.roller \
  examples/poetry_com_comments.roller
```

The request is fetched once. haiku_you prints the final scraped URL once, followed by the generated responses. Consumer names are omitted so the output is suitable for piping or saving as a clean text response.

For example, the output shape is:

```text
https://www.poetry.com/random.php

first generated response

second generated response
```

Choose a composition style:

```bash
haiku_you \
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
    print(roll.url)
    print(haiku.text)
```

## Composition recipes

- **observational** — restrained, concrete observation.
- **ambiguous** — reflective imagery with competing interpretations.
- **playful** — unexpected associations and semantic displacement.

The initial generator uses transparent templates. It is an architectural baseline, not a claim to solve natural-language composition.

## Data and provenance

The TokenRoll adapter preserves token frequency, syllable estimates, associated idea text, source references, and original idea records in the resulting Pool. The final scraped URL is retained as `tokenroll_url` in pool metadata and on each entry's source record.

## Tests

```bash
python -m unittest discover -s tests -v
```
