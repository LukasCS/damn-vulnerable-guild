def register(app, db, require_owner):
    @app.route("/inventory/<int:user_id>")
    # ruleid: dvg-idor-missing-owner-check
    def inventory(user_id):
        return db.items(user_id)

    @app.route("/mail/<int:user_id>")
    # ok: dvg-idor-missing-owner-check
    def mail(user_id):
        require_owner(app, user_id)
        return db.mail(user_id)

    @app.route("/news")
    # ok: dvg-idor-missing-owner-check
    def news():
        return db.news()
