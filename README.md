# Damn Vulnerable Guild

A small guild website for a fantasy game, built with **ten deliberate
security holes**, plus:

- a **fixed build** with the same pages and each hole closed (`guild/fixed.py`),
- a **write-up** of each hole: what it is, how to exploit it, the impact and the fix (`writeups/`),
- a **Semgrep rule** for each hole, with its own test file (`rules/`),
- an **exploit script** that attacks both builds and checks the results (`tools/exploit.py`).

Results page: `docs/index.html` (built from the last recorded run).

> **Run it only on your own computer.** `run.py` always binds to
> `127.0.0.1` and has no option to change that. The exploit script checks
> that both servers listen on 127.0.0.1 only.

## The ten holes

| # | Hole | Page | Semgrep rule | CWE |
|---|------|------|--------------|-----|
| 1 | [SQL injection](writeups/01-sql-injection.md) | `/members?q=` | `dvg-sql-injection` | 89 |
| 2 | [Unsalted MD5 passwords](writeups/02-weak-password-hash.md) | login | `dvg-weak-password-hash` | 916 |
| 3 | [Stored XSS](writeups/03-stored-xss.md) | `/board` | `dvg-xss-markup` | 79 |
| 4 | [Template injection](writeups/04-template-injection.md) | `/motto?m=` | `dvg-ssti` | 1336 |
| 5 | [Path traversal](writeups/05-path-traversal.md) | `/screenshots?file=` | `dvg-path-traversal` | 22 |
| 6 | [Command injection](writeups/06-command-injection.md) | `/realm-status?host=` | `dvg-command-injection` | 78 |
| 7 | [Pickle save files](writeups/07-unsafe-deserialization.md) | `/save/import` | `dvg-unsafe-deserialization` | 502 |
| 8 | [Hard-coded session key](writeups/08-hardcoded-secret-key.md) | every page | `dvg-hardcoded-secret-key` | 798 |
| 9 | [Open redirect](writeups/09-open-redirect.md) | `/login?next=` | `dvg-open-redirect` | 601 |
| 10 | [Reading another player's inventory](writeups/10-idor.md) | `/inventory/<id>` | `dvg-idor-missing-owner-check` | 639 |

Holes 1 and 2 chain: the SQL injection leaks the MD5 hashes, and a
20-word list cracks the guild master's. Hole 4 can print the key that hole 8
uses to forge an admin session.

The exploits only prove the point: the command injection and the pickle
save run `echo`, and the XSS payload is an `alert`.

## Measured results

From `python tools/check.py` on 2026-12-11 in the `python:3.13` Docker image on a Windows laptop, with
Flask 3.1.3 and Semgrep 1.189.0 (`results/exploits.json`,
`results/semgrep.json`):

| | Vulnerable build | Fixed build |
|---|---|---|
| Exploits that worked | 10 of 10 | 0 of 10 |
| Semgrep findings | 11 (every marked line, nothing else) | 0 |

- Semgrep rule tests: 10 of 10 rule files pass (`semgrep --test rules/`),
  each with lines that must match and lines that must not.
- Scan of both builds with the 10 rules: 1.6 s.
- Unit tests: 8 of 8.

The vulnerable build has 11 findings for 10 rules because the weak hash
appears twice: once where the login checks it and once where the seed data
stores it. Each vulnerable line carries a `HOLE: <rule id>` comment, and
`tools/scan.py` fails if any marked line is missed or anything unmarked is
flagged.

The rules are local files. The scan runs with `--metrics=off` and does
not use the Semgrep registry.

## See it run

`python tools/see_it_run.py` (needs Docker, Playwright and Chrome) runs `tools/check.py` in the `python:3.13`
image, so the vulnerable build only ever runs inside the container, and checks the numbers above from its output
and from `results/`. Then it opens the results page in Chrome: ten rows, every exploit red on the vulnerable
build and green on the fixed one, every write-up link pointing at a file that exists, no script errors. On
2026-12-11 on a Windows laptop: 9 of 9. It runs on every push in GitHub Actions, which then publishes the page.
`python tools/see_it_run.py https://lukascs.github.io/damn-vulnerable-guild/` checks the published page.

![Results page](docs/results.png)

## Run it

```sh
python -m venv .venv
.venv/bin/pip install -r requirements-dev.txt

.venv/bin/python run.py vulnerable 5000   # http://127.0.0.1:5000/
.venv/bin/python run.py fixed 5001        # http://127.0.0.1:5001/

.venv/bin/python tools/check.py           # every check, rebuilds docs/index.html
.venv/bin/semgrep scan --config rules/ --metrics=off guild/
```

Seed accounts: `guildmaster`, `mira`, `tobi` (their passwords are in
`guild/common.py`, which is part of the joke).

## Layout

```
guild/common.py       database, seed data, page layout (no holes except the seed hash)
guild/vulnerable.py   the ten holes, each marked "HOLE: <rule id>"
guild/fixed.py        the same routes, each repair marked "FIX: <rule id>"
rules/                one .yml rule and one .py test file per hole
writeups/             one write-up per hole
tools/exploit.py      starts both builds and attacks them
tools/scan.py         runs the rules and compares with the HOLE markers
tools/check.py        runs everything
```

## License

MIT
