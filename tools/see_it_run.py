"""Checks everything a visitor is told, against the real thing.

    python tools/see_it_run.py                                                   tools/check.py in Python 3.13 (Docker):
                                                                                 unit tests, Semgrep rule tests, the scan,
                                                                                 the exploits against both builds; then the
                                                                                 results page in Chrome
    python tools/see_it_run.py https://lukascs.github.io/damn-vulnerable-guild/  only the published results page

The vulnerable build runs only inside the container, on 127.0.0.1. Needs Docker, Playwright and an installed
Chrome. Exit code 1 when a check fails.
"""
import functools
import http.server
import json
import pathlib
import re
import subprocess
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
results = []


def check(name, good, detail=""):
    results.append(bool(good))
    print(("ok   " if good else "FAIL ") + name, detail, flush=True)


def checks_in_docker():
    ran = subprocess.run(["docker", "run", "--rm", "-v", f"{ROOT}:/src", "-w", "/src", "python:3.13", "sh", "-c",
                          "pip install -q --root-user-action=ignore -r requirements-dev.txt && python tools/check.py"],
                         capture_output=True, timeout=900)
    said = ran.stdout.decode("utf-8", "replace")
    check("tools/check.py passes all 5 steps", ran.returncode == 0 and "5 of 5 steps passed" in said)
    if ran.returncode:
        print(said[-3000:], ran.stderr.decode("utf-8", "replace")[-2000:])
    tests = re.search(r"Ran (\d+) tests", said)
    check("8 unit tests", tests is not None and tests.group(1) == "8", tests.group(0) if tests else "")
    scan = re.search(r"holes flagged (\d+)/(\d+), findings in fixed build (\d+), unexpected (\d+)", said)
    check("Semgrep flags all 11 marked lines of the vulnerable build, nothing in the fixed build, nothing unmarked",
          scan is not None and scan.groups() == ("11", "11", "0", "0"), scan.group(0) if scan else "")
    builds = json.loads((ROOT / "results" / "exploits.json").read_text(encoding="utf-8"))["builds"]
    worked = {name: (b["exploits_worked"], b["exploits_run"], b["listen_addresses"]) for name, b in builds.items()}
    check("10 of 10 exploits work on the vulnerable build and 0 of 10 on the fixed one, both on 127.0.0.1 only",
          worked == {"vulnerable": (10, 10, ["127.0.0.1"]), "fixed": (0, 10, ["127.0.0.1"])}, str(worked))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def page_checks(p, url):
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1200, "height": 1200})
    problems = []
    page.on("pageerror", lambda e: problems.append(str(e)))
    page.goto(url)
    page.wait_for_selector("table")
    rows = page.locator("table tr:has(td)")
    check("the results page has a row for each of the ten holes", rows.count() == 10, str(rows.count()))
    check("every exploit worked on the vulnerable build (red column)", page.locator("table tr:has(td) td:nth-child(2).bad").count() == 10)
    check("no exploit worked on the fixed build (green column)", page.locator("table tr:has(td) td:nth-child(3).good").count() == 10)
    links = page.eval_on_selector_all("table a", "as => as.map(a => a.getAttribute('href'))")
    missing = [l for l in links if not (ROOT / l.split("/blob/main/", 1)[-1]).is_file()]
    check("each hole links to its write-up, and every write-up exists", len(links) == 10 and not missing, ", ".join(missing))
    if not url.startswith("https"):
        page.screenshot(path=ROOT / "docs" / "results.png", full_page=True)
    check("no script errors", not problems, "; ".join(problems))
    browser.close()


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else None
    static = None
    try:
        with sync_playwright() as p:
            if not url:
                checks_in_docker()
                static = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT / "docs")))
                threading.Thread(target=static.serve_forever, daemon=True).start()
            page_checks(p, url or f"http://127.0.0.1:{static.server_address[1]}/")
    finally:
        if static:
            static.shutdown()
    print(sum(results), "of", len(results))
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
