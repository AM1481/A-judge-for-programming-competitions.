MAX_PROBLEMS = 26
MAX_TITLE_LENGTH = 100
MIN_TIME_LIMIT = 1
MAX_TIME_LIMIT = 10
MIN_MEMORY_MB = 16
MAX_MEMORY_MB = 1024


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def add_problem(contest, problem, now):
    if not isinstance(contest, dict) or "start" not in contest or "problems" not in contest:
        return False, "Invalid contest"

    if now >= contest["start"]:
        return False, "Contest already started"

    if not isinstance(problem, dict):
        return False, "Invalid problem"

    pid = problem.get("id")
    if not isinstance(pid, str) or not pid.strip():
        return False, "Problem id is required"

    title = problem.get("title")
    if not isinstance(title, str) or not title.strip():
        return False, "Title is required"
    if len(title.strip()) > MAX_TITLE_LENGTH:
        return False, "Title too long"

    time_limit = problem.get("time_limit")
    if not _is_number(time_limit) or not MIN_TIME_LIMIT <= time_limit <= MAX_TIME_LIMIT:
        return False, "Invalid time limit"

    memory = problem.get("memory_mb")
    if not _is_number(memory) or not MIN_MEMORY_MB <= memory <= MAX_MEMORY_MB:
        return False, "Invalid memory limit"

    if len(contest["problems"]) >= MAX_PROBLEMS:
        return False, "Too many problems"

    for p in contest["problems"]:
        if p["id"].lower() == pid.strip().lower():
            return False, "Duplicate problem id"

    new_problem = {
        "id": pid.strip().upper(),
        "title": title.strip(),
        "time_limit": time_limit,
        "memory_mb": memory,
    }
    updated = dict(contest)
    updated["problems"] = contest["problems"] + [new_problem]
    return True, updated
