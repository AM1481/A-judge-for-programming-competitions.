"""Quick manual check of all Member A functions (right-click > Run)."""
from judge import JudgeError
from judge import users
from judge.storage import empty_state

state = empty_state()


def expect_error(label, func, *args):
    try:
        func(*args)
        print(label, "-> NO ERROR (unexpected)")
    except JudgeError as error:
        print(label, "->", error)


print("A2 weak password problems:", users.validate_password("abc"))
print("A2 strong password problems:", users.validate_password("Pass@1234"))
print("A1 registered:", users.register_user(state, "admin", "Admin@123", "admin"))
print("A1 registered:", users.register_user(state, "alice", "Pass@1234"))
users.register_user(state, "bob", "Pass@1234")
expect_error("A1 duplicate name", users.register_user, state, "ALICE", "Pass@1234")
print("A1 password stored as hash, not text:", state["users"]["alice"]["password_hash"][:16], "...")
print("A3 login role:", users.login(state, "alice", "Pass@1234"))
expect_error("A4 wrong password 1", users.login, state, "bob", "nope")
expect_error("A4 wrong password 2", users.login, state, "bob", "nope")
expect_error("A4 wrong password 3", users.login, state, "bob", "nope")
expect_error("A4 locked even with right password", users.login, state, "bob", "Pass@1234")
print("A4 admin unlocks bob:", users.unlock_account(state, "admin", "bob"))
print("A5 password changed:", users.change_password(state, "alice", "Pass@1234", "NewPass#99"))
print("A3 login with new password:", users.login(state, "alice", "NewPass#99"))
print("A6 bob is now:", users.change_role(state, "admin", "bob", "judge"))
expect_error("A6 demote last admin", users.change_role, state, "admin", "admin", "contestant")
users.change_role(state, "admin", "bob", "contestant")
print("A7 team created:", users.create_team(state, "alice", "Alpha"))
print("A8 members now:", users.add_team_member(state, "alice", "Alpha", "bob"))
expect_error("A8 non-captain adds", users.add_team_member, state, "bob", "Alpha", "admin")
team = users.remove_team_member(state, "alice", "Alpha", "alice")
print("A9 captain left, new captain:", team["captain"])
print("A9 last member left, team deleted:", users.remove_team_member(state, "bob", "Alpha", "bob"))