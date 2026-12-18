# Black-box testing, technique: boundary value analysis
# Tool: unittest (coverage.py for coverage). Function under test: allow_submission and __init__ in SubmissionRateLimiter (submission_rate_limiter.py)
# Each test states its input and expected result; run to see the actual result.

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


class TestBoundaryValue(LimiterCase):
    def test_one_below_limit_next_allowed(self):
        limiter = self.make(5, 60)
        self.fill(limiter, count=4)
        self.assertTrue(limiter.allow_submission("u"))

    def test_exactly_at_limit_next_rejected(self):
        limiter = self.make(5, 60)
        self.fill(limiter, count=5)
        self.assertFalse(limiter.allow_submission("u"))

    def test_one_above_limit_rejected(self):
        limiter = self.make(5, 60)
        self.fill(limiter, count=6)
        self.assertFalse(limiter.allow_submission("u"))

    def test_limit_of_one_first_allowed(self):
        self.assertTrue(self.make(1, 60).allow_submission("u"))

    def test_limit_of_one_second_rejected(self):
        limiter = self.make(1, 60)
        limiter.allow_submission("u")
        self.assertFalse(limiter.allow_submission("u"))

    def test_limit_of_zero_always_rejected(self):
        self.assertFalse(self.make(0, 60).allow_submission("u"))

    def test_just_before_window_ends_still_blocked(self):
        limiter = self.make(1, 60)
        limiter.allow_submission("u")
        self.clock.advance(59.999)
        self.assertFalse(limiter.allow_submission("u"))

    def test_exactly_at_window_end_allowed(self):
        limiter = self.make(1, 60)
        limiter.allow_submission("u")
        self.clock.advance(60)
        self.assertTrue(limiter.allow_submission("u"))

    def test_just_after_window_end_allowed(self):
        limiter = self.make(1, 60)
        limiter.allow_submission("u")
        self.clock.advance(60.001)
        self.assertTrue(limiter.allow_submission("u"))

    def test_same_instant_submissions_count_separately(self):
        limiter = self.make(2, 60)
        self.assertEqual(self.fill(limiter, count=3), [True, True, False])

    def test_zero_second_window_never_blocks(self):
        limiter = self.make(1, 0)
        self.assertEqual(self.fill(limiter, count=4), [True] * 4)

    def test_tiny_window_expires_quickly(self):
        limiter = self.make(1, 0.5)
        limiter.allow_submission("u")
        self.clock.advance(0.5)
        self.assertTrue(limiter.allow_submission("u"))

    def test_large_limit_allows_many(self):
        limiter = self.make(1000, 60)
        self.assertTrue(all(self.fill(limiter, count=1000)))
        self.assertFalse(limiter.allow_submission("u"))

    def test_large_window_blocks_for_a_long_time(self):
        limiter = self.make(1, 86400)
        limiter.allow_submission("u")
        self.clock.advance(86399)
        self.assertFalse(limiter.allow_submission("u"))

    def test_oldest_expires_first_at_boundary(self):
        limiter = self.make(2, 10)
        limiter.allow_submission("u")
        self.clock.advance(5)
        limiter.allow_submission("u")
        self.clock.advance(5)
        self.assertTrue(limiter.allow_submission("u"))
        self.assertFalse(limiter.allow_submission("u"))


if __name__ == "__main__":
    unittest.main()
