# White-box testing, technique: symbolic execution and concolic testing
# Tool: unittest (coverage.py for coverage). Function under test: register_participant, register_team, view_registrations, load_registrations, save_registrations and main in register_team.py
# Each test states its input and expected result; run to see the actual result.

import os
from ...helper import RegBase, rt


class TestSymbolicExecution(RegBase):
    def test_L1_file_missing(self):
        self.assertEqual(rt.load_registrations(), [])

    def test_L2_file_valid(self):
        self.put([{"id": 1}])
        self.assertEqual(rt.load_registrations(), [{"id": 1}])

    def test_L3_file_invalid(self):
        with open(self.path, "w") as f:
            f.write("{")
        self.assertEqual(rt.load_registrations(), [])

    def test_P1_participant_blank_field(self):
        self.assertIn("All fields", self.add_participant(name=""))

    def test_P2_participant_bad_email(self):
        self.assertIn("Invalid email", self.add_participant(email="a@b"))

    def test_P3_participant_duplicate(self):
        self.add_participant()
        self.assertIn("already registered", self.add_participant())

    def test_P4_participant_success(self):
        self.assertIn("successfully", self.add_participant())
        self.assertEqual(self.stored()[0]["id"], 1)

    def test_T1_team_blank_field(self):
        self.assertIn("All fields", self.add_team(team=""))

    def test_T2_team_bad_email(self):
        self.assertIn("Invalid email", self.add_team(email="b@c"))

    def test_T3_team_duplicate(self):
        self.add_team()
        self.assertIn("already registered", self.add_team())

    def test_T4_team_success(self):
        self.assertIn("successfully", self.add_team())
        self.assertEqual(self.stored()[0]["id"], 1)

    def test_V1_view_empty(self):
        self.assertIn("No registrations", self.run_with(rt.view_registrations, []))

    def test_V2_view_not_empty(self):
        self.add_team()
        self.assertIn("T1", self.run_with(rt.view_registrations, []))

    def test_M1_to_M5_menu_paths(self):
        for choice, text in (("1", "Participant Registration"), ("2", "Team Registration"), ("3", "All Registrations")):
            fields = {"1": ["", "", ""], "2": ["", "", "", ""], "3": []}[choice]
            self.assertIn(text, self.run_with(rt.main, [choice] + fields + ["4"]))
        self.assertIn("Invalid choice", self.run_with(rt.main, ["q", "4"]))
        self.assertIn("Exiting", self.run_with(rt.main, ["4"]))

    def test_concolic_run1_success_then_negate_each_condition(self):
        self.add_participant("Ann", "ann@x.com", "C1")
        self.add_participant("", "ann@x.com", "C1")
        self.add_participant("Ann", "ann.x.com", "C1")
        self.add_participant("Ann", "ann@xcom", "C1")
        self.add_participant("Ann", "ann@x.com", "C1")
        self.assertEqual(len(self.stored()), 1)
        self.assertTrue(os.path.exists(self.path))
