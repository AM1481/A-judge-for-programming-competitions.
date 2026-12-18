def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def score_submission(passed, total, max_points):
    if not isinstance(passed, int) or isinstance(passed, bool):
        return False, "Invalid passed"
    if not isinstance(total, int) or isinstance(total, bool) or total <= 0:
        return False, "Invalid total"
    if passed < 0 or passed > total:
        return False, "Invalid passed"
    if not _is_number(max_points) or max_points <= 0:
        return False, "Invalid max points"
    return True, round(max_points * passed / total, 2)


def calculate_ioi_scores(problems, submissions):
    if not isinstance(problems, dict) or not problems:
        return False, "Invalid problems"
    for name, maximum in problems.items():
        if not isinstance(name, str) or not name.strip():
            return False, "Invalid problems"
        if not _is_number(maximum) or maximum <= 0:
            return False, "Invalid problems"
    if not isinstance(submissions, list):
        return False, "Invalid submissions"

    best = {}
    for s in submissions:
        if not isinstance(s, dict) or not all(k in s for k in ("team", "problem", "points")):
            return False, "Invalid submission"
        if not isinstance(s["team"], str) or not s["team"].strip():
            return False, "Invalid submission"
        if s["problem"] not in problems:
            return False, "Unknown problem"
        if not _is_number(s["points"]) or s["points"] < 0 or s["points"] > problems[s["problem"]]:
            return False, "Invalid points"
        per_problem = best.setdefault(s["team"], {})
        if s["problem"] not in per_problem or s["points"] > per_problem[s["problem"]]:
            per_problem[s["problem"]] = s["points"]

    results = []
    for team, per_problem in best.items():
        results.append({
            "team": team,
            "total": round(sum(per_problem.values()), 2),
            "per_problem": dict(per_problem),
        })
    results.sort(key=lambda r: (-r["total"], r["team"]))
    return True, results
