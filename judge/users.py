"""Member A - Accounts & Teams (user stories A1 - A9).

    state["users"][username] = {"username", "role", "salt", "password_hash",
                                "failed_logins", "locked", "team"}
    state["teams"][team_name] = {"name", "captain", "members"}
"""

import hashlib
import os
import re

from judge import JudgeError

ROLES = ("admin", "judge", "contestant")
MAX_TEAM_SIZE = 3
MAX_FAILED_LOGINS = 3
USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_]{3,20}$")
TEAM_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_ ]{3,30}$")
SPECIAL_CHARACTERS = "!@#$%^&*()-_=+[]{};:,.<>?/"


def hash_password(password, salt):
    """Return the salted SHA-256 hash of a password (passwords are never stored)."""
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def _get_user(state, username):
    user = state["users"].get(username)
    if user is None:
        raise JudgeError("unknown user: " + str(username))
    return user


# ---------------------------------------------------------------------------
# A2 - As a user, I want my password strength checked so my account is safe
# ---------------------------------------------------------------------------
def validate_password(password):
    """Return a list of the rules the password breaks (empty list = strong)."""
    if not isinstance(password, str):
        return ["password must be text"]
    problems = []
    if len(password) < 8:
        problems.append("at least 8 characters")
    if not any(ch.isupper() for ch in password):
        problems.append("an upper-case letter")
    if not any(ch.islower() for ch in password):
        problems.append("a lower-case letter")
    if not any(ch.isdigit() for ch in password):
        problems.append("a digit")
    if not any(ch in SPECIAL_CHARACTERS for ch in password):
        problems.append("a special character")
    return problems


# ---------------------------------------------------------------------------
# A1 - As a visitor, I want to register an account
# ---------------------------------------------------------------------------
def register_user(state, username, password, role="contestant"):
    """Create a new account and return its username."""
    if not isinstance(username, str) or not USERNAME_PATTERN.match(username):
        raise JudgeError("username must be 3-20 letters, digits or _")
    for existing in state["users"]:
        if existing.lower() == username.lower():
            raise JudgeError("username already taken")
    if role not in ROLES:
        raise JudgeError("role must be one of " + ", ".join(ROLES))
    problems = validate_password(password)
    if problems:
        raise JudgeError("weak password, needs: " + ", ".join(problems))
    salt = os.urandom(8).hex()
    state["users"][username] = {
        "username": username,
        "role": role,
        "salt": salt,
        "password_hash": hash_password(password, salt),
        "failed_logins": 0,
        "locked": False,
        "team": None,
    }
    return username


# ---------------------------------------------------------------------------
# A4 - As an admin, I want accounts locked after 3 failed logins
# ---------------------------------------------------------------------------
def check_account_lock(state, username, login_succeeded):
    """Record a login attempt; return True if the account is (now) locked."""
    user = _get_user(state, username)
    if login_succeeded:
        user["failed_logins"] = 0
        return user["locked"]
    user["failed_logins"] += 1
    if user["failed_logins"] >= MAX_FAILED_LOGINS:
        user["locked"] = True
    return user["locked"]


def unlock_account(state, admin, username):
    """Admin unlocks a locked account."""
    if _get_user(state, admin)["role"] != "admin":
        raise JudgeError("only an admin can unlock accounts")
    user = _get_user(state, username)
    user["locked"] = False
    user["failed_logins"] = 0
    return True


# ---------------------------------------------------------------------------
# A3 - As a user, I want to log in
# ---------------------------------------------------------------------------
def login(state, username, password):
    """Return the user's role on success, otherwise raise JudgeError."""
    user = state["users"].get(username)
    if user is None:
        raise JudgeError("invalid username or password")
    if user["locked"]:
        raise JudgeError("account locked: ask an admin to unlock it")
    if hash_password(password or "", user["salt"]) != user["password_hash"]:
        locked = check_account_lock(state, username, False)
        if locked:
            raise JudgeError("invalid password: account is now locked")
        raise JudgeError("invalid username or password")
    check_account_lock(state, username, True)
    return user["role"]


# ---------------------------------------------------------------------------
# A5 - As a user, I want to change my password
# ---------------------------------------------------------------------------
def change_password(state, username, old_password, new_password):
    user = _get_user(state, username)
    if hash_password(old_password or "", user["salt"]) != user["password_hash"]:
        raise JudgeError("old password is wrong")
    if old_password == new_password:
        raise JudgeError("new password must be different")
    problems = validate_password(new_password)
    if problems:
        raise JudgeError("weak password, needs: " + ", ".join(problems))
    user["salt"] = os.urandom(8).hex()
    user["password_hash"] = hash_password(new_password, user["salt"])
    return True


# ---------------------------------------------------------------------------
# A6 - As an admin, I want to change a user's role
# ---------------------------------------------------------------------------
def change_role(state, admin, target, new_role):
    if _get_user(state, admin)["role"] != "admin":
        raise JudgeError("only an admin can change roles")
    if new_role not in ROLES:
        raise JudgeError("role must be one of " + ", ".join(ROLES))
    user = _get_user(state, target)
    if user["role"] == "admin" and new_role != "admin":
        admins = [u for u in state["users"].values() if u["role"] == "admin"]
        if len(admins) == 1:
            raise JudgeError("cannot demote the last admin")
    user["role"] = new_role
    return new_role


# ---------------------------------------------------------------------------
# A7 - As a contestant, I want to create a team and be its captain
# ---------------------------------------------------------------------------
def create_team(state, captain, team_name):
    user = _get_user(state, captain)
    if not isinstance(team_name, str) or not TEAM_NAME_PATTERN.match(team_name):
        raise JudgeError("team name must be 3-30 letters, digits, spaces or _")
    for existing in state["teams"]:
        if existing.lower() == team_name.lower():
            raise JudgeError("team name already taken")
    if user["team"] is not None:
        raise JudgeError("you are already in team " + user["team"])
    state["teams"][team_name] = {"name": team_name, "captain": captain, "members": [captain]}
    user["team"] = team_name
    return team_name


# ---------------------------------------------------------------------------
# A8 - As a captain, I want to add members to my team
# ---------------------------------------------------------------------------
def add_team_member(state, captain, team_name, username):
    team = state["teams"].get(team_name)
    if team is None:
        raise JudgeError("unknown team: " + str(team_name))
    if team["captain"] != captain:
        raise JudgeError("only the captain can add members")
    user = _get_user(state, username)
    if user["team"] is not None:
        raise JudgeError(username + " is already in a team")
    if len(team["members"]) >= MAX_TEAM_SIZE:
        raise JudgeError("a team can have at most 3 members")
    team["members"].append(username)
    user["team"] = team_name
    return len(team["members"])


# ---------------------------------------------------------------------------
# A9 - As a captain, I want to remove a member
# ---------------------------------------------------------------------------
def remove_team_member(state, requester, team_name, username):
    """Remove a member; return the team, or None if the team was deleted."""
    team = state["teams"].get(team_name)
    if team is None:
        raise JudgeError("unknown team: " + str(team_name))
    if requester != team["captain"] and requester != username:
        raise JudgeError("only the captain (or the member themself) can do this")
    if username not in team["members"]:
        raise JudgeError(username + " is not in this team")
    team["members"].remove(username)
    _get_user(state, username)["team"] = None
    if not team["members"]:
        del state["teams"][team_name]
        return None
    if team["captain"] == username:
        team["captain"] = team["members"][0]
    return team