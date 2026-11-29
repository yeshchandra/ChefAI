"""All database work (SQLite) is in this file."""
import json
import sqlite3

DB_NAME = "chefai.db"


def connect():
    con = sqlite3.connect(DB_NAME)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def run(sql, values=(), one=False):
    """Run one query, save changes, close the connection."""
    con = connect()
    with con:
        cur = con.execute(sql, values)
        result = cur.fetchone() if one else cur.fetchall()
    con.close()
    return result


def init_db():
    run("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL)""")
    run("""CREATE TABLE IF NOT EXISTS recipes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL REFERENCES users(id),
        title TEXT NOT NULL,
        data TEXT NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")


def save_recipe(user_id, recipe):
    run("INSERT INTO recipes (user_id, title, data) VALUES (?, ?, ?)",
        (user_id, recipe["title"], json.dumps(recipe)))
