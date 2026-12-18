# Symbolic execution notes: score_submission() and calculate_ioi_scores() (Story 13)

## score_submission(passed, total, max_points)

Symbols: p = passed, t = total, m = max_points.

```
score_submission(p, t, m)
 |
 p is not an int or p is a bool ?                  -- True --> Q1  (False, "Invalid passed")
 | False
 t is not an int, or a bool, or t <= 0 ?           -- True --> Q2  (False, "Invalid total")
 | False
 p < 0 or p > t ?                                  -- True --> Q3  (False, "Invalid passed")
 | False
 m is not a number or m <= 0 ?                     -- True --> Q4  (False, "Invalid max points")
 | False
 Q5  (True, round(m * p / t, 2))
```

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| Q1 | p is not an int, or p is a bool | p = "1" | (False, "Invalid passed") |
| Q2 | p valid and (t not an int, or a bool, or t <= 0) | t = 0 | (False, "Invalid total") |
| Q3 | p, t valid and (p < 0 or p > t) | p = 3, t = 2 | (False, "Invalid passed") |
| Q4 | p, t valid, 0 <= p <= t and (m not a number or m <= 0) | m = 0 | (False, "Invalid max points") |
| Q5 | all valid | p = 1, t = 3, m = 10 | (True, 3.33) |

## calculate_ioi_scores(problems, submissions)

Symbols: G = problems, S = submissions, max(x) = the maximum points of problem x.

```
calculate_ioi_scores(G, S)
 |
 G is not a dict or G is empty ?                       -- True --> R1  "Invalid problems"
 | False
 some name is not a str or is blank ?                  -- True --> R2  "Invalid problems"
 | False
 some maximum is not a number or <= 0 ?               -- True --> R3  "Invalid problems"
 | False
 S is not a list ?                                     -- True --> R4  "Invalid submissions"
 | False
 some s is not a dict or lacks team, problem or points ? -- True --> R5 "Invalid submission"
 | False
 s.team is not a str or is blank ?                     -- True --> R6  "Invalid submission"
 | False
 s.problem not in G ?                                  -- True --> R7  "Unknown problem"
 | False
 s.points not a number, < 0 or > max(s.problem) ?      -- True --> R8  "Invalid points"
 | False
 keep the best score for (team, problem)               -- R9 to R12
 rank teams by total descending, then by name          -- R13
 return (True, rows)
```

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| R1 | G is not a dict, or G is empty | G = {} | (False, "Invalid problems") |
| R2 | G is a non-empty dict and a name is not a str or is blank | G = {" ": 5} | (False, "Invalid problems") |
| R3 | names fine and a maximum is not a number or <= 0 | G = {"A": 0} | (False, "Invalid problems") |
| R4 | G valid and S is not a list | S = 5 | (False, "Invalid submissions") |
| R5 | S is a list and some s is not a dict or lacks a key | S = [3] | (False, "Invalid submission") |
| R6 | s has all keys and s.team is not a str or blank | team = "" | (False, "Invalid submission") |
| R7 | team fine and s.problem not in G | problem = "Z" | (False, "Unknown problem") |
| R8 | problem known and points invalid | points = 11 with max 10 | (False, "Invalid points") |
| R9 | all valid and S is empty | S = [] | (True, []) |
| R10 | first score of a team on a problem | points = 4 | per_problem {"A": 4} |
| R11 | a later score is greater than the stored one | 4, then 9 | per_problem {"A": 9} |
| R12 | a later score is not greater | 9, then 4 | per_problem {"A": 9} |
| R13 | several teams | totals 5, 5, 9 | order: highest total first, ties by name |

All 18 paths are feasible. The loops over G and S do not multiply the paths,
because each loop decides one condition for the whole collection.

## Concolic testing (run order)

1. Run 1, concrete input S = [(red, A, 4), (red, A, 9)]: path R11. Recorded conditions: G valid, S is a list, entries valid, the second score is greater than the first.
2. Negate "second score is greater": S = [(red, A, 9), (red, A, 4)]: path R12.
3. Negate "points <= max": points = 11: path R8.
4. Negate "problem in G": problem = "Z": path R7.
5. Negate "S is a list": S = 5: path R4.

The matching tests are the `test_Q*`, `test_R*` and `test_concolic_run_*` tests in
`test_ioi_symbolic_execution.py`.
