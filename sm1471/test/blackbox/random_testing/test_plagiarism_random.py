# Black-box testing, technique: random testing
# Tool: unittest (coverage.py for coverage). Function under test: PlagiarismDetector (normalize_code, calculate_similarity, check_plagiarism) in plagiarism_detector.py
# Each test states its input and expected result; run to see the actual result.

import random
from difflib import SequenceMatcher
import unittest
from sm1471.plagiarism_detector import PlagiarismDetector

ADD = "def add(a, b):\n    return a + b\n"
MUL = "def multiply(a, b):\n    return a * b\n"

D = PlagiarismDetector()
ALPHABET = "abcdefghijklmnopqrstuvwxyz0123456789=+-*()_,:"


def random_code(rng, low=1, high=60):
    return "".join(rng.choice(ALPHABET) for _ in range(rng.randint(low, high)))


def disguise(rng, code):
    out = []
    for ch in code:
        out.append(ch.upper() if rng.random() < 0.3 else ch)
        if rng.random() < 0.3:
            out.append(rng.choice([" ", "\n", "\t"]))
    return "".join(out) + "  # " + random_code(rng, 1, 10)


class TestRandom(unittest.TestCase):
    def test_disguised_copy_is_always_100(self):
        rng = random.Random(21)
        for _ in range(200):
            code = random_code(rng)
            self.assertEqual(D.calculate_similarity(code, disguise(rng, code)), 100.0)

    def test_similarity_matches_difflib(self):
        rng = random.Random(22)
        for _ in range(200):
            a, b = random_code(rng), random_code(rng)
            expected = round(SequenceMatcher(None, a, b).ratio() * 100, 2)
            self.assertEqual(D.calculate_similarity(a, b), expected)

    def test_similarity_always_in_range(self):
        rng = random.Random(23)
        for _ in range(200):
            value = D.calculate_similarity(random_code(rng), random_code(rng))
            self.assertTrue(0 <= value <= 100)

    def test_flag_matches_threshold(self):
        rng = random.Random(24)
        for _ in range(100):
            existing = {i: random_code(rng) for i in range(rng.randint(0, 6))}
            for item in D.check_plagiarism(random_code(rng), existing):
                self.assertEqual(item["plagiarism_detected"], item["similarity"] >= 80)

    def test_result_count_matches_input(self):
        rng = random.Random(25)
        for _ in range(100):
            existing = {i: random_code(rng) for i in range(rng.randint(0, 8))}
            self.assertEqual(len(D.check_plagiarism("x", existing)), len(existing))

    def test_normalize_is_idempotent(self):
        rng = random.Random(26)
        for _ in range(100):
            once = D.normalize_code(disguise(rng, random_code(rng)))
            self.assertEqual(D.normalize_code(once), once)

    def test_normalized_has_no_whitespace_or_capitals(self):
        rng = random.Random(27)
        for _ in range(100):
            out = D.normalize_code(disguise(rng, random_code(rng)))
            self.assertEqual(out, "".join(out.split()).lower())


if __name__ == "__main__":
    unittest.main()
