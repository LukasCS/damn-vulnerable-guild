# 6. Command injection in the realm status tool

**Rule:** `dvg-command-injection` (CWE-78) **Where:** `guild/vulnerable.py`, route `/realm-status`

## The hole
Any logged-in member can look up a realm server's address. The host name
goes into a shell command line:

```python
cmd = f"getent hosts {host}"
subprocess.run(cmd, shell=True, ...)
```

## Exploit
```
/realm-status?host=localhost; echo PWNED-$((6*7))
```
The shell runs both commands, and the page shows `PWNED-42`. The exploit in
this repository only runs `echo`.

## Impact
Any command, run as the server's user.

## Fix
Check the host name against an allowed pattern, and pass a list of
arguments with no shell, so `;` is just a character in one argument:

```python
subprocess.run(["getent", "hosts", host], capture_output=True, text=True)
```

## How the rule finds it
`subprocess` calls with `shell=True` and `os.system`, where the command is
not a plain string literal.
