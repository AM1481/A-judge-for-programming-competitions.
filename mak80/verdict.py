def _normalise(text):
    return " ".join(text.split())


def judge(result, expected, time_limit):
    if not result["compiled"]:
        return "Compile Error"

    if result["runtime"] > time_limit:
        return "Time Limit Exceeded"

    if result["exit_code"] != 0:
        return "Runtime Error"

    if result["output"] == expected:
        return "Accepted"

    if _normalise(result["output"]) == _normalise(expected):
        return "Presentation Error"

    return "Wrong Answer"
