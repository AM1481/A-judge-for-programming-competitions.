# Symbolic execution notes: Story 2 (register and login, Flask app.py)

Function analysed: `register()` in `app.py` (POST branch).

Symbolic inputs
- `p` = length of the password (an integer, `p >= 0`)
- `U` = the username already exists in the database (boolean)
- `E` = the email already exists in the database (boolean)

Code being executed symbolically

```python
if len(password) < 8:          # p < 8
    flash("Password must be at least 8 characters.")
elif User.query.filter_by(username=username).first():   # U
    flash("That username is already taken.")
elif User.query.filter_by(email=email).first():          # E
    flash("That email is already registered.")
else:
    ...create the user...
```

Paths, path conditions and concrete inputs

| Path | Path condition | Result | Concrete input (test) |
|------|----------------|--------|-----------------------|
| 1 | p < 8 | "at least 8 characters" | password = 7 characters |
| 2 | p >= 8 AND U | "username is already taken" | register the same username twice |
| 3 | p >= 8 AND NOT U AND E | "email is already registered" | new username, existing email |
| 4 | p >= 8 AND NOT U AND NOT E | account created | new username, new email, 8-char password |

Notes
- The path conditions are mutually exclusive and together cover every input,
  so four tests cover all feasible paths.
- Path 1 solves `p < 8` with the boundary value `p = 7`, and path 2 to 4 use
  `p = 8`, the smallest value that satisfies `p >= 8`.
- `U` and `E` depend on the database state, so each test first creates the
  user it needs (the "symbolic" database state becomes concrete rows).
- Concolic testing: run a test with concrete values, record which branch was
  taken, then negate the last condition to get the next input. Starting from
  p = 7 (path 1), negating `p < 8` gives p = 8, which reaches path 2 or 4
  depending on the database. Negating `NOT U` and then `NOT E` reaches
  paths 3 and 2 in turn. Four concrete runs reach all four paths.
