# 8. Hard-coded session signing key

**Rule:** `dvg-hardcoded-secret-key` (CWE-798) **Where:** `guild/vulnerable.py`, `configure()`

## The hole
Flask signs the session cookie with `app.secret_key`, and the key is
written in the source code: `"guild-secret-2026"`.

## Exploit
Anyone who has read the code (or used hole 4 to print it) can sign their own
cookie. `tools/exploit.py` signs `{"user_id": 1}` with Flask's own
serializer and opens `/admin` as the guild master.

## Impact
Log in as any user, including the admin, without a password.

## Fix
Read the key from the `GUILD_SECRET_KEY` environment variable, and use a
random key when it is not set.

## How the rule finds it
`app.secret_key = "..."`, `app.config["SECRET_KEY"] = "..."` and
`config.update(SECRET_KEY="...")` with a string literal.
