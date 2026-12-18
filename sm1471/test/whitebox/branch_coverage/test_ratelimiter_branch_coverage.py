# White-box testing, technique: branch coverage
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


class TestBranchCoverage(LimiterCase):
    def test_while_not_entered_empty_deque(self):
        self.assertTrue(self.make().allow_submission("new"))

    def test_while_not_entered_entry_still_fresh(self):
        limiter = self.make(5, 60)
        limiter.allow_submission("u")
        self.clock.advance(10)
        limiter.allow_submission("u")
        self.assertEqual(len(limiter.submissions["u"]), 2)

    def test_while_entered_once(self):
        limiter = self.make(5, 60)
        limiter.allow_submission("u")
        self.clock.advance(61)
        limiter.allow_submission("u")
        self.assertEqual(len(limiter.submissions["u"]), 1)

    def test_while_entered_several_times(self):
        limiter = self.make(5, 60)
        self.fill(limiter, count=4)
        self.clock.advance(100)
        limiter.allow_submission("u")
        self.assertEqual(len(limiter.submissions["u"]), 1)

    def test_while_stops_at_first_fresh_entry(self):
        limiter = self.make(5, 60)
        limiter.allow_submission("u")
        self.clock.advance(50)
        limiter.allow_submission("u")
        self.clock.advance(20)
        limiter.allow_submission("u")
        self.assertEqual(len(limiter.submissions["u"]), 2)

    def test_if_limit_true(self):
        limiter = self.make(2, 60)
        self.fill(limiter, count=2)
        self.assertFalse(limiter.allow_submission("u"))

    def test_if_limit_false(self):
        limiter = self.make(2, 60)
        self.assertTrue(limiter.allow_submission("u"))

    def test_rejection_does_not_append(self):
        limiter = self.make(1, 60)
        limiter.allow_submission("u")
        limiter.allow_submission("u")
        self.assertEqual(len(limiter.submissions["u"]), 1)

    def test_new_user_creates_empty_deque(self):
        limiter = self.make()
        limiter.allow_submission("fresh")
        self.assertIn("fresh", limiter.submissions)


if __name__ == "__main__":
    unittest.main()
