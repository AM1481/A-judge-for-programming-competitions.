# User Requirements – Judge System for Programming Competitions (CO7095 Project 21)

Story points are SUGGESTED starting values. Final values must come from the team's
Planning Poker session (keep screenshots as evidence). Each member: 37 points.

Roles: Admin/Organiser, Judge, Contestant.

## Member A – Accounts & Teams (judge/users.py)
| ID | Sprint | User story | Acceptance criteria | Function | SP |
|---|---|---|---|---|---|
| A1 | 1 | As a visitor, I want to register an account so I can take part in contests | Username 3–20 letters/digits/_ and unique; role defaults to contestant | register_user | 5 |
| A2 | 1 | As a user, I want my password strength checked so my account is safe | >=8 chars, upper, lower, digit, special; returns list of failed rules | validate_password | 3 |
| A3 | 1 | As a user, I want to log in so I can use the features for my role | Password stored as salted SHA-256; wrong user/password rejected | login | 5 |
| A4 | 2 | As an admin, I want accounts locked after 3 failed logins | 3rd failure locks; locked user cannot log in; admin can unlock | check_account_lock | 3 |
| A5 | 2 | As a user, I want to change my password | Old password must match; new passes A2; differs from old | change_password | 3 |
| A6 | 2 | As an admin, I want to change a user's role | Only admins; role in admin/judge/contestant; last admin cannot be demoted | change_role | 5 |
| A7 | 3 | As a contestant, I want to create a team and be its captain | Unique team name; creator not already in a team | create_team | 3 |
| A8 | 3 | As a captain, I want to add members to my team | Only captain; max 3 members; one team per user | add_team_member | 5 |
| A9 | 3 | As a captain, I want to remove a member | Only captain; removing captain passes the role on or deletes an empty team | remove_team_member | 5 |

## Member B – Contests & Problems (judge/contests.py)
| ID | Sprint | User story | Acceptance criteria | Function | SP |
|---|---|---|---|---|---|
| B1 | 1 | As an admin, I want to create a contest with a start time and duration | Unique name; duration 30–600 min; freeze <= duration; start in future | create_contest | 5 |
| B2 | 1 | As a user, I want to see if a contest is upcoming, running, frozen or ended | Status from start, duration, freeze and current time | get_contest_status | 3 |
| B3 | 1 | As an admin, I want to add problems to a contest | Title unique in contest; points 1–1000; time limit 1–10 s; only before end | add_problem | 5 |
| B4 | 2 | As an admin, I want to add sample and hidden test cases | Output not empty; at least 1 sample; max 50 tests | add_test_case | 3 |
| B5 | 2 | As an admin, I want to update a problem's time limit and points | Same ranges as B3; not after contest end | update_problem_limits | 3 |
| B6 | 2 | As a captain, I want to register my team for a contest | Not after end; not twice; team has >=1 member | register_team_for_contest | 5 |
| B7 | 3 | As a contestant, I want to view the problems | Hidden tests never shown to contestants; hidden before start | list_problems | 3 |
| B8 | 3 | As an admin, I want to delete a problem | Admin only; blocked if it has submissions | delete_problem | 5 |
| B9 | 3 | As an admin, I want to post announcements | 1–500 chars; only upcoming/running; time-stamped | post_announcement | 5 |

## Member C – Submissions & Judging (judge/submissions.py)
| ID | Sprint | User story | Acceptance criteria | Function | SP |
|---|---|---|---|---|---|
| C1 | 1 | As a contestant, I want my submission checked before judging | Contest running; team registered; language python; code 1–64 KB | validate_submission | 5 |
| C2 | 1 | As a judge, I want output compared with expected output | Modes: exact, ignore whitespace, float tolerance 1e-6 | compare_output | 5 |
| C3 | 1 | As a judge, I want each test run with a time limit | AC/WA/TLE/RE per test; separate process | run_test_case | 5 |
| C4 | 2 | As a contestant, I want an overall verdict and score | CE if it doesn't compile; first failing verdict; score via D3 | judge_submission | 5 |
| C5 | 2 | As a contestant, I want to submit a solution | Stores time, team, problem, code; judged immediately | submit_solution | 3 |
| C6 | 2 | As an admin, I want a cooldown between submissions | Same team+problem within 30 s rejected with seconds left | check_rate_limit | 3 |
| C7 | 3 | As a judge, I want identical resubmissions detected | SHA-256 of normalised code; duplicate rejected | detect_duplicate | 3 |
| C8 | 3 | As a judge, I want to rejudge a problem after fixing tests | Judge/admin only; returns number of changed verdicts | rejudge_problem | 5 |
| C9 | 3 | As a contestant, I want my team's submission history | Newest first; filter by problem; own team only (staff see all) | get_submission_history | 3 |

## Member D – Scoring & Storage (judge/scoring.py, judge/storage.py)
| ID | Sprint | User story | Acceptance criteria | Function | SP |
|---|---|---|---|---|---|
| D1 | 1 | As an admin, I want the system state saved to a text file | JSON; safe write via temp file; rejects bad state/path | save_state | 5 |
| D2 | 1 | As an admin, I want the saved state loaded and checked at start-up | Missing/empty -> empty state; corrupt/wrong version -> error; missing sections repaired | load_state | 5 |
| D3 | 1 | As a contestant, I want partial points for passed tests | AC full; CE 0; others proportional 2 dp; invalid input rejected | calculate_submission_score | 3 |
| D4 | 2 | As a contestant, I want ICPC penalty time | minute + 20 x wrong attempts before first AC; CE not counted; unsolved 0 | calculate_penalty | 3 |
| D5 | 2 | As a contestant, I want a ranked leaderboard with fair tie-breaks | solved desc, penalty asc, name; ties share rank (1,1,3) | rank_leaderboard | 5 |
| D6 | 2 | As an organiser, I want the scoreboard frozen in the last minutes | Contestants don't see post-freeze results; staff always; everyone after publish | is_visible_on_scoreboard | 5 |
| D7 | 3 | As an admin, I want results exported to CSV | Columns rank, team, solved, penalty, points; optional header | export_results_csv | 3 |
| D8 | 3 | As an admin, I want timestamped backups with clean-up, and restore | Keeps newest N; restores only a valid backup | create_backup, restore_backup | 5 |
| D9 | 3 | As an organiser, I want problems labelled by difficulty | Unattempted / Easy >=75% / Medium >=40% / Hard / Unsolved | classify_problem_difficulty | 3 |

Points per sprint: A 13/11/13, B 13/11/13, C 15/11/11, D 13/13/11.

## Non-functional requirements
- NFR1 Python only; text menu interface, no GUI.
- NFR2 Data in a serialised JSON text file; no database.
- NFR3 Opens and runs in PyCharm on Percy Gee lab machines; only extra package is `coverage`.
- NFR4 Passwords never stored in plain text.
- NFR5 Submitted programs run in a separate process limited by the time limit.
- NFR6 Average test coverage >= 85% per testing-technique package.
- NFR7 Every user story has a GitHub issue with a linked branch (never deleted).
