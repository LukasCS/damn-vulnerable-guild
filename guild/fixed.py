"""The same guild site as vulnerable.py, with all ten holes closed.

The routes, forms and pages match vulnerable.py so that the same exploit
script can run against both builds. The comment "FIX: <rule id>" marks
each repaired line.
"""
import base64
import json
import os
import re
import subprocess

from flask import abort, redirect, request, session
from flask import render_template_string, send_from_directory
from markupsafe import Markup, escape
from werkzeug.security import check_password_hash

from .common import get_db, page

MODE = "fixed"
HOSTNAME = re.compile(r"^[A-Za-z0-9.-]{1,253}$")


def configure(app):
    # FIX: dvg-hardcoded-secret-key
    app.secret_key = os.environ.get("GUILD_SECRET_KEY") or os.urandom(32)


def current_user(app):
    uid = session.get("user_id")
    if uid is None:
        return None
    return get_db(app).execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()


def safe_next(target):
    """Allow only paths on this site, never another host."""
    if target.startswith("/") and not target.startswith("//") and "\\" not in target:
        return target
    return "/"


def require_owner(app, user_id):
    user = current_user(app)
    if user is None or (user["id"] != user_id and not user["is_admin"]):
        abort(403)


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
            row = get_db(app).execute(
                "SELECT id, password_hash FROM users WHERE name = ?", (name,)
            ).fetchone()
            # FIX: dvg-weak-password-hash (salted scrypt from werkzeug)
            if row is None or not check_password_hash(row["password_hash"], password):
                return page("Log in", "<p>Wrong name or password.</p>", MODE), 401
            session["user_id"] = row["id"]
            return redirect(safe_next(nxt))  # FIX: dvg-open-redirect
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
            "SELECT name, gold FROM users WHERE name LIKE ?", (f"%{q}%",)  # FIX: dvg-sql-injection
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
            # FIX: dvg-xss-markup (format escapes each argument)
            posts.append(Markup("<li><b>{}</b>: {}</li>").format(row["author"], row["body"]))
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
            # FIX: dvg-ssti (the template is fixed text, the motto is data)
            render_template_string("<p class='motto'>Our motto: {{ m }}</p>", m=m)
            + "<form><input name='m'> <button>Preview</button></form>",
            MODE,
        )

    @app.route("/screenshots")
    def screenshots():
        name = request.args.get("file", "")
        # FIX: dvg-path-traversal (send_from_directory refuses paths that leave the folder)
        return send_from_directory(os.path.join(app.config["DATA_DIR"], "screenshots"), name)

    @app.route("/realm-status")
    def realm_status():
        if current_user(app) is None:
            return redirect("/login?next=/realm-status")
        host = request.args.get("host", "localhost")
        if not HOSTNAME.match(host):
            return page("Realm status", "<p>That is not a host name.</p>", MODE), 400
        # FIX: dvg-command-injection (no shell, the host is one argument)
        out = subprocess.run(
            ["getent", "hosts", host], capture_output=True, text=True
        ).stdout
        return page("Realm status", f"<pre>{escape(out)}</pre>", MODE)

    @app.route("/save/import", methods=["POST"])
    def save_import():
        try:
            # FIX: dvg-unsafe-deserialization (JSON holds data, never code)
            data = json.loads(base64.b64decode(request.form.get("save", "")))
        except ValueError:
            return page("Save imported", "<p>That save file is not valid.</p>", MODE), 400
        return page("Save imported", f"<p>Imported save: {escape(repr(data))}</p>", MODE)

    @app.route("/inventory/<int:user_id>")
    def inventory(user_id):
        require_owner(app, user_id)  # FIX: dvg-idor-missing-owner-check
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
