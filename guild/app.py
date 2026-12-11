import tempfile

from flask import Flask

from . import common


def create_app(mode="vulnerable", data_dir=None):
    if mode not in ("vulnerable", "fixed"):
        raise ValueError("mode must be 'vulnerable' or 'fixed'")
    if mode == "vulnerable":
        from . import vulnerable as routes
    else:
        from . import fixed as routes
    app = Flask(__name__)
    app.config["DATA_DIR"] = data_dir or tempfile.mkdtemp(prefix=f"guild-{mode}-")
    app.config["MODE"] = mode
    common.init_data(app.config["DATA_DIR"], weak_hashes=(mode == "vulnerable"))
    routes.configure(app)
    routes.register(app)
    app.teardown_appcontext(common.close_db)
    return app
