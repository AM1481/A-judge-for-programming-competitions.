# Symbolic execution notes: `create_contest` (Story 1)

Symbolic inputs: name `n`, start `s`, end `e`, existing contest `c` (name `cn`, start `cs`, end `ce`), now `t`.
Let `d = (e - s)` in minutes.

## Paths and path conditions

| Path | Path condition | Result | Test |
|------|----------------|--------|------|
| P1 | n is not a str | False, "Name is required" | test_P1 |
| P2 | n is a str and n.strip() == "" | False, "Name is required" | test_P2 |
| P3 | n valid and s is not a datetime | False, "Invalid time" | test_P3 |
| P4 | n valid, s is a datetime and e is not | False, "Invalid time" | test_P4 |
| P5 | all types valid and s >= e | False, "Start must be before end" | test_P5 |
| P6 | s < e and s < t | False, "Start is in the past" | test_P6 |
| P7 | s < e, s >= t and d < 30 | False, "Too short" | test_P7 |
| P8 | s < e, s >= t, d >= 30 and d > 1440 | False, "Too long" | test_P8 |
| P9 | 30 <= d <= 1440, s >= t and cn.lower() == n.strip().lower() | False, "Duplicate name" | test_P9 |
| P10 | same, cn differs, s < ce and cs < e | False, "Overlaps another contest" | test_P10 |
| P11 | same, and no c is a duplicate or overlap (or no c) | True, contest dict | test_P11 |

## Symbolic execution tree (shape)

    name ok? -- no --> P1 / P2
      |yes
    types ok? -- no --> P3 / P4
      |yes
    s < e? -- no --> P5
      |yes
    s >= t? -- no --> P6
      |yes
    d >= 30? -- no --> P7
      |yes
    d <= 1440? -- no --> P8
      |yes
    for each c: same name? -- yes --> P9
      |no
      overlap (s < ce and cs < e)? -- yes --> P10
      |no
    next c ... --> P11

## Concolic testing
Start with a concrete valid run (P11): n="A", s = t + 1h, e = s + 2h, no existing contests.
The run records the conditions it passed. Negating them one at a time gives the new inputs
(used in `test_concolic_negations_of_valid_run`):

1. negate "name not blank" gives n = ""
2. negate "s is a datetime" gives s = None
3. negate "s < e" gives s = e_old, e = s_old
4. negate "s >= t" gives t = s + 1 minute
5. negate "d >= 30" gives e = s + 29 minutes
6. negate "d <= 1440" gives e = s + 1441 minutes
7. add one existing contest and negate "names differ" gives cn = "a"
8. add one existing contest and negate "no overlap" gives cs = s, ce = e
