"""The guild site with ten deliberate holes.

Each hole is marked with a comment "HOLE: <rule id>" on the line that
Semgrep should flag. writeups/ explains each one, and fixed.py shows the
repair. Never put this module on a network that other people can reach.
"""
import base64
import hashlib
import pickle
import subprocess

from flask import abort, redirect, request, session
from markupsafe import Markup, escape
from flask import render_template_string, send_file
import os

from .common import get_db, page

MODE = "vulnerable"


def configure(app):
    app.secret_key = "guild-secret-2026"  # HOLE: dvg-hardcoded-secret-key


def current_user(app):
    uid = session.get("user_id")
    if uid is None:
        return None
    return get_db(app).execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()


def register(app):
    @app.route("/")
    def hall():
        user = current_user(app)
        who = f"Logged in as {escape(user['name'])}." if user else "Not logged in."
        return page("Guild hall", f"<p>{who}</p><p>Welcome, adventurer.</p>", MODE)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        nxt = request.args.get("next", "/")
        if request.method == "POST":
            name = request.form.get("name", "")
            password = request.form.get("password", "")
            digest = hashlib.md5(password.encode()).hexdigest()  # HOLE: dvg-weak-password-hash
            row = get_db(app).execute(
                "SELECT id FROM users WHERE name = ? AND password_hash = ?", (name, digest)
            ).fetchone()
            if row is None:
                return page("Log in", "<p>Wrong name or password.</p>", MODE), 401
            session["user_id"] = row["id"]
            return redirect(nxt)  # HOLE: dvg-open-redirect
        form = (
            f'<form method="post" action="/login?next={escape(nxt)}">'
            '<input name="name" placeholder="name"> '
            '<input name="password" type="password" placeholder="password"> '
            "<button>Log in</button></form>"
        )
        return page("Log in", form, MODE)

    @app.route("/members")
    def members():
        q = request.args.get("q", "")
        db = get_db(app)
        rows = db.execute(
            f"SELECT name, gold FROM users WHERE name LIKE '%{q}%'"  # HOLE: dvg-sql-injection
        ).fetchall()
        items = "".join(f"<li>{escape(r[0])}: {escape(r[1])} gold</li>" for r in rows)
        form = f'<form><input name="q" value="{escape(q)}"> <button>Search</button></form>'
        return page("Members", form + f"<ul>{items}</ul>", MODE)

    @app.route("/board", methods=["GET", "POST"])
    def board():
        db = get_db(app)
        if request.method == "POST":
            db.execute(
                "INSERT INTO posts (author, body) VALUES (?, ?)",
                (request.form.get("author", "guest"), request.form.get("body", "")),
            )
            db.commit()
            return redirect("/board")
        posts = []
        for row in db.execute("SELECT author, body FROM posts ORDER BY id"):
            posts.append(Markup(f"<li><b>{row['author']}</b>: {row['body']}</li>"))  # HOLE: dvg-xss-markup
        form = (
            '<form method="post"><input name="author" placeholder="name"><br>'
            '<textarea name="body"></textarea><br><button>Post</button></form>'
        )
        return page("Guild board", "<ul>" + "".join(posts) + "</ul>" + form, MODE)

    @app.route("/motto")
    def motto():
        m = request.args.get("m", "Gold before glory")
        return page(
            "Motto preview",
            render_template_string(f"<p class='motto'>Our motto: {m}</p>")  # HOLE: dvg-ssti
            + "<form><input name='m'> <button>Preview</button></form>",
            MODE,
        )

    @app.route("/screenshots")
    def screenshots():
        name = request.args.get("file", "")
        path = os.path.join(app.config["DATA_DIR"], "screenshots", name)
        if not os.path.isfile(path):
            abort(404)
        return send_file(path)  # HOLE: dvg-path-traversal

    @app.route("/realm-status")
    def realm_status():
        if current_user(app) is None:
            return redirect("/login?next=/realm-status")
        host = request.args.get("host", "localhost")
        cmd = f"getent hosts {host}"
        out = subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout  # HOLE: dvg-command-injection
        return page("Realm status", f"<pre>{escape(out)}</pre>", MODE)

    @app.route("/save/import", methods=["POST"])
    def save_import():
        blob = base64.b64decode(request.form.get("save", ""))
        data = pickle.loads(blob)  # HOLE: dvg-unsafe-deserialization
        return page("Save imported", f"<p>Imported save: {escape(repr(data))}</p>", MODE)

    @app.route("/inventory/<int:user_id>")
    def inventory(user_id):  # HOLE: dvg-idor-missing-owner-check
        if current_user(app) is None:
            return redirect("/login")
        rows = get_db(app).execute(
            "SELECT name FROM items WHERE owner_id = ?", (user_id,)
        ).fetchall()
        items = "".join(f"<li>{escape(r['name'])}</li>" for r in rows)
        return page("Inventory", f"<ul>{items}</ul>", MODE)

    @app.route("/admin")
    def admin():
        user = current_user(app)
        if user is None or not user["is_admin"]:
            return page("Guild master", "<p>Only the guild master may enter.</p>", MODE), 403
        return page("Guild master", "<p>Treasury: 9000 gold. Vault code is in the safe.</p>", MODE)
