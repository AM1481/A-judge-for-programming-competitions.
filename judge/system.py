"""Group integration - the JudgeSystem facade used by the text menu (main.py)."""

import os
from datetime import datetime, timedelta

from judge import JudgeError
from judge.contests import TIME_FORMAT, _parse_time
from judge.scoring import (VALID_VERDICTS, calculate_penalty, classify_problem_difficulty,
                           is_visible_on_scoreboard, rank_leaderboard)
from judge.storage import (create_backup, export_results_csv, load_state, restore_backup,
                           save_state)


class JudgeSystem:
    def __init__(self, data_file=os.path.join("data", "judge_data.json"), backup_dir="backups"):
        self.data_file = data_file
        self.backup_dir = backup_dir
        self.state = load_state(data_file)

    def save(self):
        save_state(self.state, self.data_file)

    def role_of(self, username):
        user = self.state["users"].get(username)
        return user["role"] if user else "contestant"

    def submission_minute(self, contest, submission):
        start = _parse_time(contest["start"])
        moment = datetime.strptime(submission["time"], TIME_FORMAT + ":%S")
        minute = int((moment - start).total_seconds() // 60)
        return max(0, min(minute, contest["duration"]))

    def get_contest(self, contest_id):
        """Return the contest, or raise JudgeError if the id is unknown."""
        contest = self.state["contests"].get(contest_id)
        if contest is None:
            raise JudgeError("unknown contest: " + str(contest_id))
        return contest

    def scoreboard(self, contest_id, viewer):
        """Ranked ICPC scoreboard as ``viewer`` is allowed to see it."""
        contest = self.get_contest(contest_id)
        role = self.role_of(viewer)
        entries = []
        for team in contest["teams"]:
            solved, penalty, points = 0, 0, 0.0
            for problem_id in contest["problems"]:
                subs = [s for s in self.state["submissions"].values()
                        if s["team"] == team and s["problem_id"] == problem_id
                        and s["verdict"] in VALID_VERDICTS]
                subs.sort(key=lambda s: s["time"])
                verdicts, solve_minute, best = [], None, 0.0
                for sub in subs:
                    minute = self.submission_minute(contest, sub)
                    if not is_visible_on_scoreboard(minute, contest["duration"],
                                                    contest["freeze_minutes"], role,
                                                    contest["results_published"]):
                        continue
                    verdicts.append(sub["verdict"])
                    best = max(best, sub["score"])
                    if sub["verdict"] == "AC" and solve_minute is None:
                        solve_minute = minute
                if solve_minute is not None:
                    solved += 1
                    penalty += calculate_penalty(verdicts, solve_minute, contest["duration"])
                points += best
            entries.append({"team": team, "solved": solved, "penalty": penalty,
                            "points": round(points, 2)})
        return rank_leaderboard(entries)

    def problem_statistics(self, contest_id):
        contest = self.get_contest(contest_id)
        total_teams = len(contest["teams"])
        rows = []
        for problem_id in contest["problems"]:
            subs = [s for s in self.state["submissions"].values()
                    if s["problem_id"] == problem_id and s["verdict"] in VALID_VERDICTS]
            accepted = [s for s in subs if s["verdict"] == "AC"]
            solved_teams = len({s["team"] for s in accepted})
            label = (classify_problem_difficulty(len(accepted), len(subs), solved_teams,
                                                 total_teams) if total_teams else "No teams")
            rows.append({"problem": problem_id, "title": self.state["problems"][problem_id]["title"],
                         "attempts": len(subs), "accepted": len(accepted),
                         "solved_teams": solved_teams, "difficulty": label})
        return rows

    def publish_results(self, admin, contest_id):
        if self.role_of(admin) != "admin":
            raise JudgeError("only an admin can publish results")
        self.get_contest(contest_id)["results_published"] = True

    def export_csv(self, contest_id, file_path):
        rows = self.scoreboard(contest_id, self._any_admin())   # full, unfrozen results
        return export_results_csv(rows, file_path)

    def _any_admin(self):
        for name, user in self.state["users"].items():
            if user["role"] == "admin":
                return name
        return None

    def backup(self):
        self.save()
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return create_backup(self.data_file, self.backup_dir, 5, stamp)

    def list_backups(self):
        if not os.path.isdir(self.backup_dir):
            return []
        return sorted(os.listdir(self.backup_dir))

    def restore(self, backup_name):
        if os.path.basename(backup_name) != backup_name:
            raise JudgeError("give only the backup file name, not a path")
        restore_backup(os.path.join(self.backup_dir, backup_name), self.data_file)
        self.state = load_state(self.data_file)


def demo_times(now):
    """Times used by the demo data: a contest that started 1 minute ago."""
    start = now.replace(second=0, microsecond=0) - timedelta(minutes=1)
    return start, start - timedelta(minutes=1)