 5-add-problems-to-a-contest
# Symbolic execution notes: add_problem() in addproblem.py (Story 5)

Symbols: C = contest, S = contest start, N = now, P = problem, I = id, T = title,
L = time_limit, M = memory_mb, K = number of problems already in the contest.

## Symbolic execution tree

```
add_problem(C, P, N)
 |
 C not a dict or no start/problems ?  -- True --> P1  "Invalid contest"
 | False
 N >= S ?                             -- True --> P2  "Contest already started"
 | False
 P not a dict ?                       -- True --> P3  "Invalid problem"
 | False
 I not a non-blank str ?              -- True --> P4  "Problem id is required"
 | False
 T not a non-blank str ?              -- True --> P5  "Title is required"
 | False
 len(T.strip()) > 100 ?               -- True --> P6  "Title too long"
 | False
 L not a number or L < 1 or L > 10 ?  -- True --> P7  "Invalid time limit"
 | False
 M not a number or M < 16 or M > 1024 ? -- True --> P8 "Invalid memory limit"
 | False
 K >= 26 ?                            -- True --> P9  "Too many problems"
 | False
 id matches an existing id ?          -- True --> P10 "Duplicate problem id"
 | False
 P11  (True, updated contest)
```

## Path conditions and solved inputs

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| P1 | C is not a dict, or "start" or "problems" missing | C = None | Invalid contest |
| P2 | C valid and N >= S | S = 5, N = 5 | Contest already started |
| P3 | N < S and P is not a dict | P = 0 | Invalid problem |
| P4 | P is a dict and I is not a non-blank string | I = "" | Problem id is required |
| P5 | I valid and T is not a non-blank string | T = "" | Title is required |
| P6 | T valid and len(T.strip()) > 100 | T = "x" * 101 | Title too long |
| P7 | T ok and (L not a number or L < 1 or L > 10) | L = 0 | Invalid time limit |
| P8 | L in [1, 10] and (M not a number or M < 16 or M > 1024) | M = 0 | Invalid memory limit |
| P9 | M in [16, 1024] and K >= 26 | K = 26 | Too many problems |
| P10 | K < 26 and I matches an existing id (ignoring case) | existing "P0", I = "P0" | Duplicate problem id |
| P11 | every check passes | I = "n", K = 1 | success, problem appended |

All 11 paths are feasible. The only loop is the duplicate-id check over the
existing problems, which runs at most 25 times, so the tree is complete if the
loop is unrolled for 0 and 1 existing problems (P11 and P10).

## Concolic testing (run order)

1. Run 1, concrete input (S = 10, N = 1, I = "a", L = 5, M = 256, K = 0): path P11.
   Recorded conditions: L >= 1 and L <= 10, M >= 16 and M <= 1024.
2. Negate L <= 10: solver gives L = 10.5, path P7.
3. Negate L >= 1: solver gives L = 0.5, path P7.
4. Negate M <= 1024: solver gives M = 1025, path P8.
5. Negate M >= 16: solver gives M = 15, path P8.

Every generated input is a test in `test_addproblem_symbolic_execution.py`.
 4-icpc-style-penalty-calculation
# Symbolic execution notes: `calculate_team_score` (Story 4)

Symbolic input: a list with one submission `{problem: p, minute: m, verdict: v}`.
Each path below is one set of branch conditions; the test in
`test_icpc_symbolic_execution.py` uses a concrete input that satisfies it.

| Path | Path condition | Result | Test |
|------|----------------|--------|------|
| P1 | submissions is not a list | (False, message) | test_P1 |
| P2 | list, and s is not a dict | (False, message) | test_P2 |
| P3 | p is not a str | (False, message) | test_P3 |
| P4 | p is a str and p.strip() == "" | (False, message) | test_P4 |
| P5 | p valid and m is a bool | (False, message) | test_P5 |
| P6 | p valid, m not bool and m is not int/float | (False, message) | test_P6 |
| P7 | p valid, m is a number and m < 0 | (False, message) | test_P7 |
| P8 | p valid, m >= 0 and v is not a str | (False, message) | test_P8 |
| P9 | all valid and v == "Compile Error" | solved 0, penalty 0 | test_P9 |
| P10 | all valid and v == "Accepted" | solved 1, penalty = m | test_P10 |
| P11 | all valid, v not Accepted and not Compile Error | solved 0, penalty 0, wrong = 1 | test_P11 |

## Concolic step (two submissions)
Start with a concrete run (A, 3, Wrong Answer) then (A, 8, Accepted). The
trace records the conditions `solved == False` at the second submission and
`v == "Accepted"`. Negating them gives new inputs:

* negate `v == "Accepted"` on the second submission: (Wrong, Wrong), unsolved, penalty 0
* negate `solved == False` by making the first submission Accepted: (Accepted, Wrong) and (Accepted, Accepted), second one skipped, penalty = first minute

Final penalty formula on the solving path: `penalty = m_accepted + 20 * wrong_before`.
3-verdict-engine

Symbols: c = compiled, r = runtime, L = time_limit, x = exit_code,
o = output, e = expected. N(s) = s with all whitespace collapsed.


```
                         judge(c, o, r, x, e, L)
                                  |
                           not c ?  ---- True ----> PATH 1: "Compile Error"
                                  | False
                           r > L ?  ---- True ----> PATH 2: "Time Limit Exceeded"
                                  | False
                           x != 0 ? ---- True ----> PATH 3: "Runtime Error"
                                  | False
                           o == e ? ---- True ----> PATH 4: "Accepted"
                                  | False
                        N(o)==N(e) ? --- True ----> PATH 5: "Presentation Error"
                                  | False
                                  +--------------> PATH 6: "Wrong Answer"
```


| Path | Path condition | Solved inputs | Verdict |
|---|---|---|---|
| 1 | not c | c = False | Compile Error |
| 2 | c and r > L | c = True, r = 2, L = 1 | Time Limit Exceeded |
| 3 | c and r <= L and x != 0 | r = 1, L = 1, x = 1 | Runtime Error |
| 4 | c and r <= L and x == 0 and o == e | o = e = "a" | Accepted |
| 5 | c and r <= L and x == 0 and o != e and N(o) == N(e) | o = "a  b", e = "a b" | Presentation Error |
| 6 | c and r <= L and x == 0 and o != e and N(o) != N(e) | o = "a", e = "b" | Wrong Answer |

All 6 paths are feasible and there are no loops, so the tree is complete.


1. Run 1, concrete input (c=T, r=0, x=0, o="a", e="a", L=1): path 4. Last condition: o == e.
2. Negate o == e: need o != e, N(o) != N(e). Solver gives e = "b": path 6.
3. Negate N(o) != N(e): need N(o) == N(e). Solver gives o = "a b", e = "a  b": path 5.
4. Negate x == 0: need x != 0. Solver gives x = 3: path 3.
5. Negate r <= L: need r > L. Solver gives r = 9: path 2.
6. Negate c: need c = False: path 1.

All six paths are reached in six runs.
 2-login-with-role-permissions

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

Symbolic inputs: name `n`, start `s`, end `e`, existing contest `c` (name `cn`, start `cs`, end `ce`), now `t`.
Let `d = (e - s)` in minutes.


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
9.  main
 main
 main
 main
