# Black-box testing, technique: boundary value analysis
# Tool: unittest (coverage.py for coverage). Function under test: calculate_score and rejudge_submission in rejudge.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.rejudge import calculate_score, rejudge_submission, VERDICTS, PENALTY_PER_WRONG


def sub(sid, team, problem, minute, verdict):
    return {"id": sid, "team": team, "problem": problem, "minute": minute, "verdict": verdict}


class TestBoundaryValue(unittest.TestCase):
    def test_accepted_at_minute_0(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 0, "Accepted")]), {"solved": 1, "penalty": 0})

    def test_accepted_at_minute_1(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 1, "Accepted")])["penalty"], 1)

    def test_zero_wrong_before_accept(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 5, "Accepted")])["penalty"], 5)

    def test_one_wrong_before_accept(self):
        s = [sub(1, "t", "A", 1, "Wrong Answer"), sub(2, "t", "A", 5, "Accepted")]
        self.assertEqual(calculate_score(s)["penalty"], 5 + PENALTY_PER_WRONG)

    def test_two_wrong_before_accept(self):
        s = [sub(1, "t", "A", 1, "Wrong Answer"), sub(2, "t", "A", 2, "Wrong Answer"), sub(3, "t", "A", 5, "Accepted")]
        self.assertEqual(calculate_score(s)["penalty"], 5 + 2 * PENALTY_PER_WRONG)

    def test_ten_wrong_before_accept(self):
        s = [sub(i, "t", "A", i, "Wrong Answer") for i in range(1, 11)] + [sub(11, "t", "A", 20, "Accepted")]
        self.assertEqual(calculate_score(s)["penalty"], 20 + 10 * PENALTY_PER_WRONG)

    def test_same_minute_accepted_first(self):
        s = [sub(1, "t", "A", 5, "Accepted"), sub(2, "t", "A", 5, "Wrong Answer")]
        self.assertEqual(calculate_score(s)["penalty"], 5)

    def test_same_minute_wrong_first(self):
        s = [sub(1, "t", "A", 5, "Wrong Answer"), sub(2, "t", "A", 5, "Accepted")]
        self.assertEqual(calculate_score(s)["penalty"], 25)

    def test_single_submission_list(self):
        r = rejudge_submission([sub(1, "t", "A", 5, "Wrong Answer")], 1, "Accepted")
        self.assertTrue(r[0])
        self.assertEqual(r[1]["after"], {"solved": 1, "penalty": 5})

    def test_first_submission_in_list(self):
        s = [sub(1, "t", "A", 5, "Wrong Answer"), sub(2, "t", "B", 6, "Wrong Answer")]
        self.assertEqual(rejudge_submission(s, 1, "Accepted")[1]["submissions"][0]["verdict"], "Accepted")

    def test_last_submission_in_list(self):
        s = [sub(1, "t", "A", 5, "Wrong Answer"), sub(2, "t", "B", 6, "Wrong Answer")]
        self.assertEqual(rejudge_submission(s, 2, "Accepted")[1]["submissions"][1]["verdict"], "Accepted")

    def test_submission_id_zero(self):
        self.assertTrue(rejudge_submission([sub(0, "t", "A", 5, "Wrong Answer")], 0, "Accepted")[0])

    def test_string_submission_id(self):
        self.assertTrue(rejudge_submission([sub("x1", "t", "A", 5, "Wrong Answer")], "x1", "Accepted")[0])

    def test_id_type_must_match(self):
        self.assertEqual(rejudge_submission([sub(1, "t", "A", 5, "Wrong Answer")], "1", "Accepted")[1], "Submission not found")

    def test_duplicate_ids_all_get_the_new_verdict(self):
        s = [sub(1, "t", "A", 5, "Wrong Answer"), sub(1, "t", "B", 6, "Wrong Answer")]
        r = rejudge_submission(s, 1, "Accepted")[1]
        self.assertEqual([x["verdict"] for x in r["submissions"]], ["Accepted", "Accepted"])

    def test_every_verdict_is_accepted_as_new_verdict(self):
        for verdict in VERDICTS:
            start = "Wrong Answer" if verdict != "Wrong Answer" else "Accepted"
            self.assertTrue(rejudge_submission([sub(1, "t", "A", 5, start)], 1, verdict)[0], verdict)

    def test_verdict_lowercase_rejected(self):
        self.assertEqual(rejudge_submission([sub(1, "t", "A", 5, "Wrong Answer")], 1, "accepted")[1], "Invalid verdict")

    def test_verdict_with_trailing_space_rejected(self):
        self.assertEqual(rejudge_submission([sub(1, "t", "A", 5, "Wrong Answer")], 1, "Accepted ")[1], "Invalid verdict")

    def test_empty_verdict_rejected(self):
        self.assertEqual(rejudge_submission([sub(1, "t", "A", 5, "Wrong Answer")], 1, "")[1], "Invalid verdict")

    def test_each_missing_key_is_invalid(self):
        for key in ("id", "team", "problem", "minute", "verdict"):
            bad = sub(1, "t", "A", 5, "Wrong Answer")
            del bad[key]
            self.assertEqual(rejudge_submission([bad], 1, "Accepted")[1], "Invalid submission", key)

    def test_one_bad_submission_among_good_ones(self):
        s = [sub(1, "t", "A", 5, "Wrong Answer"), {"id": 2}]
        self.assertEqual(rejudge_submission(s, 1, "Accepted")[1], "Invalid submission")

    def test_float_minute(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 2.5, "Accepted")])["penalty"], 2.5)


if __name__ == "__main__":
    unittest.main()
