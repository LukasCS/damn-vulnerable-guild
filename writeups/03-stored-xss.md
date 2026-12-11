# 3. Stored cross-site scripting on the guild board

**Rule:** `dvg-xss-markup` (CWE-79) **Where:** `guild/vulnerable.py`, route `/board`

## The hole
Posts are wrapped in `Markup(f"...{row['body']}...")`. `Markup` tells the
template engine "this is already safe HTML", so the post body is never
escaped.

## Exploit
Post this to the board:

```html
<script>alert(document.cookie)</script>
```
Every member who opens the board runs the script.

## Impact
The script runs as the guild site in each reader's browser. It can read
the page, act as the reader, or send their data elsewhere.

## Fix
Keep the HTML fixed and let `Markup.format` escape each value:

```python
Markup("<li><b>{}</b>: {}</li>").format(row["author"], row["body"])
```

## How the rule finds it
Any `Markup(...)` whose argument is not a plain string literal.
