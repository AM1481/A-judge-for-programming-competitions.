# Symbolic Execution and Concolic Testing – Member D (scoring.py, storage.py)

Test code: `kk123/test/whitebox/symbolic_execution/` and `kk123/test/whitebox/concolic_testing/`
(rename `kk123` to your username).

## 1. Method

**Symbolic execution.** Every input is replaced by a symbol. At each decision `B#` (marked in the
source code) execution forks into a True and a False branch. The result is a binary **symbolic
execution tree**. Every leaf has a **path condition (PC)**: the conjunction of the branch conditions
on the way to it. Unsatisfiable PCs are pruned as infeasible. Each feasible PC is solved by hand to
get one concrete test input, and the symbolic output at the leaf is the expected result. Loops are
unrolled at most twice (bounded symbolic execution).

**Concolic testing.** Start from one concrete input, run it, and record the path constraint it
followed. Then negate the last unexplored constraint and solve it for the next input. Repeat until
every branch outcome has been negated. The helper `concolic_helper.run_concrete` records the
executed line numbers of each run, so every test proves that each iteration reached a new path.

Every symbolic test checks that (a) the solved input satisfies its own PC and no other PC (the
paths are disjoint), and (b) the real code returns the expected symbolic output.

## 2. Cyclomatic complexity (V(G) = decisions + 1; each `and`/`or` and each comprehension counts as a decision)

| Function | Decisions | V(G) | Symbolic paths |
|---|---|---|---|
| calculate_submission_score | B1–B7 (+1 `or`) | 9 | 8 |
| calculate_penalty | B1–B6 (+1 `or`) incl. loop | 8 | 9 (loop ≤ 2) |
| rank_leaderboard | B1–B6 (+3 `or`) incl. 2 loops | 10 | 6 (loops ≤ 2) |
| is_visible_on_scoreboard | B1–B7 (+2 `or`) | 10 | 8 |
| classify_problem_difficulty | B1–B8 (+3 `or`) | 12 | 9 |
| save_state | B1–B4 (+2 `or`/`and`, +2 comprehension) | 9 | 5 |
| load_state | B1–B7 (+1) incl. loop | 9 | 7 |
| export_results_csv | B1–B7 (+3 `or`/`and`, +2 comprehensions) | 13 | 5 |
| create_backup | B1–B5 (+4 `or`/`and`, +1 generator) | 11 | 5 |
| restore_backup | B1 (+ call to load_state) | 2 | 3 |
| empty_state | 1 comprehension | 2 | 1 (covered by every load/save test) |

## 3. Symbolic execution trees and path conditions

### 3.1 `calculate_submission_score(verdict=V, passed=P, total=T, max_points=M)`
VV = {AC, WA, TLE, RE, CE}

```
                         [B1] V ∉ VV ?
                  T /                  \ F
          P1 ValueError            [B2] T <= 0 ?
                                 T /           \ F
                          P2 ValueError     [B3] P < 0 ∨ P > T ?
                                          T /           \ F
                                   P3 ValueError     [B4] M <= 0 ?
                                                   T /        \ F
                                            P4 ValueError   [B5] V = CE ?
                                                          T /       \ F
                                                     P5 return 0.0  [B6] V = AC ?
                                                                  T /        \ F
                                                         [B7] P ≠ T ?     P8 return round(M·P/T, 2)
                                                       T /        \ F
                                                P6 ValueError   P7 return M
```

| Path | Path condition | Solved input (V,P,T,M) | Output |
|---|---|---|---|
| P1 | V∉VV | ("OK",1,2,10) | ValueError |
| P2 | V∈VV ∧ T≤0 | ("WA",0,0,10) | ValueError |
| P3 | V∈VV ∧ T>0 ∧ (P<0 ∨ P>T) | ("WA",3,2,10) | ValueError |
| P4 | V∈VV ∧ T>0 ∧ 0≤P≤T ∧ M≤0 | ("WA",1,2,0) | ValueError |
| P5 | … ∧ M>0 ∧ V=CE | ("CE",1,2,10) | 0.0 |
| P6 | … ∧ M>0 ∧ V=AC ∧ P≠T | ("AC",1,2,10) | ValueError |
| P7 | … ∧ M>0 ∧ V=AC ∧ P=T | ("AC",2,2,10) | 10.0 |
| P8 | … ∧ M>0 ∧ V∈{WA,TLE,RE} | ("TLE",1,2,10) | 5.0 = 10·1/2 |

### 3.2 `calculate_penalty(verdicts=L, solve_minute=S, contest_duration=D, penalty_per_wrong=W)`
The loop is unrolled for len(L) ≤ 2. `w` is the symbolic count of wrong attempts.

```
[B1] D <= 0 ? ──T── P1 ValueError
   F
[B2] W < 0 ? ──T── P2 ValueError
   F            w := 0
[B3] len(L) ≥ 1 ? ──F── P3 return 0
   T
[B4] L0 = AC ? ──T── [B5] S<0 ∨ S>D ? ──T── P4 ValueError
   F                         F── P5 return S + 0·W
[B6] L0 ≠ CE ?  (T: w := 1, F: w := 0)
[B3'] len(L) ≥ 2 ? ──F── P6 (L0=CE) return 0  /  P7 (L0≠CE) return 0
   T
[B4'] L1 = AC ? ──T── [B5'] 0≤S≤D ── P8 (L0≠CE) return S + 1·W
                                    P9 (L0=CE) return S + 0·W
```

| Path | Path condition | Solved input | Output |
|---|---|---|---|
| P1 | D≤0 | (["AC"],0,0,20) | ValueError |
| P2 | D>0 ∧ W<0 | (["AC"],0,60,-1) | ValueError |
| P3 | D>0 ∧ W≥0 ∧ len(L)=0 | ([],10,60,20) | 0 |
| P4 | … ∧ L0=AC ∧ (S<0 ∨ S>D) | (["AC"],70,60,20) | ValueError |
| P5 | … ∧ L0=AC ∧ 0≤S≤D | (["AC"],10,60,20) | 10 |
| P6 | … ∧ L=[CE] | (["CE"],10,60,20) | 0 |
| P7 | … ∧ len=1 ∧ L0∉{AC,CE} | (["WA"],10,60,20) | 0 |
| P8 | … ∧ L0∉{AC,CE} ∧ L1=AC ∧ 0≤S≤D | (["WA","AC"],10,60,20) | 30 = 10+1·20 |
| P9 | … ∧ L0=CE ∧ L1=AC ∧ 0≤S≤D | (["CE","AC"],10,60,20) | 10 |

### 3.3 `rank_leaderboard(entries=E)` (|E| ≤ 2; E0 = (s0,p0), E1 = (s1,p1))

```
[B1] |E| = 0 ? ──T── P1 return []
   F
[B3] E0 missing a key ? ──T── P2 ValueError
   F
[B4] s0<0 ∨ p0<0 ? ──T── P3 ValueError
   F
 |E| = 1 ? ──T── P4 [E0 rank 1]
   F  (E1 checked the same way, then sorted)
[B6] (s0,p0) ≠ (s1,p1) ? ──T── P5 ranks 1, 2
                        ──F── P6 ranks 1, 1 (tie, ordered by name)
```

| Path | Path condition | Solved input | Output |
|---|---|---|---|
| P1 | \|E\|=0 | [] | [] |
| P2 | \|E\|≥1 ∧ key missing in E0 | [{team:A}] | ValueError |
| P3 | keys ok ∧ (s0<0 ∨ p0<0) | [{A,-1,0}] | ValueError |
| P4 | \|E\|=1 ∧ valid | [{A,1,5}] | A rank 1 |
| P5 | \|E\|=2 ∧ valid ∧ (s0,p0)≠(s1,p1) | [{A,1,5},{B,2,9}] | B 1, A 2 |
| P6 | \|E\|=2 ∧ valid ∧ (s0,p0)=(s1,p1) | [{B,1,5},{A,1,5}] | A 1, B 1 |

### 3.4 `is_visible_on_scoreboard(minute=m, duration=D, freeze=F, role=R, published=Pub)`

```
[B1] D<=0 ? ─T─ P1 ValueError
[B2] F<0 ∨ F>D ? ─T─ P2 ValueError
[B3] m<0 ∨ m>D ? ─T─ P3 ValueError
[B4] R ∈ {admin, judge} ? ─T─ P4 True
[B5] Pub ? ─T─ P5 True
[B6] F = 0 ? ─T─ P6 True
[B7] m < D − F ? ─T─ P7 True
                 ─F─ P8 False   (each line's F branch continues to the next line)
```

| Path | Path condition | Solved input (m,D,F,R,Pub) | Output |
|---|---|---|---|
| P1 | D≤0 | (0,0,0,admin,F) | ValueError |
| P2 | D>0 ∧ (F<0 ∨ F>D) | (0,60,70,admin,F) | ValueError |
| P3 | D>0 ∧ 0≤F≤D ∧ (m<0 ∨ m>D) | (61,60,10,admin,F) | ValueError |
| P4 | valid ∧ R∈staff | (55,60,10,admin,F) | True |
| P5 | valid ∧ R∉staff ∧ Pub | (55,60,10,contestant,T) | True |
| P6 | valid ∧ R∉staff ∧ ¬Pub ∧ F=0 | (55,60,0,contestant,F) | True |
| P7 | … ∧ F≠0 ∧ m<D−F | (49,60,10,contestant,F) | True |
| P8 | … ∧ F≠0 ∧ m≥D−F | (50,60,10,contestant,F) | False |

### 3.5 `classify_problem_difficulty(accepted=A, total_attempts=N, solved_teams=S, total_teams=T)`

```
[B1] T<=0 ─T─ P1 ValueError
[B2] A<0 ∨ N<0 ∨ S<0 ─T─ P2 ValueError
[B3] A>N ─T─ P3 ValueError
[B4] S>T ∨ S>A ─T─ P4 ValueError
[B5] N=0 ─T─ P5 "Unattempted"
[B6] S/T ≥ 0.75 ─T─ P6 "Easy"
[B7] S/T ≥ 0.40 ─T─ P7 "Medium"
[B8] S > 0 ─T─ P8 "Hard"
           ─F─ P9 "Unsolved"
```

| Path | Path condition | Solved input (A,N,S,T) | Output |
|---|---|---|---|
| P1 | T≤0 | (0,0,0,0) | ValueError |
| P2 | T>0 ∧ (A<0 ∨ N<0 ∨ S<0) | (0,-1,0,4) | ValueError |
| P3 | … ∧ A>N | (3,2,0,4) | ValueError |
| P4 | … ∧ A≤N ∧ (S>T ∨ S>A) | (1,2,2,4) | ValueError |
| P5 | valid ∧ N=0 | (0,0,0,4) | Unattempted |
| P6 | valid ∧ N≠0 ∧ S/T≥0.75 | (3,5,3,4) | Easy |
| P7 | valid ∧ N≠0 ∧ 0.40≤S/T<0.75 | (2,5,2,4) | Medium |
| P8 | valid ∧ N≠0 ∧ S/T<0.40 ∧ S>0 | (1,5,1,4) | Hard |
| P9 | valid ∧ N≠0 ∧ S=0 | (0,5,0,4) | Unsolved |

### 3.6 Storage functions (symbols also describe the file system)

**save_state(St, Fp).** Dct = St is a dict; Str = Fp is a string ending in .json; K = all 5 sections are in St; Dir = the folder part is non-empty and missing.

| Path | PC | Output |
|---|---|---|
| P1 | ¬Dct | TypeError |
| P2 | Dct ∧ ¬Str | ValueError |
| P3 | Dct ∧ Str ∧ ¬K | ValueError |
| P4 | Dct ∧ Str ∧ K ∧ Dir | folder created, file written, returns len > 0 |
| P5 | Dct ∧ Str ∧ K ∧ ¬Dir | file written, returns len > 0 |

**load_state(Fp).** X = file exists; B = content is blank; J = valid JSON; Dct = the payload and payload["data"] are dicts; Ver = version is 1; K = set of sections present.

| Path | PC | Output |
|---|---|---|
| P1 | ¬X | empty state |
| P2 | X ∧ B | empty state |
| P3 | X ∧ ¬B ∧ ¬J | StorageError |
| P4 | … ∧ J ∧ ¬Dct | StorageError |
| P5 | … ∧ Dct ∧ ¬Ver | StorageError |
| P6 | … ∧ Ver ∧ K = all | data unchanged |
| P7 | … ∧ Ver ∧ K ≠ all | missing sections added as {} |

**export_results_csv(R, Fp, H).** Csv = path ends in .csv; Lst = R is a list; Cols = every row has the 5 columns; n = len(R); Dir = folder missing; H = header flag.

| Path | PC | Output |
|---|---|---|
| P1 | ¬Csv | ValueError |
| P2 | Csv ∧ ¬Lst | TypeError |
| P3 | Csv ∧ Lst ∧ n≥1 ∧ ¬Cols | ValueError |
| P4 | Csv ∧ Lst ∧ n=0 ∧ ¬Dir ∧ H | 0 (header line only) |
| P5 | Csv ∧ Lst ∧ n=1 ∧ Cols ∧ Dir ∧ ¬H | 1 (one data line) |

**create_backup(Src, Dir, Mx, Ts).** X = source exists; I = Mx is an int ≥ 1; Ts = only digits and underscores; k = number of backups after the copy.

| Path | PC | Output |
|---|---|---|
| P1 | ¬X | StorageError |
| P2 | X ∧ ¬I | ValueError |
| P3 | X ∧ I ∧ ¬Ts | ValueError |
| P4 | X ∧ I ∧ Ts ∧ k ≤ Mx | new path, nothing deleted |
| P5 | X ∧ I ∧ Ts ∧ k = Mx+1 | new path, oldest deleted (loop once) |

**restore_backup(Bk, Tg).** X = the backup exists; V = load_state(Bk) succeeds.

| Path | PC | Output |
|---|---|---|
| P1 | ¬X | StorageError |
| P2 | X ∧ ¬V | StorageError |
| P3 | X ∧ V | Tg |

## 4. Concolic iterations (example: `classify_problem_difficulty`)

| Iter | Concrete input (A,N,S,T) | Observed path constraint | Negated for next input |
|---|---|---|---|
| 1 | (2,10,2,8) | valid ∧ N≠0 ∧ S/T<0.40 ∧ S>0 → Hard | S>0 |
| 2 | (2,10,0,8) | … ∧ S=0 → Unsolved | S/T<0.40 |
| 3 | (5,10,4,8) | … ∧ 0.40≤S/T<0.75 → Medium | S/T<0.75 |
| 4 | (7,10,6,8) | … ∧ S/T≥0.75 → Easy | N≠0 |
| 5 | (0,0,0,8) | N=0 → Unattempted | S≤A |
| 6 | (1,10,2,8) | S>A → ValueError | A≤N |
| 7 | (11,10,2,8) | A>N → ValueError | counts ≥ 0 |
| 8 | (-1,10,2,8) | A<0 → ValueError | T>0 |
| 9 | (1,10,1,0) | T≤0 → ValueError | (all negated, stop) |

All 9 iterations produce 9 different line traces, so every path was reached. The iteration tables for
the other functions are in `test_concolic_testing.py`, with each row's note giving the observed
constraint and the negated one.

## 5. Results

| Package | Tests | Passed | Coverage (statement + branch, scoring.py + storage.py) |
|---|---|---|---|
| symbolic_execution | 65 | 65 | 100% |
| concolic_testing | 9 test methods / 65 iterations | all | 100% |