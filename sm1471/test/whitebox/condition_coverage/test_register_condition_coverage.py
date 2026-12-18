# White-box testing, technique: condition coverage
# Tool: unittest (coverage.py for coverage). Function under test: register_participant, register_team, view_registrations, load_registrations, save_registrations and main in register_team.py
# Each test states its input and expected result; run to see the actual result.

import os
from ...helper import RegBase, rt


class TestConditionCoverage(RegBase):
    def test_participant_name_blank_only(self):
        self.add_participant(name="")
        self.assertFalse(os.path.exists(self.path))

    def test_participant_email_blank_only(self):
        self.add_participant(email="")
        self.assertFalse(os.path.exists(self.path))

    def test_participant_contest_blank_only(self):
        self.add_participant(contest="")
        self.assertFalse(os.path.exists(self.path))

    def test_participant_no_field_blank(self):
        self.add_participant()
        self.assertTrue(os.path.exists(self.path))

    def test_participant_email_no_at_true(self):
        self.add_participant(email="a.b.c")
        self.assertFalse(os.path.exists(self.path))

    def test_participant_email_at_but_no_dot_true(self):
        self.add_participant(email="a@bc")
        self.assertFalse(os.path.exists(self.path))

    def test_participant_email_both_false(self):
        self.add_participant(email="a@b.c")
        self.assertTrue(os.path.exists(self.path))

    def test_participant_dup_type_false_short_circuits(self):
        self.add_team(email="ann@x.com", contest="C1")
        self.add_participant()
        self.assertEqual(len(self.stored()), 2)

    def test_participant_dup_email_false(self):
        self.add_participant()
        self.add_participant(email="other@x.com")
        self.assertEqual(len(self.stored()), 2)

    def test_participant_dup_contest_false(self):
        self.add_participant()
        self.add_participant(contest="C2")
        self.assertEqual(len(self.stored()), 2)

    def test_participant_dup_all_true(self):
        self.add_participant()
        self.add_participant()
        self.assertEqual(len(self.stored()), 1)

    def test_team_each_field_blank(self):
        for args in ({"team": ""}, {"leader": ""}, {"email": ""}, {"contest": ""}):
            self.add_team(**args)
        self.assertFalse(os.path.exists(self.path))

    def test_team_no_field_blank(self):
        self.add_team()
        self.assertTrue(os.path.exists(self.path))

    def test_team_email_no_at_true(self):
        self.add_team(email="a.b")
        self.assertFalse(os.path.exists(self.path))

    def test_team_email_at_but_no_dot_true(self):
        self.add_team(email="a@b")
        self.assertFalse(os.path.exists(self.path))

    def test_team_dup_type_false_short_circuits(self):
        self.add_participant()
        self.add_team(team="Ann")
        self.assertEqual(len(self.stored()), 2)

    def test_team_dup_name_false(self):
        self.add_team()
        self.add_team(team="T2")
        self.assertEqual(len(self.stored()), 2)

    def test_team_dup_contest_false(self):
        self.add_team()
        self.add_team(contest="C2")
        self.assertEqual(len(self.stored()), 2)

    def test_team_dup_all_true(self):
        self.add_team()
        self.add_team()
        self.assertEqual(len(self.stored()), 1)

    def test_load_os_error_condition(self):
        os.mkdir(self.path)
        self.assertEqual(rt.load_registrations(), [])

    def test_load_json_error_condition(self):
        with open(self.path, "w") as f:
            f.write("x")
        self.assertEqual(rt.load_registrations(), [])
