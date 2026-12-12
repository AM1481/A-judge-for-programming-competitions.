"""Member D - Scoring, ranking and statistics (user stories D3, D4, D5, D6, D9)."""

VALID_VERDICTS = ("AC", "WA", "TLE", "RE", "CE")
STAFF_ROLES = ("admin", "judge")


# ---------------------------------------------------------------------------
# D3 - As a contestant, I want partial points for the tests my solution passes
#      so that a partly correct solution is still rewarded.
# ---------------------------------------------------------------------------
def calculate_submission_score(verdict, passed_tests, total_tests, max_points):
    """Return the points a single submission earns (rounded to 2 decimals)."""
    if verdict not in VALID_VERDICTS:                                 # B1
        raise ValueError("unknown verdict: " + str(verdict))
    if total_tests <= 0:                                              # B2
        raise ValueError("total_tests must be positive")
    if passed_tests < 0 or passed_tests > total_tests:                # B3
        raise ValueError("passed_tests must be between 0 and total_tests")
    if max_points <= 0:                                               # B4
        raise ValueError("max_points must be positive")
    if verdict == "CE":                                               # B5
        return 0.0
    if verdict == "AC":                                               # B6
        if passed_tests != total_tests:                               # B7
            raise ValueError("an AC verdict needs every test passed")
        return float(max_points)
    return round(max_points * passed_tests / total_tests, 2)


# ---------------------------------------------------------------------------
# D4 - As a contestant, I want ICPC penalty time calculated from my attempts
#      so that faster and cleaner solving ranks higher.
# ---------------------------------------------------------------------------
def calculate_penalty(verdicts, solve_minute, contest_duration, penalty_per_wrong=20):
    """Return the ICPC penalty for one problem.

    ``verdicts`` are the team's verdicts for the problem in time order.
    Wrong attempts before the first AC add ``penalty_per_wrong`` minutes each;
    compile errors (CE) are not counted. An unsolved problem has penalty 0.
    """
    if contest_duration <= 0:                                         # B1
        raise ValueError("contest_duration must be positive")
    if penalty_per_wrong < 0:                                         # B2
        raise ValueError("penalty_per_wrong cannot be negative")
    wrong_attempts = 0
    for verdict in verdicts:                                          # B3 (loop)
        if verdict == "AC":                                           # B4
            if solve_minute < 0 or solve_minute > contest_duration:   # B5
                raise ValueError("solve_minute must be inside the contest")
            return solve_minute + wrong_attempts * penalty_per_wrong
        if verdict != "CE":                                           # B6
            wrong_attempts += 1
    return 0


# ---------------------------------------------------------------------------
# D5 - As a contestant, I want a ranked leaderboard with fair tie-breaking
#      so that I can see my position in the contest.
# ---------------------------------------------------------------------------
def rank_leaderboard(entries):
    """Sort teams by solved (desc), penalty (asc), team name and assign ranks.

    Teams with the same solved count and penalty share a rank (1, 1, 3, ...).
    Returns new dictionaries with a ``rank`` key; the input is not changed.
    """
    if not entries:                                                   # B1
        return []
    for entry in entries:                                             # B2 (loop)
        if "team" not in entry or "solved" not in entry or "penalty" not in entry:  # B3
            raise ValueError("each entry needs team, solved and penalty")
        if entry["solved"] < 0 or entry["penalty"] < 0:               # B4
            raise ValueError("solved and penalty cannot be negative")
    ordered = sorted(entries, key=lambda e: (-e["solved"], e["penalty"], e["team"]))
    ranked = []
    previous_key = None
    rank = 0
    for position, entry in enumerate(ordered, start=1):               # B5 (loop)
        key = (entry["solved"], entry["penalty"])
        if key != previous_key:                                       # B6
            rank = position
            previous_key = key
        row = dict(entry)
        row["rank"] = rank
        ranked.append(row)
    return ranked


# ---------------------------------------------------------------------------
# D6 - As an organiser, I want the scoreboard frozen for the last minutes
#      so that the final result stays a surprise until it is published.
# ---------------------------------------------------------------------------
def is_visible_on_scoreboard(submission_minute, contest_duration, freeze_minutes,
                             viewer_role, results_published):
    """Decide whether a submission's result may be shown to ``viewer_role``."""
    if contest_duration <= 0:                                         # B1
        raise ValueError("contest_duration must be positive")
    if freeze_minutes < 0 or freeze_minutes > contest_duration:       # B2
        raise ValueError("freeze_minutes must be between 0 and contest_duration")
    if submission_minute < 0 or submission_minute > contest_duration:  # B3
        raise ValueError("submission_minute must be inside the contest")
    if viewer_role in STAFF_ROLES:                                    # B4
        return True
    if results_published:                                             # B5
        return True
    if freeze_minutes == 0:                                           # B6
        return True
    freeze_start = contest_duration - freeze_minutes
    if submission_minute < freeze_start:                              # B7
        return True
    return False


# ---------------------------------------------------------------------------
# D9 - As an organiser, I want each problem labelled by difficulty from the
#      results so that I can review the problem set after the contest.
# ---------------------------------------------------------------------------
def classify_problem_difficulty(accepted, total_attempts, solved_teams, total_teams):
    """Return Unattempted / Easy / Medium / Hard / Unsolved for one problem."""
    if total_teams <= 0:                                              # B1
        raise ValueError("total_teams must be positive")
    if accepted < 0 or total_attempts < 0 or solved_teams < 0:        # B2
        raise ValueError("counts cannot be negative")
    if accepted > total_attempts:                                     # B3
        raise ValueError("accepted cannot exceed total_attempts")
    if solved_teams > total_teams or solved_teams > accepted:         # B4
        raise ValueError("solved_teams is inconsistent with the other counts")
    if total_attempts == 0:                                           # B5
        return "Unattempted"
    solve_ratio = solved_teams / total_teams
    if solve_ratio >= 0.75:                                           # B6
        return "Easy"
    if solve_ratio >= 0.40:                                           # B7
        return "Medium"
    if solved_teams > 0:                                              # B8
        return "Hard"
    return "Unsolved"
