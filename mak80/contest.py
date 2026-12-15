from datetime import datetime

MIN_DURATION_MIN = 30
MAX_DURATION_MIN = 24 * 60


def create_contest(name, start, end, existing, now):
    if not isinstance(name, str) or not name.strip():
        return False, "Name is required"

    if not isinstance(start, datetime) or not isinstance(end, datetime):
        return False, "Invalid time"

    if start >= end:
        return False, "Start must be before end"

    if start < now:
        return False, "Start is in the past"

    minutes = (end - start).total_seconds() / 60
    if minutes < MIN_DURATION_MIN:
        return False, "Too short"
    if minutes > MAX_DURATION_MIN:
        return False, "Too long"

    for c in existing:
        if c["name"].lower() == name.strip().lower():
            return False, "Duplicate name"
        if start < c["end"] and c["start"] < end:
            return False, "Overlaps another contest"

    return True, {"name": name.strip(), "start": start, "end": end}
