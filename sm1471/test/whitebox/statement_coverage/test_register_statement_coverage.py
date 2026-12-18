# White-box testing, technique: statement coverage
# Tool: unittest (coverage.py for coverage). Function under test: register_participant, register_team, view_registrations, load_registrations, save_registrations and main in register_team.py
# Each test states its input and expected result; run to see the actual result.

import os
from ...helper import RegBase, rt


class TestStatementCoverage(RegBase):
    def test_load_no_file_statement(self):
        self.assertEqual(rt.load_registrations(), [])

    def test_load_corrupt_statement(self):
        with open(self.path, "w") as f:
            f.write("oops")
        self.assertEqual(rt.load_registrations(), [])

    def test_load_valid_and_save_statements(self):
        rt.save_registrations([{"id": 1}])
        self.assertEqual(rt.load_registrations(), [{"id": 1}])

    def test_participant_required_statement(self):
        self.assertIn("All fields", self.add_participant(name=""))

    def test_participant_email_statement(self):
        self.assertIn("Invalid email", self.add_participant(email="x"))

    def test_participant_duplicate_statement(self):
        self.add_participant()
        self.assertIn("already registered", self.add_participant())

    def test_participant_success_statement(self):
        self.assertIn("successfully", self.add_participant())

    def test_team_required_statement(self):
        self.assertIn("All fields", self.add_team(team=""))

    def test_team_email_statement(self):
        self.assertIn("Invalid email", self.add_team(email="x"))

    def test_team_duplicate_statement(self):
        self.add_team()
        self.assertIn("already registered", self.add_team())

    def test_team_success_statement(self):
        self.assertIn("successfully", self.add_team())

    def test_view_empty_statement(self):
        self.assertIn("No registrations", self.run_with(rt.view_registrations, []))

    def test_view_list_statement(self):
        self.add_team()
        self.assertIn("bob@x.com", self.run_with(rt.view_registrations, []))

    def test_main_all_choices_statements(self):
        out = self.run_with(rt.main, ["1", "A", "a@b.c", "C", "2", "T", "L", "l@b.c", "C", "3", "9", "4"])
        self.assertIn("Invalid choice", out)
        self.assertIn("Exiting", out)
        self.assertTrue(os.path.exists(self.path))
