PENALTY_PER_WRONG = 20
IGNORED = ("Compile Error",)


def calculate_team_score(submissions):
    if not isinstance(submissions, list):
        return False, "Submissions must be a list"

    for s in submissions:
        if not isinstance(s, dict):
            return False, "Each submission must be a dictionary"
        if not isinstance(s.get("problem"), str) or s["problem"].strip() == "":
            return False, "Problem name is required"
        minute = s.get("minute")
        if isinstance(minute, bool) or not isinstance(minute, (int, float)) or minute < 0:
            return False, "Minute must be a number of 0 or more"
        if not isinstance(s.get("verdict"), str):
            return False, "Verdict is required"

    details = {}
    for s in sorted(submissions, key=lambda x: x["minute"]):
        info = details.setdefault(s["problem"], {"solved": False, "wrong": 0, "time": None})
        if info["solved"] or s["verdict"] in IGNORED:
            continue
        if s["verdict"] == "Accepted":
            info["solved"] = True
            info["time"] = s["minute"]
        else:
            info["wrong"] += 1

    solved = 0
    penalty = 0
    for info in details.values():
        if info["solved"]:
            solved += 1
            penalty += info["time"] + PENALTY_PER_WRONG * info["wrong"]

    return True, {"solved": solved, "penalty": penalty, "details": details}


def rank_teams(teams):
    rows = []
    for name, submissions in teams.items():
        ok, result = calculate_team_score(submissions)
        if not ok:
            return False, name + ": " + result
        rows.append((name, result["solved"], result["penalty"]))

    rows.sort(key=lambda r: (-r[1], r[2], r[0]))

    table = []
    for i, (name, solved, penalty) in enumerate(rows):
        if i > 0 and (solved, penalty) == (rows[i - 1][1], rows[i - 1][2]):
            rank = table[-1]["rank"]
        else:
            rank = i + 1
        table.append({"rank": rank, "team": name, "solved": solved, "penalty": penalty})
    return True, table
