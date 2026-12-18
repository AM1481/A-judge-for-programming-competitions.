# Black-box testing, technique: random testing
# Tool: unittest (coverage.py for coverage). Functions under test: register, login, logout, home, User in app.py
# Each test states its input and expected result; run to see the actual result.

import random
import string
import unittest

from mak80.test.helper import AppTestCase, unique

SEED = 2026
ROUNDS = 30


def random_password(rng, length):
    chars = string.ascii_letters + string.digits + "!@#$%"
    return "".join(rng.choice(chars) for _ in range(length))


class RandomRegisterLoginTests(AppTestCase):
    def test_random_passwords_follow_length_rule(self):
        rng = random.Random(SEED)
        for _ in range(ROUNDS):
            name = unique()
            length = rng.randint(1, 20)
            password = random_password(rng, length)
            self.register(name, password=password)
            if length >= 8:
                self.assertEqual(self.user_count(name), 1, f"length {length}")
                self.client.get("/logout")
                resp = self.login(name, password=password)
                self.assertIn(b"Welcome", resp.data, f"length {length}")
                self.client.get("/logout")
            else:
                self.assertEqual(self.user_count(name), 0, f"length {length}")

    def test_random_wrong_passwords_never_log_in(self):
        rng = random.Random(SEED + 1)
        name = unique()
        self.register(name)
        for _ in range(ROUNDS):
            guess = random_password(rng, rng.randint(1, 20))
            if guess == "goodpass1":
                continue
            resp = self.login(name, password=guess)
            self.assertIn(b"Wrong username or password", resp.data)


if __name__ == "__main__":
    unittest.main()
