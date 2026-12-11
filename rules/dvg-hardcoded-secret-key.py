import os


def configure(app):
    # ruleid: dvg-hardcoded-secret-key
    app.secret_key = "hunter2"
    # ruleid: dvg-hardcoded-secret-key
    app.config["SECRET_KEY"] = "hunter2"
    # ok: dvg-hardcoded-secret-key
    app.secret_key = os.environ["GUILD_SECRET_KEY"]
