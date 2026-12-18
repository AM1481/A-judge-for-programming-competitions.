# Black-box testing, technique: category partition
# Tool: unittest (coverage.py for coverage). Function under test: allow_submission and __init__ in SubmissionRateLimiter (submission_rate_limiter.py)
# Each test states its input and expected result; run to see the actual result.

import threading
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


class TestCategoryPartition(LimiterCase):
    def test_defaults_are_5_per_60_seconds(self):
        limiter = SubmissionRateLimiter()
        self.assertEqual((limiter.max_submissions, limiter.time_window), (5, 60))

    def test_first_submission_allowed(self):
        self.assertTrue(self.make().allow_submission("a"))

    def test_up_to_limit_all_allowed(self):
        self.assertEqual(self.fill(self.make(), count=5), [True] * 5)

    def test_over_limit_rejected(self):
        limiter = self.make()
        self.fill(limiter)
        self.assertFalse(limiter.allow_submission("u"))

    def test_many_extra_attempts_all_rejected(self):
        limiter = self.make()
        self.fill(limiter)
        self.assertEqual([limiter.allow_submission("u") for _ in range(10)], [False] * 10)

    def test_users_are_independent(self):
        limiter = self.make()
        self.fill(limiter, "a")
        self.assertTrue(limiter.allow_submission("b"))

    def test_limit_applies_per_user(self):
        limiter = self.make(2, 60)
        self.assertEqual(self.fill(limiter, "a", 3), [True, True, False])
        self.assertEqual(self.fill(limiter, "b", 3), [True, True, False])

    def test_allowed_again_after_window(self):
        limiter = self.make()
        self.fill(limiter)
        self.clock.advance(61)
        self.assertTrue(limiter.allow_submission("u"))

    def test_still_blocked_inside_window(self):
        limiter = self.make()
        self.fill(limiter)
        self.clock.advance(30)
        self.assertFalse(limiter.allow_submission("u"))

    def test_rejected_attempts_do_not_extend_block(self):
        limiter = self.make(2, 60)
        self.fill(limiter, count=2)
        self.clock.advance(30)
        self.assertFalse(limiter.allow_submission("u"))
        self.clock.advance(31)
        self.assertTrue(limiter.allow_submission("u"))

    def test_sliding_window_frees_one_slot_at_a_time(self):
        limiter = self.make(2, 60)
        limiter.allow_submission("u")
        self.clock.advance(40)
        limiter.allow_submission("u")
        self.clock.advance(25)
        self.assertTrue(limiter.allow_submission("u"))
        self.assertFalse(limiter.allow_submission("u"))

    def test_custom_limit_of_3(self):
        self.assertEqual(self.fill(self.make(3, 10), count=4), [True, True, True, False])

    def test_custom_window_of_10_seconds(self):
        limiter = self.make(1, 10)
        limiter.allow_submission("u")
        self.clock.advance(11)
        self.assertTrue(limiter.allow_submission("u"))

    def test_integer_user_id(self):
        limiter = self.make(1, 60)
        self.assertTrue(limiter.allow_submission(42))
        self.assertFalse(limiter.allow_submission(42))

    def test_string_and_int_ids_are_different_users(self):
        limiter = self.make(1, 60)
        limiter.allow_submission(1)
        self.assertTrue(limiter.allow_submission("1"))

    def test_empty_string_user_id_is_a_user(self):
        limiter = self.make(1, 60)
        self.assertTrue(limiter.allow_submission(""))
        self.assertFalse(limiter.allow_submission(""))

    def test_expired_entries_are_removed(self):
        limiter = self.make()
        self.fill(limiter)
        self.clock.advance(100)
        limiter.allow_submission("u")
        self.assertEqual(len(limiter.submissions["u"]), 1)

    def test_threads_never_exceed_limit(self):
        limiter = SubmissionRateLimiter(5, 60)
        results = []
        def worker():
            results.append(limiter.allow_submission("shared"))
        threads = [threading.Thread(target=worker) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(results.count(True), 5)


if __name__ == "__main__":
    unittest.main()
