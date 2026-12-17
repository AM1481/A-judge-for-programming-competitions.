# Black-box testing, technique: boundary value analysis
# Tool: unittest (coverage.py for coverage). Function under test: register_participant, register_team, view_registrations, load_registrations, save_registrations and main in register_team.py
# Each test states its input and expected result; run to see the actual result.

from ...helper import RegBase, rt


class TestBoundaryValue(RegBase):
    def test_first_id_is_1(self):
        self.add_participant()
        self.assertEqual(self.stored()[0]["id"], 1)

    def test_second_id_is_2(self):
        self.add_participant()
        self.add_team()
        self.assertEqual(self.stored()[1]["id"], 2)

    def test_one_character_name_accepted(self):
        self.add_participant(name="A")
        self.assertEqual(len(self.stored()), 1)

    def test_empty_name_rejected(self):
        self.add_participant(name="")
        self.assertFalse(self.stored_exists())

    def test_one_space_name_rejected(self):
        self.add_participant(name=" ")
        self.assertFalse(self.stored_exists())

    def test_email_minimum_valid_form(self):
        self.add_participant(email="a@b.c")
        self.assertEqual(len(self.stored()), 1)

    def test_email_missing_last_dot_rejected(self):
        self.add_participant(email="a@b")
        self.assertFalse(self.stored_exists())

    def test_email_dot_only_before_at_rejected(self):
        self.add_participant(email="a.b@c")
        self.assertFalse(self.stored_exists())

    def test_email_no_at_rejected(self):
        self.add_participant(email="ab.c")
        self.assertFalse(self.stored_exists())

    def test_team_email_minimum_valid_form(self):
        self.add_team(email="a@b.c")
        self.assertEqual(len(self.stored()), 1)

    def test_team_email_missing_last_dot_rejected(self):
        self.add_team(email="a@b")
        self.assertFalse(self.stored_exists())

    def test_duplicate_after_trimming_spaces(self):
        self.add_participant()
        self.add_participant(email=" ann@x.com ", contest=" C1 ")
        self.assertEqual(len(self.stored()), 1)

    def test_duplicate_different_only_by_case(self):
        self.add_participant()
        self.add_participant(email="Ann@X.com")
        self.assertEqual(len(self.stored()), 1)

    def test_not_duplicate_with_one_extra_character(self):
        self.add_participant()
        self.add_participant(email="ann@x.comm")
        self.assertEqual(len(self.stored()), 2)

    def test_menu_choice_0_invalid(self):
        self.assertIn("Invalid choice", self.run_with(rt.main, ["0", "4"]))

    def test_menu_choice_1_valid(self):
        self.assertIn("Participant Registration", self.run_with(rt.main, ["1", "", "", "", "4"]))

    def test_menu_choice_4_valid(self):
        self.assertIn("Exiting", self.run_with(rt.main, ["4"]))

    def test_menu_choice_5_invalid(self):
        self.assertIn("Invalid choice", self.run_with(rt.main, ["5", "4"]))

    def test_menu_empty_choice_invalid(self):
        self.assertIn("Invalid choice", self.run_with(rt.main, ["", "4"]))

    def stored_exists(self):
        import os
        return os.path.exists(self.path)

    def stored(self):
        import json
        with open(self.path) as f:
            return json.load(f)
