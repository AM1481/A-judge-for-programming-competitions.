# White-box testing, technique: statement coverage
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


class TestStatementCoverage(LimiterCase):
    def test_init_statements(self):
        limiter = SubmissionRateLimiter(3, 9)
        self.assertEqual((limiter.max_submissions, limiter.time_window), (3, 9))
        self.assertEqual(len(limiter.submissions), 0)

    def test_append_and_return_true_statements(self):
        limiter = self.make()
        self.assertTrue(limiter.allow_submission("u"))
        self.assertEqual(len(limiter.submissions["u"]), 1)

    def test_return_false_statement(self):
        limiter = self.make(1, 60)
        limiter.allow_submission("u")
        self.assertFalse(limiter.allow_submission("u"))

    def test_popleft_statement(self):
        limiter = self.make(1, 60)
        limiter.allow_submission("u")
        self.clock.advance(60)
        limiter.allow_submission("u")
        self.assertEqual(len(limiter.submissions["u"]), 1)

    def test_lock_is_released_after_call(self):
        limiter = self.make()
        limiter.allow_submission("u")
        self.assertTrue(limiter.lock.acquire(False))
        limiter.lock.release()

    def test_lock_is_released_after_rejection(self):
        limiter = self.make(1, 60)
        limiter.allow_submission("u")
        limiter.allow_submission("u")
        self.assertTrue(limiter.lock.acquire(False))
        limiter.lock.release()


if __name__ == "__main__":
    unittest.main()
