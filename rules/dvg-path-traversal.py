import os

from flask import request, send_file, send_from_directory


def shot(base):
    name = request.args.get("file", "")
    path = os.path.join(base, name)
    # ruleid: dvg-path-traversal
    a = send_file(path)
    # ruleid: dvg-path-traversal
    b = open(os.path.join(base, name)).read()
    # ok: dvg-path-traversal
    c = send_from_directory(base, name)
    # ok: dvg-path-traversal
    d = send_file(os.path.join(base, "logo.png"))
    return a, b, c, d
