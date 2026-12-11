from flask import render_template_string, request


def preview():
    m = request.args.get("m")
    # ruleid: dvg-ssti
    a = render_template_string(f"<p>{m}</p>")
    # ruleid: dvg-ssti
    b = render_template_string("<p>" + m + "</p>")
    # ok: dvg-ssti
    c = render_template_string("<p>{{ m }}</p>", m=m)
    return a, b, c
