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

This installs the `haiku_you` command, TokenRoll, and the CMU pronunciation data used for phonetic composition.

## Quick start

Phonetic composition is the default:

```bash
haiku_you examples/source.txt
```

Earlier compositional approaches remain available:

```bash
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

The request is fetched once. haiku_you prints the final scraped URL once, followed by the generated responses.

## Phonetic composition

The `phonetic` recipe is the default. It treats the source as a sound corpus rather than a semantic outline:

- Source words are the vocabulary boundary; the composer does not invent connective language.
- Candidate lines are assembled to a 5-7-5 syllable pattern.
- CMU pronunciations provide syllable counts and lexical stress where available.
- Candidate scoring considers stress cadence, assonance, alliteration, consonant texture, and rhyme.
- Candidate poems are searched and scored; `--seed` makes a run reproducible.
- Meaning is deliberately not a primary optimization target.

Unrecognized words use TokenRoll's syllable estimate, with a spelling-based fallback when necessary. Pronunciation analysis is English-oriented.

Try repeatable and varied runs:

```bash
haiku_you --seed 42 examples/poetry_com_request.roller examples/poetry_com_poem.roller
haiku_you --seed 43 examples/poetry_com_request.roller examples/poetry_com_poem.roller
```

The older `observational`, `ambiguous`, and `playful` recipes remain available as template-based approaches.

## Poetic twist

The optional `--poetic-twist` flag applies a separate, conservative language transformation after composition. It is independent of phonetic composition.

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
generator = HaikuGenerator(seed=42)
recipe = get_composition_recipe("phonetic")

for roll in rolls:
    pool = adapter.build(roll)
    haiku = generator.generate(pool, recipe)
    print(haiku.text)
```

## Composition recipes

- **phonetic** — source-only sound composition, 5-7-5 cadence, stress, assonance, alliteration, and consonant texture.
- **observational** — restrained, concrete observation.
- **ambiguous** — reflective imagery with competing interpretations.
- **playful** — unexpected associations and semantic displacement.

## Data and provenance

The TokenRoll adapter preserves token frequency, syllable estimates, associated idea text, source references, and original idea records in the resulting Pool. The final scraped URL is retained as `tokenroll_url` in pool metadata and on each entry's source record.

## Tests

```bash
python -m unittest discover -s tests -v
```
