# Sprint records – Judge System (CO7095 Project 21)

> **Before submitting:** replace every `TBC` with your real dates and Planning Poker
> results. The planned dates below are only a template (two-week sprints). The
> marking checks that these match the GitHub Project board and commit history.

Story points come from `docs/user_stories.md` (37 points per member, 148 in total).
"Function" gives the full path required in the report.

## Mapping to the GitHub issues

| GitHub issue | User story(ies) | Status in code |
|---|---|---|
| #1 Create a contest with time window validation | B1 | Done |
| #2 login and registration | A1, A3 | Done |
| #3 Verdict engine | C3, C4 | Done |
| #4 ICPC-style penalty calculation | D4 | Done |
| #5 Add problems to a contest | B3 | Done |
| #6 Rejudge a submission and update scores | C8 | Done |
| #7 Submission history with filters | C9 | Done |
| #8 Export final results report | D7 | Done |
| #9 Save and load contest state to JSON | D1, D2 | Done |
| #10 Register teams or participants | A7, B6 | Done |
| #11 Submission rate limiting | C6 | Done |
| #12 Plagiarism similarity check | C7 | **Partly**: C7 detects identical code only, not similar code |
| #13 IOI-style partial scoring | D3 | Done |
| #14 Test case management, hidden vs sample | B4, B7 | Done |
| #15 Scoreboard freeze and unfreeze | D6 | Done |
| #16 Contest analytics | D9 | Done |
| #17 Clarification requests | B9 | **Partly**: one-way announcements only, contestants cannot ask |
| #18 Disqualify a participant and recompute rankings | – | **Not implemented** |

Stories with no issue yet (create one each, with a linked branch):
A2, A4, A5, A6, A8, A9, B2, B5, B8, C1, C2, C5, D5, D8.

---

## Sprint 1 – Core accounts, contests, judging and storage

| | |
|---|---|
| Planned dates | 03 Nov 2026 – 16 Nov 2026 (TBC) |
| Sprint goal | A user can register and log in, an admin can create a contest with problems, a submission can be checked and run against a test, and the state is saved to JSON. |
| Planned points | 54 (A 13, B 13, C 15, D 13) |

| ID | User story | Owner | Function (full path) | SP | Issue | Branch | Start | End |
|---|---|---|---|---|---|---|---|---|
| A1 | Register an account | Member A | `judge/users.py::register_user` | 5 | #2 | `A1-register-user` | TBC | TBC |
| A2 | Password strength check | Member A | `judge/users.py::validate_password` | 3 | new | `A2-validate-password` | TBC | TBC |
| A3 | Log in | Member A | `judge/users.py::login` | 5 | #2 | `A3-login` | TBC | TBC |
| B1 | Create a contest | Member B | `judge/contests.py::create_contest` | 5 | #1 | `B1-create-contest` | TBC | TBC |
| B2 | Contest status | Member B | `judge/contests.py::get_contest_status` | 3 | new | `B2-contest-status` | TBC | TBC |
| B3 | Add problems | Member B | `judge/contests.py::add_problem` | 5 | #5 | `B3-add-problem` | TBC | TBC |
| C1 | Validate a submission | Member C | `judge/submissions.py::validate_submission` | 5 | new | `C1-validate-submission` | TBC | TBC |
| C2 | Compare output | Member C | `judge/submissions.py::compare_output` | 5 | new | `C2-compare-output` | TBC | TBC |
| C3 | Run a test with a time limit | Member C | `judge/submissions.py::run_test_case` | 5 | #3 | `C3-run-test-case` | TBC | TBC |
| D1 | Save state to a text file | Member D | `judge/storage.py::save_state` | 5 | #9 | `D1-save-state` | TBC | TBC |
| D2 | Load and check state | Member D | `judge/storage.py::load_state` | 5 | #9 | `D2-load-state` | TBC | TBC |
| D3 | Partial points | Member D | `judge/scoring.py::calculate_submission_score` | 3 | #13 | `D3-submission-score` | TBC | TBC |

**Evidence:** `evidence/MemberA_Accounts_Teams_Check.txt` (A1–A3),
`evidence/MemberB_Contests_Problems_Check.txt` (B1–B3),
`evidence/MemberC_Submissions_Judging_Check.txt` (C1–C3),
`evidence/MemberD_Scoring_Storage_Check.txt` (D1–D3).

### Sprint 1 burndown (fill in "Actual" from the board)

Ideal line: 54 points burned evenly over 10 working days (5.4 per day).

| Working day | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Ideal remaining | 48.6 | 43.2 | 37.8 | 32.4 | 27.0 | 21.6 | 16.2 | 10.8 | 5.4 | 0 |
| Actual remaining | TBC | TBC | TBC | TBC | TBC | TBC | TBC | TBC | TBC | TBC |

**Velocity:** completed points at sprint end = TBC (planned 54).

### Sprint 1 review and retrospective (TBC)
- What went well:
- What to improve:
- Carried over to Sprint 2:

---

## Sprint 2 – Security rules, test cases, verdicts and ranking

| | |
|---|---|
| Planned dates | 17 Nov 2026 – 30 Nov 2026 (TBC) |
| Sprint goal | Accounts lock and roles can change, problems get sample/hidden tests and teams register, a full submission is judged with a cooldown, and teams are ranked with ICPC penalty and freeze. |
| Planned points | 46 (A 11, B 11, C 11, D 13) |

| ID | User story | Owner | Function (full path) | SP | Issue | Branch | Start | End |
|---|---|---|---|---|---|---|---|---|
| A4 | Lock after 3 failed logins | Member A | `judge/users.py::check_account_lock` (+ `unlock_account`) | 3 | new | `A4-account-lock` | TBC | TBC |
| A5 | Change password | Member A | `judge/users.py::change_password` | 3 | new | `A5-change-password` | TBC | TBC |
| A6 | Change a user's role | Member A | `judge/users.py::change_role` | 5 | new | `A6-change-role` | TBC | TBC |
| B4 | Sample and hidden test cases | Member B | `judge/contests.py::add_test_case` | 3 | #14 | `B4-add-test-case` | TBC | TBC |
| B5 | Update time limit and points | Member B | `judge/contests.py::update_problem_limits` | 3 | new | `B5-update-problem-limits` | TBC | TBC |
| B6 | Register a team for a contest | Member B | `judge/contests.py::register_team_for_contest` | 5 | #10 | `B6-register-team` | TBC | TBC |
| C4 | Overall verdict and score | Member C | `judge/submissions.py::judge_submission` | 5 | #3 | `C4-judge-submission` | TBC | TBC |
| C5 | Submit a solution | Member C | `judge/submissions.py::submit_solution` | 3 | new | `C5-submit-solution` | TBC | TBC |
| C6 | Cooldown between submissions | Member C | `judge/submissions.py::check_rate_limit` | 3 | #11 | `C6-rate-limit` | TBC | TBC |
| D4 | ICPC penalty time | Member D | `judge/scoring.py::calculate_penalty` | 3 | #4 | `D4-penalty` | TBC | TBC |
| D5 | Ranked leaderboard | Member D | `judge/scoring.py::rank_leaderboard` | 5 | new | `D5-rank-leaderboard` | TBC | TBC |
| D6 | Scoreboard freeze | Member D | `judge/scoring.py::is_visible_on_scoreboard` | 5 | #15 | `D6-scoreboard-freeze` | TBC | TBC |

**Evidence:** the same four member check files (A4–A6, B4–B6, C4–C6) and
`evidence/Integration_Scoreboard_Freeze_Backup_Check.txt` (D4–D6 working together:
penalty 40 for Alpha, Bravo hidden by the freeze until results are published).

### Sprint 2 burndown (fill in "Actual" from the board)

Ideal line: 46 points over 10 working days (4.6 per day).

| Working day | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Ideal remaining | 41.4 | 36.8 | 32.2 | 27.6 | 23.0 | 18.4 | 13.8 | 9.2 | 4.6 | 0 |
| Actual remaining | TBC | TBC | TBC | TBC | TBC | TBC | TBC | TBC | TBC | TBC |

**Velocity:** completed points at sprint end = TBC (planned 46).

### Sprint 2 review and retrospective (TBC)
- What went well:
- What to improve:
- Carried over to Sprint 3:

---

## Sprint 3 (still needed – the brief asks for at least 3 sprints)

Planned 48 points (A 13, B 13, C 11, D 11): A7–A9, B7–B9, C7–C9, D7–D9, as listed
in `docs/user_stories.md`. All of these are already in the code.

## Configuration management (one branch per story)

1. Create the issue in the GitHub Project, set the sprint, owner, story points and dates.
2. Create the branch from the issue ("Create a branch" in the issue sidebar), named as above.
3. Commit with the story ID in the message, e.g. `D4: count wrong attempts before first AC`.
4. Open a pull request that says `Closes #<issue>`, get one review from a teammate, merge.
5. **Do not delete the branch** after merging: the brief uses it as evidence.
