# Symbolic execution notes: test case management (Story 14)

Functions: `_valid_cases(cases)`, `add_test_case(cases, input_data, expected_output, hidden)`, `remove_test_case(cases, case_id)`, `get_test_cases(cases, role)` in `sm1471/testcases.py`.

Symbols: C = cases, I = input_data, E = expected_output, H = hidden, N = case_id, R = role. Each element of C is c with fields c.id, c.input, c.expected, c.hidden.

## 1. `_valid_cases(C)` (helper used by all three functions)

```
_valid_cases(C)
 |
 C is not a list ?                                   -- True --> V1  False
 | False
 for each element c in C
 |   c is not a dict, or a key is missing ?          -- True --> V3 / V4  False
 |   c.id not an int, or a bool, or <= 0, or repeated ?  -- True --> V5 / V6 / V7 / V8  False
 |   c.input / c.expected not a str, or c.hidden not a bool ?  -- True --> V9  False
 | (loop ends)
 V2 (C is empty) / V10 (all elements valid)  True
```

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| V1 | C is not a list | C = ("x",) | False |
| V2 | C is a list and C is empty | C = [] | True |
| V3 | some c is not a dict | C = [[1, 2]] | False |
| V4 | some c is a dict with a key missing | C = [{"id":1,"input":"a","expected":"b"}] | False |
| V5 | c.id is not an int | C = [{id: 1.5, ...}] | False |
| V6 | c.id is a bool | c.id = True | False |
| V7 | c.id <= 0 | c.id = 0 | False |
| V8 | c.id repeated | ids 3 and 3 | False |
| V9 | a field has the wrong type | input = 0, or expected = 0, or hidden = None | False |
| V10 | every element passes every check | ids 1, 2, 9 | True |

## 2. `add_test_case(C, I, E, H)`

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| A1 | not valid(C) | C = None | (False, "Invalid cases") |
| A2 | valid(C) and I is not a str | I = 3 | (False, "Invalid input") |
| A3 | valid(C), I is a str and E is not a str | E = 3 | (False, "Invalid expected output") |
| A4 | valid(C), I and E are str, and E.strip() is empty | E = "\t" | (False, "Invalid expected output") |
| A5 | everything above passes and H is not a bool | H = "no" | (False, "Invalid hidden flag") |
| A6 | everything valid and C is empty | C = [] | (True, id = 1) |
| A7 | everything valid and C is not empty | C = [id 4] | (True, id = 5) |

## 3. `remove_test_case(C, N)`

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| B1 | not valid(C) | C = {} | (False, "Invalid cases") |
| B2 | valid(C) and N is not an int | N = "1" | (False, "Invalid id") |
| B3 | valid(C) and N is a bool | N = True | (False, "Invalid id") |
| B4 | valid(C), N is an int and N <= 0 | N = 0 | (False, "Invalid id") |
| B5 | N valid and no element has id N | C ids 1, 2 and N = 5 | (False, "Test case not found") |
| B6 | N valid and some element has id N | C ids 1, 2 and N = 1 | (True, list without id 1) |

## 4. `get_test_cases(C, R)`

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| G1 | not valid(C) | C = "x" | (False, "Invalid cases") |
| G2 | valid(C) and R not in ("admin", "participant") | R = "root" | (False, "Invalid role") |
| G3 | valid(C) and R = "admin" | R = "admin" | (True, all cases) |
| G4 | valid(C) and R = "participant" | R = "participant" | (True, only cases with hidden = False) |

## 5. Concolic runs (concrete values plus symbolic path conditions)

Each run starts with a concrete input, records the path condition, negates the last condition, and solves it for the next input.

**remove_test_case**

| Run | Concrete input | Path condition recorded | Result |
|-----|----------------|-------------------------|--------|
| 1 | C = ids 1, 2; N = 7 | valid(C), N is an int, N > 0, no element has id N | (False, "Test case not found") |
| 2 | negate the last condition: some element has id N, solve N = 2 | valid(C), N is an int, N > 0, some element has id N | (True, [id 1]) |
| 3 | negate "N > 0": solve N = -1 | valid(C), N is an int, N <= 0 | (False, "Invalid id") |

**add_test_case**

| Run | Concrete input | Path condition recorded | Result |
|-----|----------------|-------------------------|--------|
| 1 | C = [id 2]; I = "x"; E = "y"; H = False | all checks pass, C not empty | (True, new id 3) |
| 2 | negate "H is a bool": solve H = 5 | all checks up to H pass, H is not a bool | (False, "Invalid hidden flag") |
| 3 | negate "E not blank": solve E = "" | I is a str, E is a str, E.strip() is empty | (False, "Invalid expected output") |

**get_test_cases**

| Run | Concrete input | Path condition recorded | Result |
|-----|----------------|-------------------------|--------|
| 1 | cases (id 1 hidden, id 2 sample); R = "participant" | valid(C), R in ROLES, R != "admin" | (True, [id 2]) |
| 2 | negate "R != admin": solve R = "admin" | valid(C), R in ROLES, R = "admin" | (True, both cases) |

Every path above is covered by a test in `test_testcases_symbolic_execution.py` (named V1..V10, A1..A7, B1..B6, G1..G4 and the concolic runs).
