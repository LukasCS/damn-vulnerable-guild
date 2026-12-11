from markupsafe import Markup


def render(row):
    # ruleid: dvg-xss-markup
    a = Markup(f"<li>{row['body']}</li>")
    # ruleid: dvg-xss-markup
    b = Markup("<li>" + row["body"] + "</li>")
    # ok: dvg-xss-markup
    c = Markup("<li>{}</li>").format(row["body"])
    # ok: dvg-xss-markup
    d = Markup("<hr>")
    return a, b, c, d
