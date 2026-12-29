"""Run with python -m unittest data_preprocessing.test_peptide_similarity."""

import unittest
from random import Random

import parasail

from data_preprocessing.peptide_similarity import qmap_identity, sequence_identity


class PeptideSimilarityTests(unittest.TestCase):
    def test_known_identities(self):
        cases = [
            ("acde", "ACDE", 1.0),
            ("D", "E", 0.0),  # Positive substitution score, no exact match.
            ("ACDF", "ACNF", 3 / 4),
            ("ACDE", "ACE", 3 / 4),
            ("ACDE", "CDE", 3 / 4),
            ("ACCCCCE", "AE", 2 / 7),
            ("CWAWL", "CATL", 0.6),
            ("AXG", "AAG", 2 / 3),
        ]
        for identity in (sequence_identity, qmap_identity):
            for a, b, expected in cases:
                with self.subTest(function=identity.__name__, a=a, b=b):
                    self.assertEqual(identity(a, b), expected)
                    self.assertEqual(identity(b, a), expected)

    def test_gaps_at_both_ends(self):
        # ACDEF- aligned to -CDEFA has six columns. Parasail reports five.
        self.assertEqual(sequence_identity("ACDEF", "CDEFA"), 4 / 6)
        self.assertEqual(qmap_identity("ACDEF", "CDEFA"), 4 / 5)

    def test_invalid_peptides(self):
        for identity in (sequence_identity, qmap_identity):
            for invalid in ("", "   ", "A-C", "A C", "A1", "A*", "Aß"):
                with (
                    self.subTest(function=identity.__name__, invalid=invalid),
                    self.assertRaises(ValueError),
                ):
                    identity("AC", invalid)
            with self.assertRaises(TypeError):
                identity(None, "AC")

    def test_rolling_dp_against_full_traceback(self):
        rng = Random(42)
        for _ in range(100):
            pair = [
                "".join(rng.choices("ACDEFGHIKLMNPQRSTVWY", k=rng.randint(1, 24)))
                for _ in range(2)
            ]
            a, b = sorted(pair, key=lambda s: (len(s), s), reverse=True)
            trace = parasail.nw_trace_scan_32(a, b, 5, 1, parasail.blosum45).traceback
            matches = sum(x == y for x, y in zip(trace.query, trace.ref))
            expected = matches / len(trace.query)
            with self.subTest(a=a, b=b):
                self.assertEqual(sequence_identity(a, b), expected)
                self.assertEqual(sequence_identity(b, a), expected)


if __name__ == "__main__":
    unittest.main()
