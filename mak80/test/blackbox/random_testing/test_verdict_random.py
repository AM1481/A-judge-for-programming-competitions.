# Black-box testing, technique: random testing
# Tool: unittest (coverage.py for coverage). Function under test: judge() in verdict.py
# Each test states its input and expected result; run to see the actual result.

import random
import unittest

from mak80.verdict import judge

VALID = {"Compile Error", "Time Limit Exceeded", "Runtime Error",
         "Accepted", "Presentation Error", "Wrong Answer"}


def random_text(rng):
    words = [rng.choice(["a", "b", "12", "x y", "7"]) for _ in range(rng.randint(0, 4))]
    return rng.choice([" ", "\n", "  "]).join(words)


class TestVerdictRandom(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(7095)

    def make(self):
        return {"compiled": self.rng.random() > 0.2,
                "output": random_text(self.rng),
                "runtime": round(self.rng.uniform(0, 4), 3),
                "exit_code": self.rng.choice([0, 0, 0, 1, 2, -1])}

    def test_verdict_is_always_one_of_six_values(self):
        for _ in range(500):
            r = self.make()
            self.assertIn(judge(r, random_text(self.rng), 2.0), VALID)

    def test_not_compiled_always_compile_error(self):
        for _ in range(200):
            r = self.make()
            r["compiled"] = False
            self.assertEqual(judge(r, random_text(self.rng), 2.0), "Compile Error")

    def test_slow_compiled_run_always_time_limit(self):
        for _ in range(200):
            r = self.make()
            r["compiled"] = True
            r["runtime"] = 2.0 + self.rng.uniform(0.001, 5)
            self.assertEqual(judge(r, random_text(self.rng), 2.0), "Time Limit Exceeded")

    def test_identical_output_on_clean_run_always_accepted(self):
        for _ in range(200):
            text = random_text(self.rng)
            r = {"compiled": True, "output": text, "runtime": 1.0, "exit_code": 0}
            self.assertEqual(judge(r, text, 2.0), "Accepted")


if __name__ == "__main__":
    unittest.main()
