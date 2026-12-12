# Judge System for Programming Competitions (CO7095 – Project 21)

A backend judge system with a text menu: user accounts and teams, contests and problems,
submitting and automatically judging Python solutions, ICPC-style scoreboard with freeze,
statistics, CSV export and backups. Data is kept in a JSON text file (no database, no GUI).

GitHub: https://github.com/AM1481/A-judge-for-programming-competitions.

## Project layout

```
judge/                 application code
  users.py             Member A  - accounts, login, roles, teams        (A1-A9)
  contests.py          Member B  - contests, problems, test cases       (B1-B9)
  submissions.py       Member C  - submit, run, judge, rejudge, history (C1-C9)
  scoring.py           Member D  - score, penalty, ranking, freeze, difficulty (D3-D6, D9)
  storage.py           Member D  - save/load, CSV export, backup/restore (D1, D2, D7, D8)
  system.py            Group     - JudgeSystem facade used by the menu
main.py                text menu (run this to use the system)
check_member_a.py ...  quick manual checks, one per member (+ check_system.py)
run_tests.py           runs every Member D test package with coverage
make_evidence.py       re-runs all checks and tests and rebuilds evidence/
kk123/test/blackbox/<technique>/   black-box tests  (rename kk123 to your username)
kk123/test/whitebox/<technique>/   white-box tests, symbolic execution, concolic testing
docs/user_stories.md   36 user stories + non-functional requirements
docs/symbolic_execution.md  symbolic execution trees, path conditions, concolic iterations
docs/sprints.md        sprint 1 and 2 backlogs, issue mapping, burndown, branching rules
evidence/              outputs of every check and test run (start with EVIDENCE_GUIDE.md)
```

## 1. Unzip and open in PyCharm (Percy Gee lab or own computer)
1. Unzip the submission. Open PyCharm and choose **File → Open**. Select the project folder (the one that contains `main.py`) and click **Open**.
2. Set up the interpreter: **Settings → Project → Python Interpreter → Add Interpreter → Add Local Interpreter → Virtualenv → OK**. Use Python 3.10 or newer.
3. Open **Terminal** at the bottom of PyCharm and run:
   ```
   pip install -r requirements.txt
   ```
   The only extra package is `coverage`.

## 2. Run the program
```
python main.py
```
Or right-click `main.py` and choose **Run**. Choose **3** to load demo data, then **2** to log in.

| User | Password | Role |
|---|---|---|
| admin | Admin@123 | admin |
| judge1 | Judge@123 | judge |
| alice, bob, carol | Pass@1234 | contestant (alice+bob = team Alpha, carol = team Bravo) |

The demo contest `C1` is running. It has problems `P1` (Sum of Two) and `P2` (Reverse Word).
To submit a solution, log in as alice and choose 6. Enter `C1`, then `P1`, then `t`, type the code, and finish with a line containing only `END`:
```
a, b = map(int, input().split())
print(a + b)
END
```
The result is `AC (3/3 tests, 100.00 points)`. Data is saved in `data/judge_data.json`.

## 3. Run all tests with coverage (one command)
```
python run_tests.py
python run_tests.py --html      # also writes htmlcov/<technique>/index.html
```

## 4. Run one technique at a time
Replace `kk123` with your username folder. To run the tests:
```
python -m unittest discover -s kk123/test/blackbox/category_partition -t . -v
```
To measure coverage of that package:
```
python -m coverage run --branch --include=judge/scoring.py,judge/storage.py -m unittest discover -s kk123/test/blackbox/category_partition -t .
python -m coverage report -m
python -m coverage html          # open htmlcov/index.html in a browser
```
Technique folders:
- `blackbox/`: `category_partition`, `boundary_value`, `combinatorial`, `random_testing`
- `whitebox/`: `statement_coverage`, `branch_coverage`, `condition_coverage`, `path_coverage`, `symbolic_execution`, `concolic_testing`

In PyCharm you can also right-click any test folder and choose **Run 'Python tests in …'**. **More Run/Debug → Run with Coverage** shows the coverage.

## 5. Renaming the username folder
Right-click `kk123` and choose **Refactor → Rename**. Type your Leicester username (for example `ab123`). Nothing else needs to change.

## 6. Rebuild all the evidence
```
python make_evidence.py
```
This re-runs the five check scripts, a scripted demo of the text menu and all ten
test packages with coverage, and rewrites the files in `evidence/`
(see `evidence/EVIDENCE_GUIDE.md`). It needs `coverage` installed.

## 7. Sprints and user stories
The user stories, owners and story points are in `docs/user_stories.md`. Sprint 1 and
Sprint 2 (backlog, function paths, linked issues and branches, burndown) are in
`docs/sprints.md`.
