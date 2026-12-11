# 5. Path traversal in the screenshot viewer

**Rule:** `dvg-path-traversal` (CWE-22) **Where:** `guild/vulnerable.py`, route `/screenshots`

## The hole
The file name from the URL is joined to the screenshots folder and sent:

```python
path = os.path.join(DATA_DIR, "screenshots", name)
return send_file(path)
```
`..` in the name walks out of the folder.

## Exploit
```
/screenshots?file=../guild.db
```
The whole SQLite database downloads, password hashes included.

## Impact
Any file the server process can read can be downloaded.

## Fix
`send_from_directory(folder, name)` refuses any name that resolves outside
the folder and answers 404.

## How the rule finds it
Taint mode: request data that reaches the path argument of `send_file()`
or `open()`.
