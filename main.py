"""Text-based front end for the Judge System (run: python3 main.py)."""

from datetime import datetime

from judge import JudgeError
from judge import contests, submissions, users
from judge.storage import StorageError
from judge.system import JudgeSystem, demo_times
from judge.contests import TIME_FORMAT


def now():
    return datetime.now().replace(microsecond=0)


def ask(prompt):
    return input(prompt).strip()


def ask_int(prompt):
    value = ask(prompt)
    try:
        return int(value)
    except ValueError:
        raise JudgeError("please enter a whole number")


def read_source():
    choice = ask("Load code from a file path (f) or type it (t)? ")
    if choice.lower() == "f":
        with open(ask("Path to .py file: "), encoding="utf-8") as handle:
            return handle.read()
    print("Type your Python code. Finish with a line containing only END")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines) + "\n"


def show_table(rows, columns):
    if not rows:
        print("  (nothing to show)")
        return
    print("  " + " | ".join(columns))
    for row in rows:
        print("  " + " | ".join(str(row[c]) for c in columns))


def pick_contest(system):
    for cid, contest in system.state["contests"].items():
        print("  %s  %s  (%s)" % (cid, contest["name"], contests.get_contest_status(contest, now())))
    return ask("Contest id: ")


def load_demo(system):
    state = system.state
    if "admin" in state["users"]:
        print("Demo data already loaded.")
        return
    users.register_user(state, "admin", "Admin@123", "admin")
    users.register_user(state, "judge1", "Judge@123", "judge")
    for name in ("alice", "bob", "carol"):
        users.register_user(state, name, "Pass@1234")
    users.create_team(state, "alice", "Alpha")
    users.add_team_member(state, "alice", "Alpha", "bob")
    users.create_team(state, "carol", "Bravo")
    start, created = demo_times(now())
    cid = contests.create_contest(state, "admin", "Demo Contest", start.strftime(TIME_FORMAT),
                                  180, 30, created)
    pid = contests.add_problem(state, "admin", cid, "Sum of Two",
                               "Read two integers a and b on one line and print a+b.", 100, 2, now())
    contests.add_test_case(state, "admin", pid, "1 2\n", "3\n", True)
    contests.add_test_case(state, "admin", pid, "-5 10\n", "5\n", False)
    contests.add_test_case(state, "admin", pid, "1000000 2000000\n", "3000000\n", False)
    pid2 = contests.add_problem(state, "admin", cid, "Reverse Word",
                                "Read one word and print it reversed.", 50, 1, now())
    contests.add_test_case(state, "admin", pid2, "abc\n", "cba\n", True)
    contests.add_test_case(state, "admin", pid2, "racecar\n", "racecar\n", False)
    for team in ("Alpha", "Bravo"):
        contests.register_team_for_contest(state, "admin", cid, team, now())
    system.save()
    print("Demo loaded. Users: admin/Admin@123, judge1/Judge@123, alice|bob|carol/Pass@1234")
    print("Contest %s is running. Problems %s and %s." % (cid, pid, pid2))


# ---------------------------------------------------------------------------
# Menus
# ---------------------------------------------------------------------------
def staff_menu(system, username):
    role = system.role_of(username)
    while True:
        print("\n=== %s menu (%s) ===" % (role.title(), username))
        print(" 1 Create contest          2 Add problem          3 Add test case")
        print(" 4 Update problem limits   5 Register team        6 List problems")
        print(" 7 Delete problem          8 Post announcement    9 Scoreboard")
        print("10 Problem statistics     11 Rejudge problem     12 All submissions")
        print("13 Publish results        14 Export CSV          15 Backup data")
        print("16 Restore backup         17 Change user role    18 Unlock account")
        print(" 0 Logout")
        choice = ask("> ")
        if choice == "0":
            return
        try:
            staff_action(system, username, choice)
            system.save()
        except (JudgeError, StorageError, ValueError, OSError, KeyError) as error:
            print("Error:", error)


def staff_action(system, username, choice):
    state = system.state
    if choice == "1":
        cid = contests.create_contest(state, username, ask("Name: "),
                                      ask("Start (YYYY-MM-DD HH:MM): "), ask_int("Duration (min): "),
                                      ask_int("Freeze last N minutes: "), now())
        print("Created", cid)
    elif choice == "2":
        pid = contests.add_problem(state, username, pick_contest(system), ask("Title: "),
                                   ask("Statement: "), ask_int("Points: "),
                                   ask_int("Time limit (s): "), now())
        print("Created", pid)
    elif choice == "3":
        pid = ask("Problem id: ")
        input_text = ask("Input (use \\n for new lines): ").replace("\\n", "\n") + "\n"
        output = ask("Expected output (use \\n): ").replace("\\n", "\n") + "\n"
        count = contests.add_test_case(state, username, pid, input_text, output,
                                       ask("Sample? (y/n): ").lower() == "y")
        print("Problem now has", count, "test cases")
    elif choice == "4":
        time_limit = ask("New time limit (blank = keep): ")
        points = ask("New points (blank = keep): ")
        contests.update_problem_limits(state, username, ask("Problem id: "), now(),
                                       int(time_limit) if time_limit else None,
                                       int(points) if points else None)
        print("Updated")
    elif choice == "5":
        print("Teams now registered:", contests.register_team_for_contest(
            state, username, pick_contest(system), ask("Team name: "), now()))
    elif choice == "6":
        for problem in contests.list_problems(state, pick_contest(system), username, now()):
            print("  %s %s (%d pts, %ds, %d tests)" % (problem["id"], problem["title"],
                  problem["max_points"], problem["time_limit"], len(problem["test_cases"])))
    elif choice == "7":
        contests.delete_problem(state, username, ask("Problem id: "))
        print("Deleted")
    elif choice == "8":
        contests.post_announcement(state, username, pick_contest(system), ask("Message: "), now())
        print("Posted")
    elif choice == "9":
        show_table(system.scoreboard(pick_contest(system), username),
                   ("rank", "team", "solved", "penalty", "points"))
    elif choice == "10":
        show_table(system.problem_statistics(pick_contest(system)),
                   ("problem", "title", "attempts", "accepted", "solved_teams", "difficulty"))
    elif choice == "11":
        print("Verdicts changed:", submissions.rejudge_problem(state, username, ask("Problem id: ")))
    elif choice == "12":
        show_table(submissions.get_submission_history(state, username, pick_contest(system)),
                   ("id", "time", "team", "problem_id", "verdict", "passed", "total", "score"))
    elif choice == "13":
        system.publish_results(username, pick_contest(system))
        print("Results published")
    elif choice == "14":
        cid = pick_contest(system)
        path = ask("CSV file name (e.g. results.csv): ")
        print("Rows written:", system.export_csv(cid, path))
    elif choice == "15":
        print("Backup saved to", system.backup())
    elif choice == "16":
        for name in system.list_backups():
            print(" ", name)
        system.restore(ask("Backup file name: "))
        print("Restored")
    elif choice == "17":
        users.change_role(state, username, ask("Username: "), ask("New role: "))
        print("Role changed")
    elif choice == "18":
        users.unlock_account(state, username, ask("Username: "))
        print("Unlocked")
    else:
        print("Unknown option")


def contestant_menu(system, username):
    while True:
        team = system.state["users"][username]["team"]
        print("\n=== Contestant menu (%s, team: %s) ===" % (username, team))
        print("1 Create team     2 Add team member   3 Remove team member")
        print("4 Register team   5 View problems     6 Submit solution")
        print("7 My submissions  8 Scoreboard        9 Announcements")
        print("10 Change password                     0 Logout")
        choice = ask("> ")
        if choice == "0":
            return
        try:
            contestant_action(system, username, choice)
            system.save()
        except (JudgeError, StorageError, ValueError, OSError, KeyError) as error:
            print("Error:", error)


def contestant_action(system, username, choice):
    state = system.state
    team = state["users"][username]["team"]
    if choice == "1":
        print("Created team", users.create_team(state, username, ask("Team name: ")))
    elif choice == "2":
        print("Members:", users.add_team_member(state, username, team, ask("Username to add: ")))
    elif choice == "3":
        users.remove_team_member(state, username, team, ask("Username to remove: "))
        print("Removed")
    elif choice == "4":
        print("Teams registered:", contests.register_team_for_contest(
            state, username, pick_contest(system), team, now()))
    elif choice == "5":
        for problem in contests.list_problems(state, pick_contest(system), username, now()):
            print("\n%s - %s (%d points, %ds)" % (problem["id"], problem["title"],
                  problem["max_points"], problem["time_limit"]))
            print("  " + problem["statement"])
            for test in problem["test_cases"]:
                print("  sample input:", repr(test["input"]), " output:", repr(test["output"]))
    elif choice == "6":
        cid = pick_contest(system)
        pid = ask("Problem id: ")
        sid = submissions.submit_solution(state, username, cid, pid, "python", read_source(), now())
        sub = state["submissions"][sid]
        print("%s: %s  (%d/%d tests, %.2f points)" % (sid, sub["verdict"], sub["passed"],
              sub["total"], sub["score"]))
    elif choice == "7":
        show_table(submissions.get_submission_history(state, username, pick_contest(system)),
                   ("id", "time", "problem_id", "verdict", "passed", "total", "score"))
    elif choice == "8":
        show_table(system.scoreboard(pick_contest(system), username),
                   ("rank", "team", "solved", "penalty", "points"))
    elif choice == "9":
        for note in system.get_contest(pick_contest(system))["announcements"]:
            print("  [%s] %s: %s" % (note["time"], note["author"], note["message"]))
    elif choice == "10":
        users.change_password(state, username, ask("Old password: "), ask("New password: "))
        print("Password changed")
    else:
        print("Unknown option")


def main():
    try:
        system = JudgeSystem()
    except StorageError as error:
        print("Cannot load data file:", error)
        return
    print("Judge System for Programming Competitions")
    while True:
        print("\n1 Register   2 Login   3 Load demo data   0 Exit")
        try:
            choice = ask("> ")
            if choice == "1":
                users.register_user(system.state, ask("Username: "), ask("Password: "))
                system.save()
                print("Registered. You can log in now.")
            elif choice == "2":
                name = ask("Username: ")
                role = users.login(system.state, name, ask("Password: "))
                system.save()
                if role in ("admin", "judge"):
                    staff_menu(system, name)
                else:
                    contestant_menu(system, name)
            elif choice == "3":
                load_demo(system)
            elif choice == "0":
                system.save()
                print("Goodbye")
                return
        except (JudgeError, StorageError) as error:
            system.save()
            print("Error:", error)
        except (EOFError, KeyboardInterrupt):
            system.save()
            print("\nGoodbye")
            return


if __name__ == "__main__":
    main()