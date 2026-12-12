"""Member D - Storage and persistence (user stories D1, D2, D7, D8).

The whole system state is a plain dictionary, so it can be serialised to a
JSON text file (the brief says: no database, use a serialised text file).
"""

import csv
import json
import os
import shutil

FORMAT_VERSION = 1
REQUIRED_KEYS = ("users", "teams", "contests", "problems", "submissions")
CSV_COLUMNS = ("rank", "team", "solved", "penalty", "points")
BACKUP_PREFIX = "judge_backup_"


class StorageError(Exception):
    """Raised when a data file cannot be read or written safely."""


def empty_state():
    """Return a new, empty system state with every required section."""
    return {key: {} for key in REQUIRED_KEYS}


# ---------------------------------------------------------------------------
# D1 - As an admin, I want the system state saved to a text file
#      so that no data is lost when the program closes.
# ---------------------------------------------------------------------------
def save_state(state, file_path):
    """Save ``state`` to ``file_path`` as JSON and return the characters written.

    The file is written to a temporary file first and then renamed, so a crash
    half-way through never leaves a half-written data file behind.
    """
    if not isinstance(state, dict):                                   # B1
        raise TypeError("state must be a dictionary")
    if not isinstance(file_path, str) or not file_path.endswith(".json"):  # B2
        raise ValueError("file_path must be a .json file name")
    missing = [key for key in REQUIRED_KEYS if key not in state]
    if missing:                                                       # B3
        raise ValueError("state is missing sections: " + ", ".join(missing))
    directory = os.path.dirname(file_path)
    if directory and not os.path.isdir(directory):                    # B4
        os.makedirs(directory)
    payload = {"version": FORMAT_VERSION, "data": state}
    text = json.dumps(payload, indent=2, sort_keys=True)
    temp_path = file_path + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.replace(temp_path, file_path)
    return len(text)


# ---------------------------------------------------------------------------
# D2 - As an admin, I want the saved state loaded and checked at start-up
#      so that the system continues where it stopped and rejects corrupt data.
# ---------------------------------------------------------------------------
def load_state(file_path):
    """Load and validate the state saved by :func:`save_state`.

    * missing or empty file  -> a new empty state
    * invalid JSON           -> StorageError
    * wrong structure        -> StorageError
    * wrong format version   -> StorageError
    * missing sections       -> repaired with empty sections
    """
    if not os.path.exists(file_path):                                 # B1
        return empty_state()
    with open(file_path, "r", encoding="utf-8") as handle:
        text = handle.read()
    if text.strip() == "":                                            # B2
        return empty_state()
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as error:                             # B3
        raise StorageError("data file is corrupted: " + str(error))
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), dict):  # B4
        raise StorageError("data file has an invalid structure")
    if payload.get("version") != FORMAT_VERSION:                      # B5
        raise StorageError("unsupported data file version: " + str(payload.get("version")))
    data = payload["data"]
    for key in REQUIRED_KEYS:                                         # B6 (loop)
        if key not in data:                                           # B7
            data[key] = {}
    return data


# ---------------------------------------------------------------------------
# D7 - As an admin, I want to export the final ranking to a CSV file
#      so that results can be published or opened in a spreadsheet.
# ---------------------------------------------------------------------------
def export_results_csv(ranked_rows, file_path, include_header=True):
    """Write ranked scoreboard rows to ``file_path``; return the number of data rows."""
    if not isinstance(file_path, str) or not file_path.endswith(".csv"):  # B1
        raise ValueError("file_path must be a .csv file name")
    if not isinstance(ranked_rows, list):                             # B2
        raise TypeError("ranked_rows must be a list")
    for row in ranked_rows:                                           # B3 (loop)
        missing = [column for column in CSV_COLUMNS if column not in row]
        if missing:                                                   # B4
            raise ValueError("row is missing columns: " + ", ".join(missing))
    directory = os.path.dirname(file_path)
    if directory and not os.path.isdir(directory):                    # B5
        os.makedirs(directory)
    with open(file_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if include_header:                                            # B6
            writer.writerow(CSV_COLUMNS)
        for row in ranked_rows:                                       # B7 (loop)
            writer.writerow([row[column] for column in CSV_COLUMNS])
    return len(ranked_rows)


# ---------------------------------------------------------------------------
# D8 - As an admin, I want timestamped backups with automatic clean-up
#      and the ability to restore one, so that mistakes can be undone.
# ---------------------------------------------------------------------------
def create_backup(source_path, backup_dir, max_backups, timestamp):
    """Copy ``source_path`` into ``backup_dir`` and keep only ``max_backups`` copies.

    ``timestamp`` is a string such as ``20261212_1715`` (passed in so the
    function is deterministic and testable). Returns the new backup path.
    """
    if not os.path.isfile(source_path):                               # B1
        raise StorageError("nothing to back up: " + str(source_path))
    if not isinstance(max_backups, int) or max_backups < 1:           # B2
        raise ValueError("max_backups must be an integer of at least 1")
    if not timestamp or not str(timestamp).replace("_", "").isdigit():  # B3
        raise ValueError("timestamp must contain only digits and underscores")
    if not os.path.isdir(backup_dir):                                 # B4
        os.makedirs(backup_dir)
    backup_path = os.path.join(backup_dir, BACKUP_PREFIX + str(timestamp) + ".json")
    shutil.copyfile(source_path, backup_path)
    backups = sorted(name for name in os.listdir(backup_dir)
                     if name.startswith(BACKUP_PREFIX) and name.endswith(".json"))
    while len(backups) > max_backups:                                 # B5 (loop)
        oldest = backups.pop(0)
        os.remove(os.path.join(backup_dir, oldest))
    return backup_path


def restore_backup(backup_path, target_path):
    """Check that ``backup_path`` is a valid data file, then copy it over ``target_path``."""
    if not os.path.isfile(backup_path):                               # B1
        raise StorageError("backup not found: " + str(backup_path))
    load_state(backup_path)          # raises StorageError if the backup is corrupt
    shutil.copyfile(backup_path, target_path)
    return target_path
