# haiku_you

haiku generator scrape data organize

data into word/idea pools data set

to be reused later, maybe


A modular haiku-generation system built around two independent recipe systems:

- **Pool recipes** retrieve or process source material and return reusable pool objects.
- **Composition recipes** describe how material should be shaped into poetry: direction, sentiment, clarity, imagery, semantic treatment, and structure.
- **The generator** combines one or more pools with a composition recipe to produce haiku while preserving source provenance.

The central separation is:

`source material → pool recipe → pool → composition recipe + generator → haiku`

A recipe that builds a pool does not need to know how poems are composed. A composition recipe does not need to know where its pool came from.

## Initial implementation

This first version provides:

- A common JSON-serializable pool and entry model.
- A pool-recipe interface.
- A local text-file recipe with basic token extraction and sentence-level associations.
- A composition-recipe model with configurable poetic direction, sentiment, clarity, imagery, semantic treatment, and structure.
- A deterministic generator that selects pool entries and records their provenance.
- A small test suite for the complete pipeline.

The initial generator is intentionally modest: its templates demonstrate the architecture, not a claim to solve natural-language composition. More advanced linguistic analysis, semantic ambiguity, syllable-aware composition, and external scrapers can be added behind the same interfaces.

## Quick start

Python 3.11 or newer:

```bash
python -m pip install -e .
python -m haiku_you examples/source.txt
python -m unittest discover -s tests -v
```

Choose a composition recipe:

```bash
python -m haiku_you examples/source.txt --recipe ambiguous
```

## Project concepts

### Pool recipes

A pool recipe returns a `Pool` containing reusable `PoolEntry` objects. Entries can include terms, associations, qualities, linguistic metadata, source information, and context.

Examples to add over time: web pages, news, weather observations, financial data, literature, dictionaries, and user-provided text.

### Composition recipes

A composition recipe is a set of compositional instructions, not merely a fixed three-line template. Its dimensions can include:

- Direction: observational, narrative, reflective, declarative.
- Sentiment: hopeful, melancholy, detached, ominous, playful.
- Clarity: literal, ambiguous, obscure.
- Imagery: concrete, abstract, sensory, metaphorical.
- Semantic treatment: double meaning, literalization, displacement, misinterpretation.
- Structure: traditional syllabic forms, free-form, fragmentary.

Composition recipes should be combinable and parameterized. The generator is responsible for applying those instructions to pool material.

### Design principles

1. Pools are reusable data objects and are independent of composition.
2. Pool and composition recipes are separate extension points.
3. Source provenance should survive selection and generation.
4. Linguistic metadata is descriptive evidence, not an unquestionable truth.
5. Traditional 5-7-5 syllable structure is an optional constraint, not a universal requirement.
6. Start with transparent, testable behavior; add sophisticated language processing as separate components.
