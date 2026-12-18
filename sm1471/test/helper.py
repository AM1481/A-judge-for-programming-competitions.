import importlib
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

rt = importlib.import_module(__name__.split(".")[0] + ".register_team")


class RegBase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "registrations.json")
        patcher = mock.patch.object(rt, "FILE_NAME", self.path)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_with(self, func, inputs):
        out = io.StringIO()
        with mock.patch("builtins.input", side_effect=inputs), redirect_stdout(out):
            func()
        return out.getvalue()

    def stored(self):
        with open(self.path) as f:
            return json.load(f)

    def put(self, data):
        with open(self.path, "w") as f:
            json.dump(data, f)

    def add_participant(self, name="Ann", email="ann@x.com", contest="C1"):
        return self.run_with(rt.register_participant, [name, email, contest])

    def add_team(self, team="T1", leader="Bob", email="bob@x.com", contest="C1"):
        return self.run_with(rt.register_team, [team, leader, email, contest])
