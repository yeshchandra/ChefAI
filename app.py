"""ChefAI - main Flask application (all routes)."""
import json
import os
import secrets
import sqlite3
from functools import wraps

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import database as db
from ai_chef import generate_recipe

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)
db.init_db()


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def check_csrf():
    """Every form must send back the secret token we gave it."""
    if request.method == "POST" and request.form.get("csrf") != session.get("csrf", ""):
        abort(400)


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if len(username) < 3 or len(password) < 6:
            flash("Username needs 3+ and password 6+ characters.")
        else:
            try:
                db.run("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                       (username, generate_password_hash(password)))
                flash("Account created. Please log in.")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("This username is already taken.")
    return render_template("auth.html", mode="register")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = db.run("SELECT * FROM users WHERE username = ?",
                      (request.form.get("username", "").strip(),), one=True)
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("home"))
        flash("Wrong username or password.")
    return render_template("auth.html", mode="login")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/", methods=["GET", "POST"])
@login_required
def home():
    recipe, is_demo = None, False
    if request.method == "POST":
        ingredients = request.form.get("ingredients", "").strip()[:500]
        if not ingredients:
            flash("Please enter at least one ingredient.")
        else:
            try:
                recipe, is_demo = generate_recipe(
                    ingredients,
                    request.form.get("diet", "Vegetarian"),
                    request.form.get("cuisine", "Indian"),
                    request.form.get("max_time", "30"))
                session["last_recipe"] = recipe
            except Exception:
                app.logger.exception("Recipe generation failed")
                flash("Could not generate a recipe right now. Please try again.")
    return render_template("home.html", recipe=recipe, is_demo=is_demo)


@app.route("/save", methods=["POST"])
@login_required
def save():
    recipe = session.pop("last_recipe", None)
    if recipe:
        db.save_recipe(session["user_id"], recipe)
        flash("Recipe saved.")
    return redirect(url_for("saved"))


@app.route("/saved")
@login_required
def saved():
    rows = db.run("SELECT * FROM recipes WHERE user_id = ? ORDER BY id DESC",
                  (session["user_id"],))
    recipes = [{"id": r["id"], **json.loads(r["data"])} for r in rows]
    return render_template("saved.html", recipes=recipes)


@app.route("/delete/<int:recipe_id>", methods=["POST"])
@login_required
def delete(recipe_id):
    # user_id check: a user can delete only their own recipe
    db.run("DELETE FROM recipes WHERE id = ? AND user_id = ?",
           (recipe_id, session["user_id"]))
    return redirect(url_for("saved"))


if __name__ == "__main__":
    app.run(debug=False)
