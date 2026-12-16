# Symbolic execution notes: judge() in verdict.py (Story 3)

Symbols: c = compiled, r = runtime, L = time_limit, x = exit_code,
o = output, e = expected. N(s) = s with all whitespace collapsed.

## Symbolic execution tree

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

## Path conditions and solutions

| Path | Path condition | Solved inputs | Verdict |
|---|---|---|---|
| 1 | not c | c = False | Compile Error |
| 2 | c and r > L | c = True, r = 2, L = 1 | Time Limit Exceeded |
| 3 | c and r <= L and x != 0 | r = 1, L = 1, x = 1 | Runtime Error |
| 4 | c and r <= L and x == 0 and o == e | o = e = "a" | Accepted |
| 5 | c and r <= L and x == 0 and o != e and N(o) == N(e) | o = "a  b", e = "a b" | Presentation Error |
| 6 | c and r <= L and x == 0 and o != e and N(o) != N(e) | o = "a", e = "b" | Wrong Answer |

All 6 paths are feasible and there are no loops, so the tree is complete.

## Concolic testing (run order)

1. Run 1, concrete input (c=T, r=0, x=0, o="a", e="a", L=1): path 4. Last condition: o == e.
2. Negate o == e: need o != e, N(o) != N(e). Solver gives e = "b": path 6.
3. Negate N(o) != N(e): need N(o) == N(e). Solver gives o = "a b", e = "a  b": path 5.
4. Negate x == 0: need x != 0. Solver gives x = 3: path 3.
5. Negate r <= L: need r > L. Solver gives r = 9: path 2.
6. Negate c: need c = False: path 1.

All six paths are reached in six runs.
