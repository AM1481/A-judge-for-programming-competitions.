"""Quick manual check of all Member B functions (right-click > Run)."""
from datetime import datetime

from judge import JudgeError
from judge.contests import (create_contest, get_contest_status, add_problem, add_test_case,
                            update_problem_limits, register_team_for_contest, list_problems,
                            delete_problem, post_announcement)
from judge.storage import empty_state

# Member A builds users and teams properly; here we create them by hand.
state = empty_state()
state["users"]["admin"] = {"role": "admin"}
state["users"]["alice"] = {"role": "contestant"}
state["teams"]["TeamAlpha"] = {"captain": "alice", "members": ["alice"]}

before = datetime(2026, 12, 20, 9, 0)    # before the contest
during = datetime(2026, 12, 20, 10, 30)  # contest running
frozen = datetime(2026, 12, 20, 12, 30)  # last 60 minutes
after = datetime(2026, 12, 20, 14, 0)    # contest over

cid = create_contest(state, "admin", "Winter Cup", "2026-12-20 10:00", 180, 60, before)
print("B1 contest created:", cid)
print("B2 status:", [get_contest_status(state["contests"][cid], t) for t in (before, during, frozen, after)])

pid = add_problem(state, "admin", cid, "Sum of Two", "Read a and b, print a+b", 100, 2, before)
print("B3 problem created:", pid)
add_test_case(state, "admin", pid, "1 2\n", "3\n", True)
print("B4 test cases:", add_test_case(state, "admin", pid, "10 20\n", "30\n", False))
print("B5 new limits:", update_problem_limits(state, "admin", pid, before, time_limit=3)["time_limit"])
print("B6 registered teams:", register_team_for_contest(state, "alice", cid, "TeamAlpha", before))
print("B7 alice sees before start:", list_problems(state, cid, "alice", before))
print("B7 alice sees tests during:", list_problems(state, cid, "alice", during)[0]["test_cases"])
print("B9 announcements:", post_announcement(state, "admin", cid, "Problem A clarified", during))

spare = add_problem(state, "admin", cid, "Spare", "", 50, 1, during)
print("B8 deleted:", delete_problem(state, "admin", spare))

try:
    create_contest(state, "alice", "Hack Cup", "2026-12-25 10:00", 120, 0, before)
except JudgeError as error:
    print("Rule check (contestant cannot create contest):", error)
