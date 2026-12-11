# 2. Passwords stored as unsalted MD5

**Rule:** `dvg-weak-password-hash` (CWE-916) **Where:** `guild/vulnerable.py` login, `guild/common.py` seed data

## The hole
Passwords are stored as `hashlib.md5(password)`. MD5 is fast and has no salt,
so the same password always gives the same hash, and a computer can try
billions of guesses a second.

## Exploit
Take the guild master's hash leaked by hole 1 and hash each word of a short
list (`tools/wordlist.txt`, 20 common passwords). One matches, and the
attacker logs in as the guild master.

## Impact
Every leaked hash of a common password becomes the password itself.

## Fix
Use a slow, salted password hash. The fixed build uses werkzeug's
`generate_password_hash` (scrypt with a random salt) and
`check_password_hash`.

## How the rule finds it
Any `hashlib.md5`, `sha1` or `sha256` call whose argument has "password",
"passwd" or "pw" in it.
