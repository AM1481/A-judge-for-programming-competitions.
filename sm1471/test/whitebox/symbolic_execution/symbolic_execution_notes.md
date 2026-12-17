# Symbolic execution notes: register_team.py (Story 10)

Symbols: n, e, c = participant name, email, contest. t, l = team name and leader.
R = list of stored registrations. E(e) = "@" in e and "." in e.split("@")[-1].

## register_participant: symbolic execution tree

```
register_participant(n, e, c)
 |
 n == "" or e == "" or c == "" ?     -- True --> P1 "All fields are required"
 | False
 not E(e) ?                          -- True --> P2 "Invalid email address"
 | False
 some r in R: r.type == participant and lower(r.email) == lower(e)
              and lower(r.contest) == lower(c) ?
                                     -- True --> P3 "Participant already registered"
 | False
 P4 append {"id": len(R) + 1, ...}, save, "registered successfully"
```

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| P1 | n == "" or e == "" or c == "" | n = "" | error, nothing saved |
| P2 | all non-blank and not E(e) | e = "a@b" | error, nothing saved |
| P3 | all valid and a matching participant exists | e = "ann@x.com", c = "C1", R has it | error, count unchanged |
| P4 | all valid and no match | R = [], any valid input | saved with id 1 |

## register_team: symbolic execution tree

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| T1 | t == "" or l == "" or e == "" or c == "" | t = "" | error |
| T2 | all non-blank and not E(e) | e = "b@c" | error |
| T3 | valid and a team with same name and contest exists | t = "T1", c = "C1" | error |
| T4 | valid and no match | R = [] | saved with id 1 |

In T3 the `and` chain checks `type == "team"` first, so participants in R
(which have no `team_name` key) never reach the `team_name` lookup.

## load_registrations, view_registrations, main

| Path | Path condition | Result |
|------|----------------|--------|
| L1 | file does not exist | [] |
| L2 | file exists and holds valid JSON | the list |
| L3 | file exists and json fails or open fails | [] |
| V1 | R is empty | "No registrations found." |
| V2 | R not empty | one line per registration |
| M1-M4 | choice == "1", "2", "3", "4" | call the matching function, 4 exits |
| M5 | choice not in 1-4 | "Invalid choice" and the loop continues |

## Concolic testing (run order)

1. Run 1, concrete input ("Ann", "ann@x.com", "C1", R = []): path P4. Recorded conditions:
   n != "", e != "", c != "", E(e) true, no duplicate.
2. Negate n != "": solver gives n = "" , path P1.
3. Negate E(e) at the "@" check: e = "ann.x.com", path P2.
4. Negate E(e) at the dot check: e = "ann@xcom", path P2.
5. Negate "no duplicate": R contains the run 1 record, same input, path P3.

Each generated input is a test in `test_register_symbolic_execution.py`.
