# Black-box testing, technique: category partition
# Tool: unittest (coverage.py for coverage). Function under test: register_participant, register_team, view_registrations, load_registrations, save_registrations and main in register_team.py
# Each test states its input and expected result; run to see the actual result.

import json
from ...helper import RegBase, rt


class TestLoadSave(RegBase):
    def test_load_missing_file_gives_empty_list(self):
        self.assertEqual(rt.load_registrations(), [])

    def test_load_valid_file(self):
        self.put([{"id": 1}])
        self.assertEqual(rt.load_registrations(), [{"id": 1}])

    def test_load_corrupt_file_gives_empty_list(self):
        with open(self.path, "w") as f:
            f.write("{not json")
        self.assertEqual(rt.load_registrations(), [])

    def test_load_unreadable_file_gives_empty_list(self):
        import os
        os.mkdir(self.path)
        self.assertEqual(rt.load_registrations(), [])

    def test_save_then_load(self):
        rt.save_registrations([{"id": 1, "type": "team"}])
        self.assertEqual(rt.load_registrations(), [{"id": 1, "type": "team"}])

    def test_save_empty_list(self):
        rt.save_registrations([])
        self.assertEqual(self.stored(), [])


class TestRegisterParticipant(RegBase):
    def test_valid_participant_saved(self):
        out = self.add_participant()
        self.assertIn("Participant registered successfully!", out)
        self.assertEqual(self.stored(), [{"id": 1, "type": "participant", "name": "Ann", "email": "ann@x.com", "contest": "C1"}])

    def test_input_is_trimmed(self):
        self.add_participant("  Ann ", " ann@x.com ", " C1 ")
        self.assertEqual(self.stored()[0]["name"], "Ann")
        self.assertEqual(self.stored()[0]["email"], "ann@x.com")

    def test_blank_name_rejected(self):
        self.assertIn("All fields are required", self.add_participant(name=""))

    def test_blank_email_rejected(self):
        self.assertIn("All fields are required", self.add_participant(email=""))

    def test_blank_contest_rejected(self):
        self.assertIn("All fields are required", self.add_participant(contest="   "))

    def test_email_without_at_rejected(self):
        self.assertIn("Invalid email address", self.add_participant(email="ann.x.com"))

    def test_email_without_dot_after_at_rejected(self):
        self.assertIn("Invalid email address", self.add_participant(email="ann@xcom"))

    def test_rejected_input_saves_nothing(self):
        self.add_participant(email="bad")
        import os
        self.assertFalse(os.path.exists(self.path))

    def test_duplicate_rejected(self):
        self.add_participant()
        self.assertIn("already registered", self.add_participant())
        self.assertEqual(len(self.stored()), 1)

    def test_duplicate_ignores_case(self):
        self.add_participant()
        self.assertIn("already registered", self.add_participant(email="ANN@X.COM", contest="c1"))

    def test_same_email_other_contest_allowed(self):
        self.add_participant()
        self.add_participant(contest="C2")
        self.assertEqual(len(self.stored()), 2)

    def test_other_email_same_contest_allowed(self):
        self.add_participant()
        self.add_participant(email="zed@x.com")
        self.assertEqual(len(self.stored()), 2)

    def test_ids_increase(self):
        self.add_participant()
        self.add_participant(email="b@x.com")
        self.assertEqual([r["id"] for r in self.stored()], [1, 2])


class TestRegisterTeam(RegBase):
    def test_valid_team_saved(self):
        out = self.add_team()
        self.assertIn("Team registered successfully!", out)
        self.assertEqual(self.stored(), [{"id": 1, "type": "team", "team_name": "T1", "leader_name": "Bob", "email": "bob@x.com", "contest": "C1"}])

    def test_blank_team_name_rejected(self):
        self.assertIn("All fields are required", self.add_team(team=""))

    def test_blank_leader_rejected(self):
        self.assertIn("All fields are required", self.add_team(leader=" "))

    def test_blank_email_rejected(self):
        self.assertIn("All fields are required", self.add_team(email=""))

    def test_blank_contest_rejected(self):
        self.assertIn("All fields are required", self.add_team(contest=""))

    def test_invalid_email_rejected(self):
        self.assertIn("Invalid email address", self.add_team(email="bob"))

    def test_duplicate_team_rejected(self):
        self.add_team()
        self.assertIn("Team already registered", self.add_team())

    def test_duplicate_team_ignores_case(self):
        self.add_team()
        self.assertIn("Team already registered", self.add_team(team="t1", contest="c1"))

    def test_same_team_other_contest_allowed(self):
        self.add_team()
        self.add_team(contest="C2")
        self.assertEqual(len(self.stored()), 2)

    def test_participant_does_not_block_team(self):
        self.add_participant()
        self.add_team()
        self.assertEqual([r["type"] for r in self.stored()], ["participant", "team"])

    def test_team_does_not_block_participant(self):
        self.add_team()
        self.add_participant()
        self.assertEqual([r["type"] for r in self.stored()], ["team", "participant"])


class TestViewAndMenu(RegBase):
    def test_view_empty(self):
        self.assertIn("No registrations found.", self.run_with(rt.view_registrations, []))

    def test_view_lists_registrations(self):
        self.add_participant()
        out = self.run_with(rt.view_registrations, [])
        self.assertIn("ann@x.com", out)

    def test_menu_exit(self):
        self.assertIn("Exiting registration system.", self.run_with(rt.main, ["4"]))

    def test_menu_invalid_choice_then_exit(self):
        out = self.run_with(rt.main, ["9", "4"])
        self.assertIn("Invalid choice. Please try again.", out)

    def test_menu_register_participant(self):
        self.run_with(rt.main, ["1", "Ann", "ann@x.com", "C1", "4"])
        self.assertEqual(self.stored()[0]["type"], "participant")

    def test_menu_register_team(self):
        self.run_with(rt.main, ["2", "T1", "Bob", "bob@x.com", "C1", "4"])
        self.assertEqual(self.stored()[0]["type"], "team")

    def test_menu_view(self):
        self.assertIn("No registrations found.", self.run_with(rt.main, ["3", "4"]))

    def test_menu_choice_is_trimmed(self):
        self.assertIn("Exiting registration system.", self.run_with(rt.main, [" 4 "]))
