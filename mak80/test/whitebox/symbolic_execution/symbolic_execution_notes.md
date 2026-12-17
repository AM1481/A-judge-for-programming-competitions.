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
