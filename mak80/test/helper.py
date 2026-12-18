import unittest
import uuid

from app import app, db, User

PASSWORD = "goodpass1"


def unique(prefix="t_"):
    return prefix + uuid.uuid4().hex[:10]


def make_email(name):
    return name + "@example.com"


class AppTestCase(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()
        self._clean()

    def tearDown(self):
        self._clean()

    @staticmethod
    def _clean():
        with app.app_context():
            for user in User.query.filter(User.username.like("t\\_%", escape="\\")).all():
                db.session.delete(user)
            db.session.commit()

    def register(self, username, email=None, password=PASSWORD, follow=True):
        email = email if email is not None else make_email(username)
        return self.client.post(
            "/register",
            data={"username": username, "email": email, "password": password},
            follow_redirects=follow,
        )

    def login(self, username, password=PASSWORD, follow=True):
        return self.client.post(
            "/login",
            data={"username": username, "password": password},
            follow_redirects=follow,
        )

    def user_count(self, username):
        with app.app_context():
            return User.query.filter_by(username=username).count()
