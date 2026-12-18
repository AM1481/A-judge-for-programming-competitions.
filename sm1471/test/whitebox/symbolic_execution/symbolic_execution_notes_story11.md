# Symbolic execution notes: allow_submission() (Story 11)

Symbols: u = user_id, now = time.monotonic(), W = time_window, M = max_submissions,
q = the user's deque of accepted times (oldest first), n = len(q) after purging.

## Symbolic execution tree

```
allow_submission(u)
 |
 while q is not empty and now - q[0] >= W:   (loop, removes q[0])
 |   0 iterations: q empty, or now - q[0] < W
 |   k iterations: the k oldest entries are expired
 |
 n >= M ?  ------ True ------> PATH A: return False (nothing appended)
 | False
 PATH B: append now, return True
```

## Path conditions and solved inputs

| Path | Path condition | Solved input (M = 2, W = 10) | Result |
|------|----------------|------------------------------|--------|
| 1 | q empty, so loop skipped, n = 0 < M | first call by a new user | True |
| 2 | q not empty, now - q[0] < W, n < M | one call, then another 5 s later | True |
| 3 | q not empty, now - q[0] < W, n >= M | two calls, then a third 5 s later | False |
| 4 | now - q[0] >= W for all entries, n becomes 0 < M | two calls, then a third 10 s later | True |
| 5 | some entries expired, rest fresh, n < M | M = 2, calls at 0 s and 4 s, third at 12 s | True |
| 6 | some entries expired, rest fresh, n >= M | M = 2, calls at 0 s and 4 s, third at 8 s | False |

The `while` loop can run any number of times (up to M), so the tree is finite
only up to M iterations. Tests cover 0, 1 and several iterations.

`M = 0` gives n = 0 >= 0 on the first call, so path 3 is taken with an empty queue
(always rejected).

## Concolic testing (run order)

1. Run 1, concrete input (M = 2, W = 10, new user): path 1. Condition recorded: q is empty.
2. Negate "q is empty": solver needs a user with history, so a second call at the same time: path 2.
3. Negate "n < M" on that path: a third call with n = 2 >= M: path 3.
4. Negate "now - q[0] < W": advance time by W, the entry expires: path 4.
5. Mix of expired and fresh entries: calls at 0 s and 4 s then 12 s: path 5, and 8 s: path 6.

Each generated input is a test in `test_ratelimiter_symbolic_execution.py`.
