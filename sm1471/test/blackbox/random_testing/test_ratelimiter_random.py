# Black-box testing, technique: random testing
# Tool: unittest (coverage.py for coverage). Function under test: allow_submission and __init__ in SubmissionRateLimiter (submission_rate_limiter.py)
# Each test states its input and expected result; run to see the actual result.

import random
from unittest import mock
import unittest
from sm1471 import submission_rate_limiter as srl
from sm1471.submission_rate_limiter import SubmissionRateLimiter


class Clock:
    def __init__(self):
        self.now = 1000.0
        patcher = mock.patch.object(srl.time, "monotonic", side_effect=lambda: self.now)
        patcher.start()
        self.patcher = patcher

    def stop(self):
        self.patcher.stop()

    def advance(self, seconds):
        self.now += seconds


class LimiterCase(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.addCleanup(self.clock.stop)

    def make(self, max_submissions=5, time_window=60):
        return SubmissionRateLimiter(max_submissions, time_window)

    def fill(self, limiter, user="u", count=5):
        return [limiter.allow_submission(user) for _ in range(count)]


def reference(events, limit, window):
    accepted = {}
    out = []
    for t, user in events:
        times = [x for x in accepted.get(user, []) if t - x < window]
        if len(times) < limit:
            times.append(t)
            out.append(True)
        else:
            out.append(False)
        accepted[user] = times
    return out


class TestRandom(LimiterCase):
    def test_random_sequences_match_reference_model(self):
        rng = random.Random(11)
        for _ in range(150):
            limit = rng.randint(1, 6)
            window = rng.choice([1, 5, 10, 60])
            limiter = self.make(limit, window)
            events = []
            t = 1000.0
            for _ in range(rng.randint(1, 40)):
                t += rng.choice([0, 0.5, 1, 3, 7, 30, 61])
                events.append((t, rng.choice("abc")))
            got = []
            for when, user in events:
                self.clock.now = when
                got.append(limiter.allow_submission(user))
            self.assertEqual(got, reference(events, limit, window))

    def test_never_more_than_limit_in_any_window(self):
        rng = random.Random(12)
        for _ in range(100):
            limit = rng.randint(1, 5)
            limiter = self.make(limit, 20)
            accepted = []
            self.clock.now = 1000.0
            for _ in range(60):
                self.clock.now += rng.uniform(0, 8)
                if limiter.allow_submission("u"):
                    accepted.append(self.clock.now)
            for i, start in enumerate(accepted):
                inside = [x for x in accepted[i:] if x - start < 20]
                self.assertLessEqual(len(inside), limit)

    def test_random_users_do_not_affect_each_other(self):
        rng = random.Random(13)
        limiter = self.make(3, 60)
        for user in range(50):
            self.assertEqual(self.fill(limiter, user, 4), [True, True, True, False])

    def test_after_long_pause_everyone_allowed(self):
        rng = random.Random(14)
        limiter = self.make(2, 30)
        users = [rng.randint(0, 5) for _ in range(30)]
        for u in users:
            limiter.allow_submission(u)
        self.clock.advance(31)
        for u in set(users):
            self.assertTrue(limiter.allow_submission(u))

    def test_random_limits_exact_count_allowed(self):
        rng = random.Random(15)
        for _ in range(100):
            limit = rng.randint(1, 20)
            limiter = self.make(limit, 60)
            results = self.fill(limiter, count=limit + 5)
            self.assertEqual(results.count(True), limit)


if __name__ == "__main__":
    unittest.main()
