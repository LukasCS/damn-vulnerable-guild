"""Shared pieces: the database, the page layout and seed data.

Nothing in this file is one of the deliberate holes. The holes live in
vulnerable.py, and fixed.py has the same routes with each hole closed.
"""
import hashlib
import os
import sqlite3

from flask import g
from markupsafe import escape
from werkzeug.security import generate_password_hash

SEED_USERS = [
    # name, password, gold, is_admin
    ("guildmaster", "dragon", 9000, 1),
    ("mira", "sunflower", 420, 0),
    ("tobi", "hunter2", 75, 0),
]

SEED_ITEMS = [
    ("guildmaster", "Crown of the Founders"),
    ("guildmaster", "Vault key"),
    ("mira", "Bent spoon of luck"),
    ("tobi", "Wooden sword"),
]


def data_dir(app):
    return app.config["DATA_DIR"]


def get_db(app):
    if "db" not in g:
        g.db = sqlite3.connect(os.path.join(data_dir(app), "guild.db"))
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_data(path, weak_hashes):
    """Create the database and the screenshots folder in path."""
    os.makedirs(os.path.join(path, "screenshots"), exist_ok=True)
    with open(os.path.join(path, "screenshots", "raid-night.txt"), "w") as f:
        f.write("Screenshot placeholder: the guild beat the lich at 23:41.\n")
    db_path = os.path.join(path, "guild.db")
    if os.path.exists(db_path):
        os.remove(db_path)
    db = sqlite3.connect(db_path)
    db.executescript(
        """
        CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT UNIQUE,
                            password_hash TEXT, gold INTEGER, is_admin INTEGER);
        CREATE TABLE posts (id INTEGER PRIMARY KEY, author TEXT, body TEXT);
        CREATE TABLE items (id INTEGER PRIMARY KEY, owner_id INTEGER, name TEXT);
        """
    )
    for name, password, gold, admin in SEED_USERS:
        if weak_hashes:
            # The vulnerable build stores the same weak hash that its login checks.
            pw = hashlib.md5(password.encode()).hexdigest()  # HOLE: dvg-weak-password-hash
        else:
            pw = generate_password_hash(password)
        db.execute(
            "INSERT INTO users (name, password_hash, gold, is_admin) VALUES (?, ?, ?, ?)",
            (name, pw, gold, admin),
        )
    for owner, item in SEED_ITEMS:
        (uid,) = db.execute("SELECT id FROM users WHERE name = ?", (owner,)).fetchone()
        db.execute("INSERT INTO items (owner_id, name) VALUES (?, ?)", (uid, item))
    db.execute(
        "INSERT INTO posts (author, body) VALUES (?, ?)",
        ("mira", "Raid on Thursday, bring potions."),
    )
    db.commit()
    db.close()


def page(title, body_html, mode):
    """Wrap trusted HTML in the site layout. The title is escaped here."""
    banner = (
        "VULNERABLE BUILD: run it only on your own machine"
        if mode == "vulnerable"
        else "FIXED BUILD"
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{escape(title)} - Damn Vulnerable Guild</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem;background:#16131f;color:#eee}}
a{{color:#f4c95d}} .banner{{background:#7a1f2b;padding:.4rem .8rem;border-radius:4px}}
.fixed{{background:#1f5e3a}} input,textarea{{background:#2a2537;color:#eee;border:1px solid #555}}
</style></head><body>
<p class="banner{'' if mode == 'vulnerable' else ' fixed'}">{banner}</p>
<nav><a href="/">Hall</a> | <a href="/members">Members</a> | <a href="/board">Board</a> |
<a href="/motto">Motto</a> | <a href="/screenshots?file=raid-night.txt">Screenshot</a> |
<a href="/login">Log in</a> | <a href="/admin">Guild master</a></nav>
<h1>{escape(title)}</h1>
{body_html}
</body></html>"""
