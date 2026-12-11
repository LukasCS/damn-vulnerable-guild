from flask import request


def search(db):
    q = request.args.get("q", "")
    # ruleid: dvg-sql-injection
    db.execute(f"SELECT * FROM users WHERE name = '{q}'")
    # ruleid: dvg-sql-injection
    db.execute("SELECT * FROM users WHERE name = '" + q + "'")
    # ok: dvg-sql-injection
    db.execute("SELECT * FROM users WHERE name = ?", (q,))
    # ok: dvg-sql-injection
    db.execute("SELECT * FROM users WHERE name LIKE ?", (f"%{q}%",))
