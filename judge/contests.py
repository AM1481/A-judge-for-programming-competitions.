"""Member B - Contests & Problems (user stories B1 - B9)."""

from datetime import datetime, timedelta

from judge import JudgeError

TIME_FORMAT = "%Y-%m-%d %H:%M"
MIN_DURATION, MAX_DURATION = 30, 600          # minutes
MIN_POINTS, MAX_POINTS = 1, 1000
MIN_TIME_LIMIT, MAX_TIME_LIMIT = 1, 10        # seconds
MAX_TEST_CASES = 50
MAX_ANNOUNCEMENT_LENGTH = 500
STAFF_ROLES = ("admin", "judge")


def _require_role(state, username, allowed_roles):
    user = state["users"].get(username)
    if user is None:
        raise JudgeError("unknown user: " + str(username))
    if user["role"] not in allowed_roles:
        raise JudgeError("permission denied for role " + user["role"])
    return user


def _parse_time(text):
    try:
        return datetime.strptime(text, TIME_FORMAT)
    except (TypeError, ValueError):
        raise JudgeError("time must use the format YYYY-MM-DD HH:MM")


def _next_id(state, prefix):
    counters = state.setdefault("counters", {})
    counters[prefix] = counters.get(prefix, 0) + 1
    return prefix + str(counters[prefix])


def _get_contest(state, contest_id):
    contest = state["contests"].get(contest_id)
    if contest is None:
        raise JudgeError("unknown contest: " + str(contest_id))
    return contest


def _get_problem(state, problem_id):
    problem = state["problems"].get(problem_id)
    if problem is None:
        raise JudgeError("unknown problem: " + str(problem_id))
    return problem


# B1 - create a contest
def create_contest(state, creator, name, start_text, duration, freeze_minutes, now):
    _require_role(state, creator, ("admin",))
    clean_name = (name or "").strip()
    if len(clean_name) < 3 or len(clean_name) > 50:
        raise JudgeError("contest name must be 3-50 characters")
    for contest in state["contests"].values():
        if contest["name"].lower() == clean_name.lower():
            raise JudgeError("a contest with this name already exists")
    start = _parse_time(start_text)
    if start <= now:
        raise JudgeError("the contest must start in the future")
    if not isinstance(duration, int) or duration < MIN_DURATION or duration > MAX_DURATION:
        raise JudgeError("duration must be 30-600 minutes")
    if not isinstance(freeze_minutes, int) or freeze_minutes < 0 or freeze_minutes > duration:
        raise JudgeError("freeze must be between 0 and the duration")
    contest_id = _next_id(state, "C")
    state["contests"][contest_id] = {
        "id": contest_id, "name": clean_name, "start": start.strftime(TIME_FORMAT),
        "duration": duration, "freeze_minutes": freeze_minutes, "created_by": creator,
        "teams": [], "problems": [], "announcements": [], "results_published": False,
    }
    return contest_id


# B2 - contest status
def get_contest_status(contest, now):
    start = _parse_time(contest["start"])
    end = start + timedelta(minutes=contest["duration"])
    if now < start:
        return "upcoming"
    if now >= end:
        return "ended"
    freeze_start = end - timedelta(minutes=contest["freeze_minutes"])
    if contest["freeze_minutes"] > 0 and now >= freeze_start:
        return "frozen"
    return "running"


# B3 - add a problem
def add_problem(state, creator, contest_id, title, statement, max_points, time_limit, now):
    _require_role(state, creator, ("admin",))
    contest = _get_contest(state, contest_id)
    if get_contest_status(contest, now) == "ended":
        raise JudgeError("cannot add problems to an ended contest")
    clean_title = (title or "").strip()
    if len(clean_title) < 1 or len(clean_title) > 100:
        raise JudgeError("title must be 1-100 characters")
    for problem_id in contest["problems"]:
        if state["problems"][problem_id]["title"].lower() == clean_title.lower():
            raise JudgeError("this contest already has a problem with that title")
    if not isinstance(max_points, int) or max_points < MIN_POINTS or max_points > MAX_POINTS:
        raise JudgeError("points must be 1-1000")
    if not isinstance(time_limit, int) or time_limit < MIN_TIME_LIMIT or time_limit > MAX_TIME_LIMIT:
        raise JudgeError("time limit must be 1-10 seconds")
    problem_id = _next_id(state, "P")
    state["problems"][problem_id] = {
        "id": problem_id, "contest_id": contest_id, "title": clean_title,
        "statement": statement or "", "max_points": max_points,
        "time_limit": time_limit, "test_cases": [],
    }
    contest["problems"].append(problem_id)
    return problem_id


# B4 - add a test case
def add_test_case(state, creator, problem_id, input_text, expected_output, is_sample):
    _require_role(state, creator, ("admin",))
    problem = _get_problem(state, problem_id)
    tests = problem["test_cases"]
    if len(tests) >= MAX_TEST_CASES:
        raise JudgeError("a problem can have at most 50 test cases")
    if expected_output is None or expected_output.strip() == "":
        raise JudgeError("expected output cannot be empty")
    if len(tests) == 0 and not is_sample:
        raise JudgeError("the first test case must be a sample")
    tests.append({"input": input_text or "", "output": expected_output, "sample": bool(is_sample)})
    return len(tests)


# B5 - update time limit / points
def update_problem_limits(state, editor, problem_id, now, time_limit=None, max_points=None):
    _require_role(state, editor, ("admin",))
    problem = _get_problem(state, problem_id)
    contest = _get_contest(state, problem["contest_id"])
    if get_contest_status(contest, now) == "ended":
        raise JudgeError("cannot change a problem after the contest has ended")
    if time_limit is None and max_points is None:
        raise JudgeError("give a new time limit, new points, or both")
    if time_limit is not None:
        if not isinstance(time_limit, int) or time_limit < MIN_TIME_LIMIT or time_limit > MAX_TIME_LIMIT:
            raise JudgeError("time limit must be 1-10 seconds")
        problem["time_limit"] = time_limit
    if max_points is not None:
        if not isinstance(max_points, int) or max_points < MIN_POINTS or max_points > MAX_POINTS:
            raise JudgeError("points must be 1-1000")
        problem["max_points"] = max_points
    return problem


# B6 - register a team
def register_team_for_contest(state, requester, contest_id, team_name, now):
    contest = _get_contest(state, contest_id)
    team = state["teams"].get(team_name)
    if team is None:
        raise JudgeError("unknown team: " + str(team_name))
    user = state["users"].get(requester)
    if user is None:
        raise JudgeError("unknown user: " + str(requester))
    if user["role"] != "admin" and team["captain"] != requester:
        raise JudgeError("only the team captain or an admin can register the team")
    if get_contest_status(contest, now) == "ended":
        raise JudgeError("registration is closed: the contest has ended")
    if team_name in contest["teams"]:
        raise JudgeError("this team is already registered")
    if len(team["members"]) == 0:
        raise JudgeError("a team needs at least one member")
    contest["teams"].append(team_name)
    return len(contest["teams"])


# B7 - list problems (hidden tests stay hidden)
def list_problems(state, contest_id, viewer, now):
    contest = _get_contest(state, contest_id)
    user = state["users"].get(viewer)
    if user is None:
        raise JudgeError("unknown user: " + str(viewer))
    is_staff = user["role"] in STAFF_ROLES
    if not is_staff and get_contest_status(contest, now) == "upcoming":
        return []
    visible = []
    for problem_id in contest["problems"]:
        problem = dict(state["problems"][problem_id])
        if is_staff:
            problem["test_cases"] = list(problem["test_cases"])
        else:
            problem["test_cases"] = [t for t in problem["test_cases"] if t["sample"]]
        visible.append(problem)
    return visible


# B8 - delete a problem
def delete_problem(state, requester, problem_id):
    _require_role(state, requester, ("admin",))
    problem = _get_problem(state, problem_id)
    for submission in state["submissions"].values():
        if submission.get("problem_id") == problem_id:
            raise JudgeError("cannot delete a problem that already has submissions")
    contest = state["contests"].get(problem["contest_id"])
    if contest is not None and problem_id in contest["problems"]:
        contest["problems"].remove(problem_id)
    del state["problems"][problem_id]
    return True


# B9 - post an announcement
def post_announcement(state, author, contest_id, message, now):
    _require_role(state, author, STAFF_ROLES)
    contest = _get_contest(state, contest_id)
    clean_message = (message or "").strip()
    if len(clean_message) < 1 or len(clean_message) > MAX_ANNOUNCEMENT_LENGTH:
        raise JudgeError("announcement must be 1-500 characters")
    if get_contest_status(contest, now) == "ended":
        raise JudgeError("cannot post announcements after the contest has ended")
    contest["announcements"].append({"time": now.strftime(TIME_FORMAT),
                                     "author": author, "message": clean_message})
    return len(contest["announcements"])