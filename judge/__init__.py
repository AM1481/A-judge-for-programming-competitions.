"""Judge System for Programming Competitions (CO7095 project 21).

Backend package. Modules:
    users.py        - Member A : accounts, login, roles, teams
    contests.py     - Member B : contests, problems, test cases, announcements
    submissions.py  - Member C : submitting, running and judging solutions
    scoring.py      - Member D : scores, penalties, ranking, freeze, statistics
    storage.py      - Member D : save/load, CSV export, backup/restore
    system.py       - Group    : JudgeSystem facade that ties the modules together
"""

class JudgeError(Exception):
    """Raised when a business rule of the judge system is broken."""
