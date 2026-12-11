import json
import os

FILE_NAME = "registrations.json"

def load_registrations():
    if not os.path.exists(FILE_NAME):
        return []

    try:
        with open(FILE_NAME, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []

def save_registrations(registrations):
    with open(FILE_NAME, "w") as file:
        json.dump(registrations, file, indent=4)

def register_participant():
    registrations = load_registrations()

    print("\n--- Participant Registration ---")

    name = input("Enter participant name: ").strip()
    email = input("Enter email address: ").strip()
    contest = input("Enter contest name: ").strip()

    if not name or not email or not contest:
        print("Error: All fields are required.")
        return

    if "@" not in email or "." not in email.split("@")[-1]:
        print("Error: Invalid email address.")
        return

    for registration in registrations:
        if (registration["type"] == "participant"
                and registration["email"].lower() == email.lower()
                and registration["contest"].lower() == contest.lower()):
            print("Error: Participant already registered.")
            return

    registration = {
        "id": len(registrations) + 1,
        "type": "participant",
        "name": name,
        "email": email,
        "contest": contest
    }

    registrations.append(registration)
    save_registrations(registrations)

    print("Participant registered successfully!")

def register_team():
    registrations = load_registrations()

    print("\n--- Team Registration ---")

    team_name = input("Enter team name: ").strip()
    leader_name = input("Enter team leader name: ").strip()
    email = input("Enter team leader email: ").strip()
    contest = input("Enter contest name: ").strip()

    if not all([team_name, leader_name, email, contest]):
        print("Error: All fields are required.")
        return

    if "@" not in email or "." not in email.split("@")[-1]:
        print("Error: Invalid email address.")
        return

    for registration in registrations:
        if (registration["type"] == "team"
                and registration["team_name"].lower() == team_name.lower()
                and registration["contest"].lower() == contest.lower()):
            print("Error: Team already registered.")
            return

    registration = {
        "id": len(registrations) + 1,
        "type": "team",
        "team_name": team_name,
        "leader_name": leader_name,
        "email": email,
        "contest": contest
    }

    registrations.append(registration)
    save_registrations(registrations)

    print("Team registered successfully!")

def view_registrations():
    registrations = load_registrations()

    print("\n--- All Registrations ---")

    if not registrations:
        print("No registrations found.")
        return

    for registration in registrations:
        print(registration)

def main():
    while True:
        print("\n===== Programming Contest Registration =====")
        print("1. Register Participant")
        print("2. Register Team")
        print("3. View Registrations")
        print("4. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            register_participant()
        elif choice == "2":
            register_team()
        elif choice == "3":
            view_registrations()
        elif choice == "4":
            print("Exiting registration system.")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()