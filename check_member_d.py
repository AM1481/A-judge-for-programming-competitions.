"""Quick manual check of all Member D functions (run: right-click > Run)."""
import os
import tempfile

from judge.scoring import (calculate_submission_score, calculate_penalty, rank_leaderboard,
                           is_visible_on_scoreboard, classify_problem_difficulty)
from judge.storage import (empty_state, save_state, load_state, export_results_csv,
                           create_backup, restore_backup)

print("D3 score (WA, 3 of 4 tests, 100 pts):", calculate_submission_score("WA", 3, 4, 100))
print("D4 penalty (WA, CE, AC at minute 45):", calculate_penalty(["WA", "CE", "AC"], 45, 300))
print("D5 ranking:", rank_leaderboard([
    {"team": "b", "solved": 2, "penalty": 50},
    {"team": "a", "solved": 2, "penalty": 50},
    {"team": "c", "solved": 3, "penalty": 90}]))
print("D6 visible during freeze:", is_visible_on_scoreboard(250, 300, 60, "contestant", False))
print("D9 difficulty:", classify_problem_difficulty(5, 10, 3, 10))

folder = tempfile.mkdtemp()
data_file = os.path.join(folder, "data", "judge_data.json")
print("D1 saved chars:", save_state(empty_state(), data_file))
print("D2 loaded:", load_state(data_file))
rows = rank_leaderboard([{"team": "a", "solved": 1, "penalty": 5, "points": 100}])
print("D7 csv rows:", export_results_csv(rows, os.path.join(folder, "results.csv")))
for stamp in ("20261211", "20261212", "20261213"):
    backup = create_backup(data_file, os.path.join(folder, "backups"), 2, stamp)
print("D8 backups kept:", sorted(os.listdir(os.path.join(folder, "backups"))))
print("D8 restored to:", restore_backup(backup, data_file))
