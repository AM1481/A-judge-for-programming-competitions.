"""Quick manual check of the group integration (judge/system.py)."""
import os
import shutil
import tempfile
from datetime import datetime, timedelta

from judge import contests, submissions, users
from judge.system import JudgeSystem

folder = tempfile.mkdtemp()
data_file = os.path.join(folder, "data", "judge_data.json")
system = JudgeSystem(data_file, os.path.join(folder, "backups"))
state = system.state

users.register_user(state, "admin", "Admin@123", "admin")
for name, team in (("alice", "Alpha"), ("carol", "Bravo")):
    users.register_user(state, name, "Pass@1234")
    users.create_team(state, name, team)
created = datetime(2026, 12, 20, 9, 0)
start = datetime(2026, 12, 20, 10, 0)
cid = contests.create_contest(state, "admin", "Winter Cup", "2026-12-20 10:00", 180, 30, created)
pid = contests.add_problem(state, "admin", cid, "Sum of Two", "print a+b", 100, 1, created)
contests.add_test_case(state, "admin", pid, "1 2\n", "3\n", True)
contests.add_test_case(state, "admin", pid, "10 20\n", "30\n", False)
for captain, team in (("alice", "Alpha"), ("carol", "Bravo")):
    contests.register_team_for_contest(state, captain, cid, team, created)

good = "a, b = map(int, input().split())\nprint(a + b)\n"
submissions.submit_solution(state, "alice", cid, pid, "python", "print(3)\n", start + timedelta(minutes=10))
submissions.submit_solution(state, "alice", cid, pid, "python", good, start + timedelta(minutes=20))
submissions.submit_solution(state, "carol", cid, pid, "python", good, start + timedelta(minutes=160))


def show(title, rows):
    print(title, [(r["rank"], r["team"], r["solved"], r["penalty"], r["points"]) for r in rows])


show("Scoreboard for contestant (freeze hides Bravo):", system.scoreboard(cid, "alice"))
show("Scoreboard for admin (sees everything):     ", system.scoreboard(cid, "admin"))
system.publish_results("admin", cid)
show("Scoreboard for contestant after publishing: ", system.scoreboard(cid, "alice"))
print("Problem statistics:", [(r["title"], r["attempts"], r["accepted"], r["difficulty"])
                              for r in system.problem_statistics(cid)])

csv_path = os.path.join(folder, "results.csv")
print("CSV rows written:", system.export_csv(cid, csv_path))
with open(csv_path) as handle:
    print("CSV file:", handle.read().strip().replace("\n", " | "))

system.save()
print("Saved and reloaded users:", sorted(JudgeSystem(data_file).state["users"]))
backup = system.backup()
users.register_user(state, "mallory", "Pass@1234")
print("Users before restore:", sorted(state["users"]))
system.restore(os.path.basename(backup))
print("Users after restore: ", sorted(system.state["users"]))
shutil.rmtree(folder)