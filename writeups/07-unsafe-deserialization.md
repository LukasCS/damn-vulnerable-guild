# 7. Unsafe deserialization of save files

**Rule:** `dvg-unsafe-deserialization` (CWE-502) **Where:** `guild/vulnerable.py`, route `/save/import`

## The hole
Uploaded save files are loaded with `pickle.loads`. A pickle can name any
Python function to call while it loads.

## Exploit
`tools/exploit.py` builds a save whose `__reduce__` returns
`subprocess.check_output(["echo", "PWNED-pickle"])`. Importing it runs the
command, and its output appears on the page.

## Impact
Code execution on the server for anyone who can upload a save.

## Fix
Save files are JSON. JSON can only hold data, so loading it never calls
code. Bad files get a 400 answer.

## How the rule finds it
Any `pickle.load`, `pickle.loads`, or `yaml.load(x)` without a safe loader.
