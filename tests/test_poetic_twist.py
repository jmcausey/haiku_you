import unittest

from haiku_you.composition.generator import Haiku
from haiku_you.poetic_twist import twist_haiku


class PoeticTwistTests(unittest.TestCase):
    def make_haiku(self, final_line):
        return Haiku(
            lines=["and keeps another name", "ago falls through like", final_line],
            pool_id="test",
            composition_recipe="ambiguous",
            source_entries=[],
            instructions={"clarity": "ambiguous"},
        )

    def test_changes_the_and_to_the_end_at_final_line_ending(self):
        original = self.make_haiku("day remembers the and")
        twisted = twist_haiku(original)

        self.assertEqual(twisted.lines[-1], "day remembers the end")
        self.assertEqual(original.lines[-1], "day remembers the and")
        self.assertEqual(twisted.instructions["poetic_twist"]["applied"], True)
        self.assertEqual(
            twisted.instructions["poetic_twist"]["changes"][0]["from"], "and"
        )

    def test_preserves_terminal_punctuation(self):
        twisted = twist_haiku(self.make_haiku("day remembers the and."))
        self.assertEqual(twisted.lines[-1], "day remembers the end.")

    def test_preserves_capitalization(self):
        twisted = twist_haiku(self.make_haiku("day remembers the AND"))
        self.assertEqual(twisted.lines[-1], "day remembers the END")

    def test_does_not_change_nonmatching_endings(self):
        original = self.make_haiku("day remembers the light")
        twisted = twist_haiku(original)

        self.assertEqual(twisted.lines, original.lines)
        self.assertFalse(twisted.instructions["poetic_twist"]["applied"])

    def test_does_not_change_an_internal_occurrence(self):
        original = self.make_haiku("day remembers the and again")
        twisted = twist_haiku(original)

        self.assertEqual(twisted.lines, original.lines)
        self.assertFalse(twisted.instructions["poetic_twist"]["applied"])


if __name__ == "__main__":
    unittest.main()
