REQUIRED_KEYS = ("id", "input", "expected", "hidden")
ROLES = ("admin", "participant")


def _valid_cases(cases):
    if not isinstance(cases, list):
        return False
    seen = set()
    for c in cases:
        if not isinstance(c, dict) or not all(k in c for k in REQUIRED_KEYS):
            return False
        if not isinstance(c["id"], int) or isinstance(c["id"], bool) or c["id"] <= 0 or c["id"] in seen:
            return False
        if not isinstance(c["input"], str) or not isinstance(c["expected"], str) or not isinstance(c["hidden"], bool):
            return False
        seen.add(c["id"])
    return True


def add_test_case(cases, input_data, expected_output, hidden=False):
    if not _valid_cases(cases):
        return False, "Invalid cases"
    if not isinstance(input_data, str):
        return False, "Invalid input"
    if not isinstance(expected_output, str) or not expected_output.strip():
        return False, "Invalid expected output"
    if not isinstance(hidden, bool):
        return False, "Invalid hidden flag"
    next_id = max([c["id"] for c in cases], default=0) + 1
    updated = [dict(c) for c in cases]
    updated.append({"id": next_id, "input": input_data, "expected": expected_output, "hidden": hidden})
    return True, updated


def remove_test_case(cases, case_id):
    if not _valid_cases(cases):
        return False, "Invalid cases"
    if not isinstance(case_id, int) or isinstance(case_id, bool) or case_id <= 0:
        return False, "Invalid id"
    remaining = [dict(c) for c in cases if c["id"] != case_id]
    if len(remaining) == len(cases):
        return False, "Test case not found"
    return True, remaining


def get_test_cases(cases, role):
    if not _valid_cases(cases):
        return False, "Invalid cases"
    if role not in ROLES:
        return False, "Invalid role"
    if role == "admin":
        return True, [dict(c) for c in cases]
    return True, [dict(c) for c in cases if not c["hidden"]]
