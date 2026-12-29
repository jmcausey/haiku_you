import unittest

import pronouncing

from haiku_you.composition.generator import HaikuGenerator
from haiku_you.composition.recipes import get_composition_recipe
from haiku_you.composition.phonetics import line_resonance, profile_word
from haiku_you.pools import Pool, PoolEntry


class PhoneticCompositionTests(unittest.TestCase):
    def setUp(self):
        words = [
            ("silver", 2), ("whisper", 2), ("willow", 2), ("winter", 2),
            ("river", 2), ("ripple", 2), ("velvet", 2), ("violet", 3),
            ("amber", 2), ("echo", 2), ("ember", 2), ("hollow", 2),
            ("morning", 2), ("tender", 2), ("thunder", 2), ("petal", 2),
            ("shadow", 2), ("feather", 2), ("ocean", 2), ("island", 2),
            ("lilac", 2), ("lullaby", 3), ("meadow", 2), ("marble", 2),
            ("lantern", 2), ("orchid", 2), ("mist", 1), ("autumn", 2),
            ("music", 2), ("snow", 1), ("satin", 2), ("dawn", 1),
        ]
        self.pool = Pool(
            pool_id="sound-source",
            entries=[
                PoolEntry(term=word, linguistic={"syllables_estimate": syllables, "frequency": 1})
                for word, syllables in words
            ],
        )

    def test_phonetic_recipe_builds_source_only_five_seven_five(self):
        result = HaikuGenerator(seed=42).generate(
            self.pool, get_composition_recipe("phonetic")
        )
        self.assertEqual(len(result.lines), 3)
        self.assertEqual(result.instructions["syllable_pattern"], [5, 7, 5])
        self.assertEqual(
            [sum(pronouncing.syllable_count(pronouncing.stresses(
                pronouncing.phones_for_word(word)[0]
            )) for word in line.split()) for line in result.lines],
            [5, 7, 5],
        )
        source_words = {entry.term.lower() for entry in self.pool.entries}
        output_words = [word.lower() for line in result.lines for word in line.split()]
        self.assertTrue(set(output_words).issubset(source_words))
        self.assertEqual(len(output_words), len(set(output_words)))

    def test_seed_reproduces_phonetic_composition(self):
        recipe = get_composition_recipe("phonetic")
        first = HaikuGenerator(seed=19).generate(self.pool, recipe)
        second = HaikuGenerator(seed=19).generate(self.pool, recipe)
        self.assertEqual(first.lines, second.lines)

    def test_different_seeds_can_change_phonetic_composition(self):
        recipe = get_composition_recipe("phonetic")
        poems = {
            tuple(HaikuGenerator(seed=seed).generate(self.pool, recipe).lines)
            for seed in range(8)
        }
        self.assertGreater(len(poems), 1)

    def test_line_resonance_scores_empty_and_populated_lines(self):
        self.assertEqual(line_resonance([]), 0.0)
        line = [profile_word("silver"), profile_word("whisper")]
        self.assertGreater(line_resonance(line), 0.0)

    def test_insufficient_source_vocabulary_has_clear_error(self):
        small = Pool(
            pool_id="small",
            entries=[PoolEntry(term="frost"), PoolEntry(term="window"), PoolEntry(term="silence")],
        )
        with self.assertRaisesRegex(ValueError, "source-only 5-7-5"):
            HaikuGenerator(seed=1).generate(small, get_composition_recipe("phonetic"))


if __name__ == "__main__":
    unittest.main()
