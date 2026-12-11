"""Run the Semgrep rules over both builds and compare with the HOLE markers.

Passes when every "HOLE: <rule id>" line in guild/ is flagged
by that rule, nothing else in guild/ is flagged, and guild/fixed.py has no
findings at all. Writes results/semgrep.json.
"""
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEMGREP = os.path.join(os.path.dirname(sys.executable), "semgrep")


def main():
    env = dict(os.environ, SEMGREP_ENABLE_VERSION_CHECK="0", SEMGREP_SEND_METRICS="off")
    started = time.time()
    proc = subprocess.run(
        [SEMGREP, "scan", "--config", "rules/", "--metrics=off", "--json",
         "--exclude", "rules", "guild/"],
        cwd=ROOT, capture_output=True, text=True, env=env,
    )
    seconds = round(time.time() - started, 1)
    report = json.loads(proc.stdout)
    found = sorted(
        (r["path"], r["start"]["line"], r["check_id"].split(".")[-1])
        for r in report["results"]
    )
    expected = []
    for name in sorted(os.listdir(os.path.join(ROOT, "guild"))):
        if not name.endswith(".py"):
            continue
        with open(os.path.join(ROOT, "guild", name)) as f:
            for n, line in enumerate(f, 1):
                m = re.search(r"HOLE: (dvg-[a-z-]+)", line)
                if m:
                    expected.append((f"guild/{name}", n, m.group(1)))
    expected.sort()
    missed = [e for e in expected if e not in found]
    extra = [x for x in found if x not in expected]
    fixed_hits = [x for x in found if x[0] == "guild/fixed.py"]
    rules = sorted({e[2] for e in expected})
    out = {
        "semgrep_version": subprocess.run([SEMGREP, "--version"], capture_output=True,
                                          text=True, env=env).stdout.strip(),
        "rules": len(rules),
        "holes_marked": len(expected),
        "holes_flagged": len(expected) - len(missed),
        "findings_in_fixed_build": len(fixed_hits),
        "unexpected_findings": len(extra),
        "scan_seconds": seconds,
        "findings": [{"path": p, "line": l, "rule": r} for p, l, r in found],
        "missed": [{"path": p, "line": l, "rule": r} for p, l, r in missed],
    }
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "semgrep.json"), "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    ok = not missed and not extra and not fixed_hits and len(rules) == 10
    print(f"holes flagged {out['holes_flagged']}/{len(expected)}, "
          f"findings in fixed build {len(fixed_hits)}, unexpected {len(extra)}, "
          f"{seconds} s")
    for m in missed:
        print("MISSED", m)
    for x in extra:
        print("UNEXPECTED", x)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
