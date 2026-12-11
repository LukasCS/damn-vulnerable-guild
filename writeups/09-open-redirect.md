# 9. Open redirect after login

**Rule:** `dvg-open-redirect` (CWE-601) **Where:** `guild/vulnerable.py`, route `/login`

## The hole
After login the site redirects to the `next` value from the URL, whatever
it is.

## Exploit
A link like `/login?next=https://evil.example/` looks like the guild's own
login page. After the member logs in, they land on the other site, which can
show a fake "wrong password, try again" page.

## Impact
Phishing that starts on the real site's address.

## Fix
`safe_next()` allows only paths on this site: it must start with one `/`,
not `//`, and contain no backslash. Anything else goes to `/`.

## How the rule finds it
Taint mode: request data that reaches `redirect()`, unless it passed
through `safe_next()` or `url_for()`.
