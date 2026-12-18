# Symbolic execution notes: rejudge_submission() and calculate_score() (Story 6)

Symbols: S = submissions, i = submission_id, v = new_verdict, V = the list of allowed verdicts.
t = the submission with id i, if any. old = t.verdict.

## rejudge_submission: symbolic execution tree

```
rejudge_submission(S, i, v)
 |
 S is not a list ?                          -- True --> R1 "Invalid submissions"
 | False
 v is not a str or v not in V ?             -- True --> R2 "Invalid verdict"
 | False
 some s in S is not a dict or lacks a key ? -- True --> R3 "Invalid submission"
 | False
 no s in S has s.id == i ?                  -- True --> R4 "Submission not found"
 | False
 old == v ?                                 -- True --> R5 "Verdict unchanged"
 | False
 R6  (True, {submissions, team, before, after})
```

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| R1 | S is not a list | S = 5 | (False, "Invalid submissions") |
| R2a | S is a list and v is not a str | v = 5 | (False, "Invalid verdict") |
| R2b | S is a list, v is a str and v not in V | v = "Nope" | (False, "Invalid verdict") |
| R3a | v valid and some s is not a dict | S = [3] | (False, "Invalid submission") |
| R3b | v valid and some s lacks one of the 5 keys | S = [{"id": 1}] | (False, "Invalid submission") |
| R4 | all valid and no id matches | S = [], i = 1 | (False, "Submission not found") |
| R5 | id matches and old == v | old = "Wrong Answer", v = "Wrong Answer" | (False, "Verdict unchanged") |
| R6 | id matches and old != v | old = "Wrong Answer", v = "Accepted" | (True, result) |

All 8 paths are feasible. The loops over S have no effect on the number of
paths, because each loop decides one condition for the whole list.

## calculate_score paths

For each problem, in order of minute, with w = number of non-Compile-Error wrong
attempts before the first Accepted:

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| S1 | S is empty | [] | solved 0, penalty 0 |
| S2 | first attempt is Accepted at minute m | (A, 3, Accepted) | solved 1, penalty m |
| S3 | w wrong attempts, then Accepted at m | (A, 2, WA), (A, 3, Accepted) | solved 1, penalty m + 20 * w |
| S4 | no Accepted for the problem | (A, 2, WA) | solved 0, penalty 0 |

Compile Error attempts are skipped and do not add to w.

## Concolic testing (run order)

1. Run 1, concrete input (S = [(1, WA)], i = 1, v = Accepted): path R6. Recorded conditions: S is a list, v valid, all keys present, id found, old != v.
2. Negate "old != v": v = "Wrong Answer": path R5.
3. Negate "id found": i = 5: path R4.
4. Negate "all keys present": S = [{"id": 1, "team": "t"}]: path R3b.
5. Negate "v valid": v = "Bad": path R2b.
6. Negate "S is a list": S = "x": path R1.

Every generated input is a test in `test_rejudge_symbolic_execution.py`.
