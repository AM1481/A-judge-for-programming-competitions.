"""Quick manual check of all Member C functions."""
from datetime import datetime, timedelta

from judge import JudgeError
from judge import contests, submissions, users
from judge.storage import empty_state

state = empty_state()
users.register_user(state, "admin", "Admin@123", "admin")
users.register_user(state, "alice", "Pass@1234")
users.create_team(state, "alice", "Alpha")
created = datetime(2026, 12, 20, 9, 0)
cid = contests.create_contest(state, "admin", "Winter Cup", "2026-12-20 10:00", 180, 30, created)
pid = contests.add_problem(state, "admin", cid, "Sum of Two", "print a+b", 100, 1, created)
contests.add_test_case(state, "admin", pid, "1 2\n", "3\n", True)
contests.add_test_case(state, "admin", pid, "10 20\n", "30\n", False)
contests.register_team_for_contest(state, "alice", cid, "Alpha", created)
now = datetime(2026, 12, 20, 10, 5)


def expect_error(label, func, *args):
    try:
        func(*args)
        print(label, "-> NO ERROR (unexpected)")
    except JudgeError as error:
        print(label, "->", error)


def submit(code, minutes_later):
    sid = submissions.submit_solution(state, "alice", cid, pid, "python", code,
                                      now + timedelta(minutes=minutes_later))
    return sid, state["submissions"][sid]["verdict"], state["submissions"][sid]["score"]


print("C1 valid submission belongs to team:",
      submissions.validate_submission(state, "alice", cid, pid, "python", "print(1)", now))
expect_error("C1 wrong language", submissions.validate_submission,
             state, "alice", cid, pid, "java", "x", now)
expect_error("C1 contest not started", submissions.validate_submission,
             state, "alice", cid, pid, "python", "x", created)

print("C2 exact match:", submissions.compare_output("3\n", "3\n", "exact"))
print("C2 extra spaces ignored:", submissions.compare_output(" 3 \n\n", "3\n", "whitespace"))
print("C2 float tolerance:", submissions.compare_output("0.3333333", "0.33333331", "float"))

print("C3 correct program:", submissions.run_test_case("print(sum(map(int, input().split())))",
                                                        "1 2\n", "3\n", 1))
print("C3 wrong answer:", submissions.run_test_case("print(0)", "1 2\n", "3\n", 1))
print("C3 runtime error:", submissions.run_test_case("print(1/0)", "", "3\n", 1))
print("C3 time limit:", submissions.run_test_case("while True: pass", "", "3\n", 1))

print("C4/C5 correct solution (id, verdict, score):",
      submit("a, b = map(int, input().split())\nprint(a + b)\n", 0))
print("C4/C5 half right (id, verdict, score):",
      submit("a, b = map(int, input().split())\nprint(3)\n", 1))
print("C4/C5 syntax error (id, verdict, score):", submit("print(\n", 2))

print("C6 seconds to wait 10s after last submit:",
      submissions.check_rate_limit(state, "Alpha", pid, now + timedelta(minutes=2, seconds=10)))
expect_error("C6 resubmit too fast", submissions.submit_solution,
             state, "alice", cid, pid, "python", "print(5)", now + timedelta(minutes=2, seconds=10))

print("C7 same code again is duplicate:",
      submissions.detect_duplicate(state, "Alpha", pid, "a, b = map(int, input().split())\nprint(a + b)\n\n"))
print("C7 new code is duplicate:", submissions.detect_duplicate(state, "Alpha", pid, "print(99)"))

hidden_test = state["problems"][pid]["test_cases"][1]
hidden_test["output"] = "31\n"          # a judge typed the hidden answer wrongly
print("C8 verdicts changed by the wrong test (S1 AC -> WA):",
      submissions.rejudge_problem(state, "admin", pid))
hidden_test["output"] = "30\n"          # the judge fixes it and rejudges
print("C8 verdicts changed after fixing it (S1 WA -> AC):",
      submissions.rejudge_problem(state, "admin", pid))
contests.add_test_case(state, "admin", pid, "0 0\n", "0\n", False)
print("C8 verdicts changed after adding a test:", submissions.rejudge_problem(state, "admin", pid))
expect_error("C8 contestant cannot rejudge", submissions.rejudge_problem, state, "alice", pid)

history = submissions.get_submission_history(state, "alice", cid)
print("C9 history newest first:", [(s["id"], s["verdict"], s["passed"], s["total"]) for s in history])