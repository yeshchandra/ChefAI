"""Run:  python test_app.py   (uses a temporary database, no internet needed)"""
import os
import re
import tempfile

import database

database.DB_NAME = os.path.join(tempfile.mkdtemp(), "test.db")
from app import app  # noqa: E402

os.environ.pop("GEMINI_API_KEY", None)


def token(c, url):
    return re.search(r'name="csrf" value="(\w+)"', c.get(url).get_data(as_text=True)).group(1)


def post(c, url, page, **data):
    return c.post(url, data={"csrf": token(c, page), **data}, follow_redirects=True).get_data(as_text=True)


def signup_login(c, name):
    post(c, "/register", "/register", username=name, password="secret123")
    return post(c, "/login", "/login", username=name, password="secret123")


a, b = app.test_client(), app.test_client()
assert a.get("/").status_code == 302                       # login required
assert "kitchen" in signup_login(a, "usera")
assert "already taken" in post(a, "/register", "/register", username="usera", password="secret123")
row = database.run("SELECT * FROM users", one=True)
assert row["password_hash"] != "secret123"                 # password is hashed
assert "at least one" in post(a, "/", "/", ingredients="  ")
assert "Demo Sample" in post(a, "/", "/", ingredients="poha, onion")
assert "Recipe saved" in post(a, "/save", "/")
rid = database.run("SELECT id FROM recipes", one=True)["id"]
signup_login(b, "userb")
assert "Demo Sample" not in b.get("/saved").get_data(as_text=True)
post(b, f"/delete/{rid}", "/")
assert database.run("SELECT * FROM recipes")               # B cannot delete A's recipe
post(a, f"/delete/{rid}", "/")
assert not database.run("SELECT * FROM recipes")
assert a.post("/save").status_code == 400                  # CSRF check
print("All tests passed")
