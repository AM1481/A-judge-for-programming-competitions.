# White-box testing, technique: symbolic execution and concolic testing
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


class TestSymbolicExecution(LimiterCase):
    def test_P1_no_history_allowed(self):
        self.assertTrue(self.make(3, 60).allow_submission("u"))

    def test_P2_history_fresh_count_below_limit_allowed(self):
        limiter = self.make(3, 60)
        limiter.allow_submission("u")
        self.clock.advance(5)
        self.assertTrue(limiter.allow_submission("u"))

    def test_P3_history_fresh_count_at_limit_rejected(self):
        limiter = self.make(2, 60)
        self.fill(limiter, count=2)
        self.clock.advance(5)
        self.assertFalse(limiter.allow_submission("u"))

    def test_P4_history_expired_then_allowed(self):
        limiter = self.make(2, 60)
        self.fill(limiter, count=2)
        self.clock.advance(60)
        self.assertTrue(limiter.allow_submission("u"))

    def test_P5_partly_expired_count_below_limit_allowed(self):
        limiter = self.make(2, 60)
        limiter.allow_submission("u")
        self.clock.advance(40)
        limiter.allow_submission("u")
        self.clock.advance(25)
        self.assertTrue(limiter.allow_submission("u"))

    def test_P6_partly_expired_count_at_limit_rejected(self):
        limiter = self.make(2, 60)
        limiter.allow_submission("u")
        self.clock.advance(40)
        limiter.allow_submission("u")
        self.clock.advance(10)
        self.assertFalse(limiter.allow_submission("u"))

    def test_concolic_run1_first_call(self):
        self.assertTrue(self.make(2, 10).allow_submission("u"))

    def test_concolic_negate_not_empty_gives_second_call(self):
        limiter = self.make(2, 10)
        limiter.allow_submission("u")
        self.assertTrue(limiter.allow_submission("u"))

    def test_concolic_negate_len_below_limit_gives_third_call_rejected(self):
        limiter = self.make(2, 10)
        self.fill(limiter, count=2)
        self.assertFalse(limiter.allow_submission("u"))

    def test_concolic_negate_not_expired_gives_wait_of_window(self):
        limiter = self.make(2, 10)
        self.fill(limiter, count=2)
        self.clock.advance(10)
        self.assertTrue(limiter.allow_submission("u"))


if __name__ == "__main__":
    unittest.main()
