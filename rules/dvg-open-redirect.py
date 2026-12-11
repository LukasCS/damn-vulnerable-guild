from flask import redirect, request, url_for


def safe_next(t):
    return t if t.startswith("/") and not t.startswith("//") else "/"


def after_login():
    nxt = request.args.get("next", "/")
    if nxt == "a":
        # ruleid: dvg-open-redirect
        return redirect(nxt)
    if nxt == "b":
        # ok: dvg-open-redirect
        return redirect(safe_next(nxt))
    # ok: dvg-open-redirect
    return redirect(url_for("hall"))
