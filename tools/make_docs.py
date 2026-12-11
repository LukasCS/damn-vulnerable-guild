"""Build docs/index.html from results/exploits.json and results/semgrep.json."""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/LukasCS/damn-vulnerable-guild/blob/main/"

ORDER = [
    ("dvg-sql-injection", "SQL injection in the member search", "01-sql-injection.md"),
    ("dvg-weak-password-hash", "Passwords stored as unsalted MD5", "02-weak-password-hash.md"),
    ("dvg-xss-markup", "Stored XSS on the guild board", "03-stored-xss.md"),
    ("dvg-ssti", "Template injection in the motto preview", "04-template-injection.md"),
    ("dvg-path-traversal", "Path traversal in the screenshot viewer", "05-path-traversal.md"),
    ("dvg-command-injection", "Command injection in realm status", "06-command-injection.md"),
    ("dvg-unsafe-deserialization", "Pickle save files", "07-unsafe-deserialization.md"),
    ("dvg-hardcoded-secret-key", "Hard-coded session key", "08-hardcoded-secret-key.md"),
    ("dvg-open-redirect", "Open redirect after login", "09-open-redirect.md"),
    ("dvg-idor-missing-owner-check", "Reading another player's inventory", "10-idor.md"),
]


def main():
    ex = json.load(open(os.path.join(ROOT, "results", "exploits.json")))
    sg = json.load(open(os.path.join(ROOT, "results", "semgrep.json")))
    flagged = {}
    for f in sg["findings"]:
        flagged.setdefault(f["rule"], []).append(f"{f['path']}:{f['line']}")
    rows = []
    for rule, title, doc in ORDER:
        v = ex["builds"]["vulnerable"]["results"][rule]
        x = ex["builds"]["fixed"]["results"][rule]
        rows.append(
            "<tr>"
            f"<td><a href='{REPO}writeups/{doc}'>{html.escape(title)}</a></td>"
            f"<td class='{'bad' if v['worked'] else 'good'}'>{html.escape(v['evidence'])}</td>"
            f"<td class='{'bad' if x['worked'] else 'good'}'>{html.escape(x['evidence'])}</td>"
            f"<td><code>{html.escape(rule)}</code><br>{html.escape(', '.join(flagged.get(rule, ['not flagged'])))}</td>"
            "</tr>"
        )
    out = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Damn Vulnerable Guild: results</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:70rem;margin:2rem auto;padding:0 1rem;background:#16131f;color:#eee}}
a{{color:#f4c95d}} table{{border-collapse:collapse;width:100%}} td,th{{border:1px solid #444;padding:.4rem;vertical-align:top;text-align:left}}
.bad{{background:#4a1820}} .good{{background:#16402a}} code{{color:#9fd3ff}}
</style></head><body>
<h1>Damn Vulnerable Guild</h1>
<p>A guild website with ten deliberate security holes, a fixed copy of the same site,
a write-up of each hole and a Semgrep rule that finds each one. It runs only on 127.0.0.1.</p>
<p>This page is built from the last recorded run of <code>tools/check.py</code>:
{ex['builds']['vulnerable']['exploits_worked']} of 10 exploits worked on the vulnerable build,
{ex['builds']['fixed']['exploits_worked']} of 10 on the fixed build.
Semgrep ({html.escape(sg['semgrep_version'])}) flagged {sg['holes_flagged']} of {sg['holes_marked']} marked lines
and found {sg['findings_in_fixed_build']} problems in the fixed build, in {sg['scan_seconds']} s.</p>
<table><tr><th>Hole</th><th>Exploit on the vulnerable build</th><th>Same exploit on the fixed build</th><th>Semgrep rule and where it fired</th></tr>
{''.join(rows)}
</table>
<p><a href="{REPO}README.md">README and source</a></p>
</body></html>
"""
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "index.html"), "w") as f:
        f.write(out)


if __name__ == "__main__":
    main()
