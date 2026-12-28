import tempfile
import unittest
from pathlib import Path

from haiku_you.composition.generator import HaikuGenerator
from haiku_you.composition.recipes import get_composition_recipe
from haiku_you.pools import Pool, PoolEntry
from haiku_you.recipes.text import TextFileRecipe, estimate_syllables


class PoolTests(unittest.TestCase):
    def test_pool_round_trip(self):
        pool = Pool(
            pool_id="test",
            entries=[PoolEntry(term="frost", associations=["window"])],
        )
        restored = Pool.from_dict(pool.to_dict())
        self.assertEqual(restored.pool_id, "test")
        self.assertEqual(restored.entries[0].term, "frost")
        self.assertEqual(restored.entries[0].associations, ["window"])

    def test_text_recipe_extracts_terms_and_associations(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source.txt"
            path.write_text("Frost covers the window. Morning comes.", encoding="utf-8")
            pool = TextFileRecipe().build(path)
        terms = {entry.term for entry in pool.entries}
        self.assertIn("frost", terms)
        self.assertIn("window", terms)
        frost = next(entry for entry in pool.entries if entry.term == "frost")
        self.assertIn("window", frost.associations)

    def test_syllable_estimate_is_available_as_metadata(self):
        self.assertEqual(estimate_syllables("frost"), 1)


class CompositionTests(unittest.TestCase):
    def setUp(self):
        self.pool = Pool(
            pool_id="winter",
            entries=[
                PoolEntry(term="frost", associations=["glass"], qualities=["quiet"]),
                PoolEntry(term="window", associations=["morning"]),
                PoolEntry(term="silence", associations=["winter"]),
                PoolEntry(term="ledger", associations=["memory"]),
            ],
        )

    def test_generator_returns_three_lines_and_provenance(self):
        result = HaikuGenerator().generate(
            self.pool, get_composition_recipe("observational")
        )
        self.assertEqual(len(result.lines), 3)
        self.assertEqual(result.pool_id, "winter")
        self.assertEqual(len(result.source_entries), 3)
        self.assertEqual(result.composition_recipe, "observational")

    def test_composition_recipe_changes_realization(self):
        generator = HaikuGenerator()
        clear = generator.generate(self.pool, get_composition_recipe("observational"))
        ambiguous = generator.generate(self.pool, get_composition_recipe("ambiguous"))
        self.assertNotEqual(clear.lines, ambiguous.lines)
        self.assertEqual(ambiguous.instructions["clarity"], "ambiguous")

    def test_generator_rejects_too_small_pool(self):
        with self.assertRaises(ValueError):
            HaikuGenerator().generate(
                Pool(pool_id="small", entries=[PoolEntry(term="one")]),
                get_composition_recipe("observational"),
            )


if __name__ == "__main__":
    unittest.main()
