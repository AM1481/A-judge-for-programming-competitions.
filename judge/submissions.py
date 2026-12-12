"""Member C - Submissions & Judging (user stories C1 - C9)."""

import hashlib
import math
import os
import subprocess
import sys
import tempfile
from datetime import datetime

from judge import JudgeError
from judge.contests import TIME_FORMAT, get_contest_status, _next_id
from judge.scoring import calculate_submission_score

LANGUAGES = ("python",)
MAX_SOURCE_BYTES = 64 * 1024
COOLDOWN_SECONDS = 30
FLOAT_TOLERANCE = 1e-6
COMPARE_MODES = ("exact", "whitespace", "float")
STAFF_ROLES = ("admin", "judge")


# C1 - check a submission before judging
def validate_submission(state, username, contest_id, problem_id, language, source, now):
    user = state["users"].get(username)
    if user is None:
        raise JudgeError("unknown user: " + str(username))
    if user["team"] is None:
        raise JudgeError("join a team before submitting")
    contest = state["contests"].get(contest_id)
    if contest is None:
        raise JudgeError("unknown contest: " + str(contest_id))
    if get_contest_status(contest, now) not in ("running", "frozen"):
        raise JudgeError("the contest is not running")
    if user["team"] not in contest["teams"]:
        raise JudgeError("your team is not registered for this contest")
    if problem_id not in contest["problems"]:
        raise JudgeError("this problem is not part of the contest")
    if (language or "").lower() not in LANGUAGES:
        raise JudgeError("supported languages: " + ", ".join(LANGUAGES))
    size = len((source or "").encode("utf-8"))
    if size == 0 or size > MAX_SOURCE_BYTES:
        raise JudgeError("source code must be between 1 byte and 64 KB")
    return user["team"]


# C2 - compare program output with expected output
def compare_output(actual, expected, mode="whitespace"):
    if mode not in COMPARE_MODES:
        raise JudgeError("compare mode must be one of " + ", ".join(COMPARE_MODES))
    if mode == "exact":
        return actual == expected
    actual_tokens = actual.split()
    expected_tokens = expected.split()
    if mode == "whitespace":
        return actual_tokens == expected_tokens
    if len(actual_tokens) != len(expected_tokens):
        return False
    for got, want in zip(actual_tokens, expected_tokens):
        try:
            if abs(float(got) - float(want)) > FLOAT_TOLERANCE:
                return False
        except ValueError:
            if got != want:
                return False
    return True


# C3 - run one test in a separate process with a time limit
def run_test_case(source, input_text, expected_output, time_limit, mode="whitespace"):
    handle, path = tempfile.mkstemp(suffix=".py")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as script:
            script.write(source)
        try:
            result = subprocess.run([sys.executable, "-I", path], input=input_text,
                                    capture_output=True, text=True, timeout=time_limit)
        except subprocess.TimeoutExpired:
            return "TLE"
        if result.returncode != 0:
            return "RE"
        return "AC" if compare_output(result.stdout, expected_output, mode) else "WA"
    finally:
        os.remove(path)


# C4 - judge a whole submission: overall verdict and score
def judge_submission(state, submission_id):
    submission = state["submissions"].get(submission_id)
    if submission is None:
        raise JudgeError("unknown submission: " + str(submission_id))
    problem = state["problems"][submission["problem_id"]]
    tests = problem["test_cases"]
    if not tests:
        raise JudgeError("this problem has no test cases yet")
    passed = 0
    first_failure = None
    try:
        compile(submission["source"], "<submission>", "exec")
    except SyntaxError:
        first_failure = "CE"
    if first_failure is None:
        for test in tests:
            verdict = run_test_case(submission["source"], test["input"], test["output"],
                                    problem["time_limit"])
            if verdict == "AC":
                passed += 1
            elif first_failure is None:
                first_failure = verdict
    final = "AC" if passed == len(tests) else first_failure
    submission["verdict"] = final
    submission["passed"] = passed
    submission["total"] = len(tests)
    submission["score"] = calculate_submission_score(final, passed, len(tests),
                                                     problem["max_points"])
    return final


# C6 - cooldown between submissions
def check_rate_limit(state, team, problem_id, now, cooldown=COOLDOWN_SECONDS):
    latest = None
    for submission in state["submissions"].values():
        if submission["team"] == team and submission["problem_id"] == problem_id:
            moment = datetime.strptime(submission["time"], TIME_FORMAT + ":%S")
            if latest is None or moment > latest:
                latest = moment
    if latest is None:
        return 0
    elapsed = (now - latest).total_seconds()
    if elapsed >= cooldown:
        return 0
    return int(math.ceil(cooldown - elapsed))


# C7 - detect identical resubmissions
def code_fingerprint(source):
    lines = [line.rstrip() for line in (source or "").splitlines()]
    normalised = "\n".join(line for line in lines if line)
    return hashlib.sha256(normalised.encode("utf-8")).hexdigest()


def detect_duplicate(state, team, problem_id, source):
    fingerprint = code_fingerprint(source)
    for submission in state["submissions"].values():
        if (submission["team"] == team and submission["problem_id"] == problem_id
                and submission["code_hash"] == fingerprint):
            return True
    return False


# C5 - submit a solution
def submit_solution(state, username, contest_id, problem_id, language, source, now,
                    judge_now=True):
    team = validate_submission(state, username, contest_id, problem_id, language, source, now)
    wait = check_rate_limit(state, team, problem_id, now)
    if wait > 0:
        raise JudgeError("please wait %d more seconds before resubmitting" % wait)
    if detect_duplicate(state, team, problem_id, source):
        raise JudgeError("you already submitted exactly this code")
    submission_id = _next_id(state, "S")
    state["submissions"][submission_id] = {
        "id": submission_id, "team": team, "user": username,
        "contest_id": contest_id, "problem_id": problem_id,
        "language": language.lower(), "source": source,
        "code_hash": code_fingerprint(source),
        "time": now.strftime(TIME_FORMAT + ":%S"),
        "verdict": "PENDING", "passed": 0, "total": 0, "score": 0.0,
    }
    if judge_now:
        judge_submission(state, submission_id)
    return submission_id


# C8 - rejudge all submissions of a problem
def rejudge_problem(state, requester, problem_id):
    user = state["users"].get(requester)
    if user is None or user["role"] not in STAFF_ROLES:
        raise JudgeError("only judges and admins can rejudge")
    if problem_id not in state["problems"]:
        raise JudgeError("unknown problem: " + str(problem_id))
    changed = 0
    for submission in state["submissions"].values():
        if submission["problem_id"] == problem_id:
            old = submission["verdict"]
            if judge_submission(state, submission["id"]) != old:
                changed += 1
    return changed


# C9 - submission history (newest first)
def get_submission_history(state, viewer, contest_id, problem_id=None):
    user = state["users"].get(viewer)
    if user is None:
        raise JudgeError("unknown user: " + str(viewer))
    is_staff = user["role"] in STAFF_ROLES
    if not is_staff and user["team"] is None:
        raise JudgeError("you are not in a team")
    rows = []
    for submission in state["submissions"].values():
        if submission["contest_id"] != contest_id:
            continue
        if not is_staff and submission["team"] != user["team"]:
            continue
        if problem_id is not None and submission["problem_id"] != problem_id:
            continue
        rows.append(dict(submission))
    rows.sort(key=lambda s: (s["time"], int(s["id"][1:])), reverse=True)
    return rows