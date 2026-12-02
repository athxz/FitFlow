import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402


class AppTestCase(unittest.TestCase):
    seed = True
    csrf = False

    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.app = create_app({"DATABASE_URL": "sqlite:///" + self.path, "AUTO_SEED": self.seed,
                               "CSRF_ENABLED": self.csrf, "TESTING": True, "SECRET_KEY": "teste"})
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()

    def tearDown(self):
        self.ctx.pop()
        os.remove(self.path)

    def login(self, email, senha, client=None):
        return (client or self.client).post("/login", data={"email": email, "senha": senha}, follow_redirects=True)
