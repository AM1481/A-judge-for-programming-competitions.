# Black-box testing, technique: random testing
# Tool: unittest (coverage.py for coverage). Function under test: register_participant, register_team, view_registrations, load_registrations, save_registrations and main in register_team.py
# Each test states its input and expected result; run to see the actual result.

import random
import string
from ...helper import RegBase, rt


def word(rng):
    return "".join(rng.choice(string.ascii_letters) for _ in range(rng.randint(1, 8)))


class TestRandom(RegBase):
    def test_many_unique_participants_saved_in_order(self):
        rng = random.Random(10)
        for i in range(40):
            self.add_participant(word(rng), "u%d@x.com" % i, "C1")
        data = self.stored()
        self.assertEqual([r["id"] for r in data], list(range(1, 41)))

    def test_random_blank_field_always_rejected(self):
        import os
        rng = random.Random(11)
        for _ in range(60):
            values = [word(rng), "a@b.c", word(rng)]
            values[rng.randrange(3)] = " " * rng.randint(0, 3)
            self.run_with(rt.register_participant, values)
        self.assertFalse(os.path.exists(self.path))

    def test_random_case_variants_are_duplicates(self):
        rng = random.Random(12)
        self.add_participant("Ann", "ann@x.com", "Contest")
        for _ in range(40):
            email = "".join(rng.choice([c.upper(), c.lower()]) for c in "ann@x.com")
            contest = "".join(rng.choice([c.upper(), c.lower()]) for c in "Contest")
            self.add_participant("Other", email, contest)
        self.assertEqual(len(self.stored()), 1)

    def test_random_emails_without_at_rejected(self):
        import os
        rng = random.Random(13)
        for _ in range(40):
            self.add_participant("Ann", word(rng) + "." + word(rng), "C1")
        self.assertFalse(os.path.exists(self.path))

    def test_random_valid_emails_accepted(self):
        rng = random.Random(14)
        for i in range(30):
            self.add_team("T%d" % i, word(rng), "%s@%s.%s" % (word(rng), word(rng), word(rng)), "C1")
        self.assertEqual(len(self.stored()), 30)

    def test_save_load_round_trip(self):
        rng = random.Random(15)
        for _ in range(40):
            data = [{"id": i, "type": "team", "team_name": word(rng)} for i in range(rng.randint(0, 10))]
            rt.save_registrations(data)
            self.assertEqual(rt.load_registrations(), data)

    def test_random_menu_garbage_never_crashes(self):
        rng = random.Random(16)
        choices = [word(rng) for _ in range(30)] + ["4"]
        out = self.run_with(rt.main, choices)
        self.assertIn("Exiting registration system.", out)
