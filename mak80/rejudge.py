VERDICTS = (
    "Accepted",
    "Wrong Answer",
    "Time Limit Exceeded",
    "Runtime Error",
    "Compile Error",
    "Presentation Error",
)
PENALTY_PER_WRONG = 20
REQUIRED_KEYS = ("id", "team", "problem", "minute", "verdict")


def calculate_score(submissions):
    solved = 0
    penalty = 0
    problems = {}
    for s in sorted(submissions, key=lambda x: x["minute"]):
        problems.setdefault(s["problem"], []).append(s)

    for attempts in problems.values():
        wrong = 0
        for s in attempts:
            if s["verdict"] == "Accepted":
                solved += 1
                penalty += s["minute"] + PENALTY_PER_WRONG * wrong
                break
            if s["verdict"] != "Compile Error":
                wrong += 1

    return {"solved": solved, "penalty": penalty}


def rejudge_submission(submissions, submission_id, new_verdict):
    if not isinstance(submissions, list):
        return False, "Invalid submissions"

    if not isinstance(new_verdict, str) or new_verdict not in VERDICTS:
        return False, "Invalid verdict"

    for s in submissions:
        if not isinstance(s, dict) or not all(key in s for key in REQUIRED_KEYS):
            return False, "Invalid submission"

    target = None
    for s in submissions:
        if s["id"] == submission_id:
            target = s
            break
    if target is None:
        return False, "Submission not found"

    if target["verdict"] == new_verdict:
        return False, "Verdict unchanged"

    team = target["team"]
    updated = [dict(s, verdict=new_verdict) if s["id"] == submission_id else dict(s) for s in submissions]

    before = calculate_score([s for s in submissions if s["team"] == team])
    after = calculate_score([s for s in updated if s["team"] == team])

    return True, {"submissions": updated, "team": team, "before": before, "after": after}
