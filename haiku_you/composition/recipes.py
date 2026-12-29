"""Composable poetic directions and their initial presets."""

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class CompositionRecipe:
    """Instructions describing the desired poetic behavior."""

    name: str
    direction: str = "observational"
    sentiment: str = "neutral"
    clarity: str = "clear"
    imagery: str = "concrete"
    semantic_treatment: str = "direct"
    structure: str = "three_line"
    strength: float = 0.7
    preferred_qualities: tuple[str, ...] = ()
    description: str = ""
    metadata: dict[str, str] = field(default_factory=dict)


RECIPES: dict[str, CompositionRecipe] = {
    "observational": CompositionRecipe(
        name="observational", direction="observational", sentiment="detached",
        clarity="clear", imagery="concrete", semantic_treatment="direct",
        preferred_qualities=("quiet", "still", "delicate", "subtle"),
        description="An external observation, restrained and concrete.",
    ),
    "ambiguous": CompositionRecipe(
        name="ambiguous", direction="reflective", sentiment="melancholy",
        clarity="ambiguous", imagery="metaphorical",
        semantic_treatment="double_meaning", strength=0.9,
        preferred_qualities=("uncertain", "quiet", "gradual", "loss"),
        description="Reflective imagery with room for competing interpretations.",
    ),
    "playful": CompositionRecipe(
        name="playful", direction="unexpected", sentiment="playful",
        clarity="oblique", imagery="sensory",
        semantic_treatment="semantic_displacement", strength=0.8,
        preferred_qualities=("strange", "bright", "quick", "curious"),
        description="Unexpected associations and a light semantic turn.",
    ),
    "phonetic": CompositionRecipe(
        name="phonetic", direction="sound_first", sentiment="open",
        clarity="nonsemantic", imagery="sonic",
        semantic_treatment="phonetic_association", structure="5-7-5",
        strength=1.0,
        description="Source-only vocabulary arranged for cadence, stress, assonance, and consonant texture.",
    ),
}


def get_composition_recipe(name: str) -> CompositionRecipe:
    """Return a named preset, raising a useful error for unknown names."""
    try:
        return RECIPES[name]
    except KeyError as exc:
        choices = ", ".join(sorted(RECIPES))
        raise ValueError(f"Unknown composition recipe {name!r}. Choose: {choices}") from exc
