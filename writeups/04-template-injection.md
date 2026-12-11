# 4. Server-side template injection in the motto preview

**Rule:** `dvg-ssti` (CWE-1336) **Where:** `guild/vulnerable.py`, route `/motto`

## The hole
The motto is pasted into the template text before Jinja reads it:

```python
render_template_string(f"<p class='motto'>Our motto: {m}</p>")
```
Anything in `{{ }}` inside the motto runs as template code.

## Exploit
```
/motto?m={{7*7}} {{config.SECRET_KEY}}
```
The page shows `49` and the session signing key. With more work, template
code can reach Python objects and run commands.

## Impact
Secret disclosure at least, and often code execution on the server.

## Fix
Keep the template fixed and pass the motto as a value:

```python
render_template_string("<p class='motto'>Our motto: {{ m }}</p>", m=m)
```

## How the rule finds it
Any `render_template_string` call whose first argument is not a string literal.
