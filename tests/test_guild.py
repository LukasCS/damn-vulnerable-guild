import unittest

from guild.app import create_app
from guild.fixed import safe_next


class BuildTests(unittest.TestCase):
    def client(self, mode):
        app = create_app(mode)
        app.testing = True
        return app.test_client()

    def test_unknown_mode_is_refused(self):
        with self.assertRaises(ValueError):
            create_app("production")

    def test_every_page_loads_in_both_builds(self):
        for mode in ("vulnerable", "fixed"):
            c = self.client(mode)
            for path in ("/", "/login", "/members", "/board", "/motto",
                         "/screenshots?file=raid-night.txt"):
                r = c.get(path)
                self.assertEqual(r.status_code, 200, (mode, path))
                r.close()

    def test_banner_names_the_build(self):
        self.assertIn(b"VULNERABLE BUILD", self.client("vulnerable").get("/").data)
        self.assertIn(b"FIXED BUILD", self.client("fixed").get("/").data)

    def test_login_works_and_wrong_password_fails(self):
        for mode in ("vulnerable", "fixed"):
            c = self.client(mode)
            bad = c.post("/login", data={"name": "mira", "password": "nope"})
            self.assertEqual(bad.status_code, 401)
            good = c.post("/login", data={"name": "mira", "password": "sunflower"})
            self.assertEqual(good.status_code, 302)
            self.assertIn(b"Logged in as mira", c.get("/").data)

    def test_fixed_build_still_shows_own_inventory(self):
        c = self.client("fixed")
        c.post("/login", data={"name": "tobi", "password": "hunter2"})
        page = c.get("/inventory/3")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b"Wooden sword", page.data)

    def test_fixed_build_still_searches_and_previews(self):
        c = self.client("fixed")
        self.assertIn(b"mira: 420 gold", c.get("/members?q=mi").data)
        self.assertIn(b"Our motto: Raid hard", c.get("/motto?m=Raid hard").data)

    def test_fixed_realm_status_accepts_a_plain_host(self):
        c = self.client("fixed")
        c.post("/login", data={"name": "tobi", "password": "hunter2"})
        self.assertEqual(c.get("/realm-status?host=localhost").status_code, 200)

    def test_safe_next(self):
        self.assertEqual(safe_next("/board"), "/board")
        self.assertEqual(safe_next("https://evil.example/"), "/")
        self.assertEqual(safe_next("//evil.example/"), "/")
        self.assertEqual(safe_next("/\\evil.example"), "/")


if __name__ == "__main__":
    unittest.main()
