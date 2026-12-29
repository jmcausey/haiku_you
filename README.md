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

Choose a composition style:

```bash
haiku_you \
  examples/poetry_com_request.roller \
  examples/poetry_com_poem.roller \
  examples/poetry_com_comments.roller \
  --recipe playful
```

## Source-aware selection and variation

The generator now selects words using weighted random sampling without replacement. Recipe qualities, source frequency, the number of idea relationships, and the amount of source context all influence selection. Common grammatical function words (such as "the", "and", and "of") are avoided when at least three substantive words are available.

Associations are also varied rather than always taking the first item. The composition templates remain unchanged; this update changes which source material fills them, not the template language itself.

By default, runs vary. Supply `--seed` when you want a repeatable result:

```bash
haiku_you --recipe playful --seed 42 examples/poetry_com_request.roller examples/poetry_com_poem.roller
```

The same source, recipe, and seed reproduce the same output. Different seeds allow different selections.

## Poetic twist

The optional `--poetic-twist` flag applies a separate, conservative language transformation after composition:

```bash
haiku_you --recipe ambiguous --poetic-twist \
  examples/poetry_com_request.roller \
  examples/poetry_com_poem.roller \
  examples/poetry_com_comments.roller
```

The first rule recognizes an ending such as `day remembers the and` and turns it into `day remembers the end`. It only examines the final word of the final line, preserves punctuation and capitalization, and leaves nonmatching text unchanged. The original Haiku object is not modified; the transformed copy records whether a twist was applied in its `instructions` metadata.

This is an initial rule-based experiment, not a general spelling corrector or semantic rewriting system. Additional near-word and sound-based transformations can be added as independently tested rules.

## Python API

```python
from tokenroll import load_rollers
from haiku_you import (
    HaikuGenerator,
    TokenRollPoolRecipe,
    get_composition_recipe,
    twist_haiku,
)

rolls = load_rollers([
    "examples/poetry_com_request.roller",
    "examples/poetry_com_poem.roller",
    "examples/poetry_com_comments.roller",
])

adapter = TokenRollPoolRecipe()
generator = HaikuGenerator(seed=42)
recipe = get_composition_recipe("ambiguous")

for roll in rolls:
    pool = adapter.build(roll)
    haiku = generator.generate(pool, recipe)
    haiku = twist_haiku(haiku)
    print(haiku.text)
```

## Composition recipes

- **observational** — restrained, concrete observation.
- **ambiguous** — reflective imagery with competing interpretations.
- **playful** — unexpected associations and semantic displacement.

The generator uses transparent templates. It is an evolving composition system, not a claim to solve natural-language composition.

## Data and provenance

The TokenRoll adapter preserves token frequency, syllable estimates, associated idea text, source references, and original idea records in the resulting Pool. The final scraped URL is retained as `tokenroll_url` in pool metadata and on each entry's source record.

## Tests

```bash
python -m unittest discover -s tests -v
```
