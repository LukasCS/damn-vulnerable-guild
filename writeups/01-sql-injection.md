# 1. SQL injection in the member search

**Rule:** `dvg-sql-injection` (CWE-89) **Where:** `guild/vulnerable.py`, route `/members`

## The hole
The search box value is pasted into the SQL text with an f-string:

```python
db.execute(f"SELECT name, gold FROM users WHERE name LIKE '%{q}%'")
```

The database cannot tell the guild's own SQL from what the player typed.

## Exploit
```
/members?q=' UNION SELECT name, password_hash FROM users--
```
The quote closes the string, `UNION` adds a second query, and `--` turns the
rest into a comment. The page lists every player's password hash where the
gold amount should be.

## Impact
Anyone who can open the search page can read any table. Here it leaks the
password hashes that hole 2 then cracks.

## Fix
Send the value as a parameter. The SQL text never changes:

```python
db.execute("SELECT name, gold FROM users WHERE name LIKE ?", (f"%{q}%",))
```

## How the rule finds it
Taint mode: a value from `request.args`, `request.form` and similar that
reaches the first argument of `.execute()` without being a plain string
literal is flagged.
