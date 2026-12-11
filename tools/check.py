"""Run every check: unit tests, Semgrep rule tests, the scan of both builds,
and the exploits against both running builds. Then rebuild docs/index.html."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.dirname(sys.executable)
ENV = dict(os.environ, SEMGREP_ENABLE_VERSION_CHECK="0", SEMGREP_SEND_METRICS="off")

STEPS = [
    ("unit tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."]),
    ("semgrep rule tests", [os.path.join(BIN, "semgrep"), "--test", "rules/", "--metrics=off"]),
    ("semgrep scan of both builds", [sys.executable, "tools/scan.py"]),
    ("exploits against both builds", [sys.executable, "tools/exploit.py"]),
    ("results page", [sys.executable, "tools/make_docs.py"]),
]


def main():
    failed = []
    for name, cmd in STEPS:
        print(f"== {name}", flush=True)
        r = subprocess.run(cmd, cwd=ROOT, env=ENV, capture_output=True, text=True)
        tail = (r.stdout + r.stderr).strip().splitlines()[-14:]
        print("\n".join(tail))
        if r.returncode != 0:
            failed.append(name)
    print(f"\n{len(STEPS) - len(failed)} of {len(STEPS)} steps passed")
    for name in failed:
        print("FAILED:", name)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
