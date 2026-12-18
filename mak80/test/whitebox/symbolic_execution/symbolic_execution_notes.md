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
