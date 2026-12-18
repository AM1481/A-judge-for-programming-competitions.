# White-box testing, technique: condition coverage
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


class TestConditionCoverage(LimiterCase):
    def test_while_first_condition_false_deque_empty(self):
        limiter = self.make(5, 60)
        self.assertTrue(limiter.allow_submission("empty"))
        self.assertEqual(len(limiter.submissions["empty"]), 1)

    def test_while_first_true_second_false_not_expired(self):
        limiter = self.make(5, 60)
        limiter.allow_submission("u")
        self.clock.advance(59)
        limiter.allow_submission("u")
        self.assertEqual(len(limiter.submissions["u"]), 2)

    def test_while_first_true_second_true_expired(self):
        limiter = self.make(5, 60)
        limiter.allow_submission("u")
        self.clock.advance(60)
        limiter.allow_submission("u")
        self.assertEqual(len(limiter.submissions["u"]), 1)

    def test_while_loop_ends_because_deque_becomes_empty(self):
        limiter = self.make(5, 60)
        self.fill(limiter, count=3)
        self.clock.advance(90)
        limiter.allow_submission("u")
        self.assertEqual(len(limiter.submissions["u"]), 1)

    def test_limit_condition_len_below(self):
        limiter = self.make(3, 60)
        self.fill(limiter, count=2)
        self.assertTrue(limiter.allow_submission("u"))

    def test_limit_condition_len_equal(self):
        limiter = self.make(3, 60)
        self.fill(limiter, count=3)
        self.assertFalse(limiter.allow_submission("u"))

    def test_limit_condition_zero_limit(self):
        self.assertFalse(self.make(0, 60).allow_submission("u"))

    def test_expiry_difference_below_window(self):
        limiter = self.make(1, 60)
        limiter.allow_submission("u")
        self.clock.advance(59.9)
        self.assertFalse(limiter.allow_submission("u"))

    def test_expiry_difference_equal_window(self):
        limiter = self.make(1, 60)
        limiter.allow_submission("u")
        self.clock.advance(60)
        self.assertTrue(limiter.allow_submission("u"))

    def test_expiry_difference_above_window(self):
        limiter = self.make(1, 60)
        limiter.allow_submission("u")
        self.clock.advance(60.1)
        self.assertTrue(limiter.allow_submission("u"))


if __name__ == "__main__":
    unittest.main()
