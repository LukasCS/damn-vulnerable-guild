# 10. Reading another player's inventory (IDOR)

**Rule:** `dvg-idor-missing-owner-check` (CWE-639) **Where:** `guild/vulnerable.py`, route `/inventory/<user_id>`

## The hole
The route checks that someone is logged in, but not that the inventory is
theirs. The user id comes straight from the URL.

## Exploit
Log in as tobi (user 3), then open `/inventory/1`. It shows the guild
master's items, including the vault key.

## Impact
Every player's private data is one changed number away.

## Fix
Every route that takes a `user_id` calls `require_owner(app, user_id)`,
which allows the owner and the guild master and answers 403 to everyone else.

## How the rule finds it
This rule encodes this project's own convention: a Flask route function
with a `user_id` parameter that never calls `require_owner(..., user_id)`.
General scanners cannot know a project's ownership rules, so this is the
kind of rule a team writes for itself.
