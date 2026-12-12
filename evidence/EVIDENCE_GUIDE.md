# Evidence guide - Judge System (CO7095 Project 21)

Every file in this folder was produced by `python3 make_evidence.py`.

## Working software

- **MemberA_Accounts_Teams_Check.txt** (OK): Member A (accounts and teams). Shows registering users, password strength rules, login, the account locking after 3 wrong passwords, an admin unlocking it, changing password and role, and creating/joining/leaving a team.
- **MemberB_Contests_Problems_Check.txt** (OK): Member B (contests and problems). Shows a contest moving through upcoming, running, frozen and ended, adding problems and test cases, registering a team, hidden test cases staying hidden from contestants, deleting a problem and posting an announcement.
- **MemberC_Submissions_Judging_Check.txt** (OK): Member C (submitting and judging). Shows code being run against test cases and getting each possible result: correct (AC), wrong answer (WA), crash (RE), too slow (TLE) and syntax error (CE); partial points; the 30-second anti-spam wait; duplicate code detection; rejudging; and submission history.
- **Integration_Scoreboard_Freeze_Backup_Check.txt** (OK): All members working together. Shows the scoreboard with penalty time, the scoreboard freeze (contestants cannot see late results, the admin can, everyone can after publishing), problem difficulty statistics, CSV export, saving/loading the data file and restoring a backup.
- **MemberD_Scoring_Storage_Check.txt** (OK): Member D (scoring and storage) quick check. One example of each of the 9 functions: score, penalty, ranking, freeze, difficulty, save, load, CSV export, backup/restore.
- **App_TextMenu_DemoRun.txt**: the real program used through its text menu: demo data loaded, alice logs in and submits a correct solution (AC, 100 points), views the scoreboard, then the admin views problem statistics and exports the results to CSV (the CSV content is at the end of the file).

## Testing (Member D: judge/scoring.py and judge/storage.py)

For each technique there are two files: `..._TestResults.txt` (every test case by name and whether it passed) and `..._Coverage.txt` (how much of the code the tests ran: statements and branches). An HTML coverage report is in `coverage_html/<technique>/index.html`.

| Technique | Tests | Result | Coverage | What it means |
|---|---|---|---|---|
| BlackBox_CategoryPartition | 73 | PASS | 100.0% | Category partition: inputs are split into groups (valid, invalid, special) using only the user stories, and one test is written for each important combination. |
| BlackBox_BoundaryValue | 72 | PASS | 92.5% | Boundary values: every limit is tested just below, exactly on, and just above it (for example freeze starting at minute 240: minutes 239, 240, 241). |
| BlackBox_Combinatorial | 12 | PASS | 91.8% | Combinatorial (pairwise): tables where every pair of input values appears together at least once, catching bugs caused by two settings interacting. |
| BlackBox_RandomTesting | 18 | PASS | 93.9% | Random testing: hundreds of random inputs (fixed seed, so repeatable) checked against rules that must always be true, e.g. a score is never above the maximum points. |
| WhiteBox_StatementCoverage | 18 | PASS | 99.0% | Statement coverage: the smallest set of tests that makes every line of code run. |
| WhiteBox_BranchCoverage | 59 | PASS | 100.0% | Branch coverage: every if-decision (B1, B2, ... in the code) is made both True and False. |
| WhiteBox_ConditionCoverage | 48 | PASS | 98.3% | Condition coverage (MC/DC): in every if with 'and'/'or', each small condition is shown to change the result on its own. |
| WhiteBox_PathCoverage | 69 | PASS | 100.0% | Path coverage: every route through each function from start to end (loops run 0, 1 and 2 times). |
| WhiteBox_SymbolicExecution | 65 | PASS | 100.0% | Symbolic execution (research): inputs are treated as symbols, each route through the code gets a path condition, and each condition is solved to get a test input. Trees and conditions are in docs/symbolic_execution.md. |
| WhiteBox_ConcolicTesting | 9 | PASS | 100.0% | Concolic testing (research): run a real input, record the route it took, flip the last decision to get the next input, and repeat until every route is explored. |

**Total: 443 tests, all passed, average coverage 97.5%** (the brief's top band needs 85%). Full table: `Summary_All_Tests.txt`.

## Screenshots

Screenshots (.png) in this folder show the same outputs on the developer's own computer in PyCharm.
