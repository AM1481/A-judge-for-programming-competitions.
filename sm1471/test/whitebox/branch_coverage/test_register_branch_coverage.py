# White-box testing, technique: branch coverage
# Tool: unittest (coverage.py for coverage). Function under test: register_participant, register_team, view_registrations, load_registrations, save_registrations and main in register_team.py
# Each test states its input and expected result; run to see the actual result.

import os
from ...helper import RegBase, rt


class TestBranchCoverage(RegBase):
    def test_load_file_missing_true(self):
        self.assertEqual(rt.load_registrations(), [])

    def test_load_file_missing_false_and_try_ok(self):
        self.put([1])
        self.assertEqual(rt.load_registrations(), [1])

    def test_load_except_branch(self):
        with open(self.path, "w") as f:
            f.write("[")
        self.assertEqual(rt.load_registrations(), [])

    def test_participant_required_true(self):
        self.add_participant(contest="")
        self.assertFalse(os.path.exists(self.path))

    def test_participant_required_false_email_true(self):
        self.add_participant(email="nope")
        self.assertFalse(os.path.exists(self.path))

    def test_participant_email_false_duplicate_true(self):
        self.add_participant()
        self.add_participant()
        self.assertEqual(len(self.stored()), 1)

    def test_participant_duplicate_false_loop_runs(self):
        self.add_participant()
        self.add_participant(email="b@x.com")
        self.assertEqual(len(self.stored()), 2)

    def test_participant_empty_loop(self):
        self.add_participant()
        self.assertEqual(len(self.stored()), 1)

    def test_team_required_true(self):
        self.add_team(leader="")
        self.assertFalse(os.path.exists(self.path))

    def test_team_email_true(self):
        self.add_team(email="nope")
        self.assertFalse(os.path.exists(self.path))

    def test_team_duplicate_true(self):
        self.add_team()
        self.add_team()
        self.assertEqual(len(self.stored()), 1)

    def test_team_duplicate_false_loop_runs(self):
        self.add_team()
        self.add_team(team="T2")
        self.assertEqual(len(self.stored()), 2)

    def test_team_empty_loop(self):
        self.add_team()
        self.assertEqual(len(self.stored()), 1)

    def test_view_empty_true(self):
        self.assertIn("No registrations", self.run_with(rt.view_registrations, []))

    def test_view_empty_false_loop(self):
        self.add_team()
        self.assertIn("T1", self.run_with(rt.view_registrations, []))

    def test_main_choice_1(self):
        self.assertIn("Participant Registration", self.run_with(rt.main, ["1", "", "", "", "4"]))

    def test_main_choice_2(self):
        self.assertIn("Team Registration", self.run_with(rt.main, ["2", "", "", "", "", "4"]))

    def test_main_choice_3(self):
        self.assertIn("All Registrations", self.run_with(rt.main, ["3", "4"]))

    def test_main_choice_4(self):
        self.assertIn("Exiting", self.run_with(rt.main, ["4"]))

    def test_main_else_branch(self):
        self.assertIn("Invalid choice", self.run_with(rt.main, ["z", "4"]))
