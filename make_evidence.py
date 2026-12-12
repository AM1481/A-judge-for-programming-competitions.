"""Run EVERYTHING and collect the evidence in the evidence/ folder.

    python3 make_evidence.py

It runs the 5 check scripts, a demo run of the text menu, and all 10 Member D
test packages (with coverage), then writes evidence/EVIDENCE_GUIDE.md, which
explains every evidence file in plain English. Screenshots you saved in
evidence/ are kept.
"""

import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

import coverage

ROOT = os.path.dirname(os.path.abspath(__file__))
EVIDENCE = os.path.join(ROOT, "evidence")
INCLUDE = "judge/scoring.py,judge/storage.py"

CHECKS = [
    ("check_member_a.py", "MemberA_Accounts_Teams_Check.txt",
     "Member A (accounts and teams). Shows registering users, password strength rules, "
     "login, the account locking after 3 wrong passwords, an admin unlocking it, changing "
     "password and role, and creating/joining/leaving a team."),
    ("check_member_b.py", "MemberB_Contests_Problems_Check.txt",
     "Member B (contests and problems). Shows a contest moving through upcoming, running, "
     "frozen and ended, adding problems and test cases, registering a team, hidden test "
     "cases staying hidden from contestants, deleting a problem and posting an announcement."),
    ("check_member_c.py", "MemberC_Submissions_Judging_Check.txt",
     "Member C (submitting and judging). Shows code being run against test cases and getting "
     "each possible result: correct (AC), wrong answer (WA), crash (RE), too slow (TLE) and "
     "syntax error (CE); partial points; the 30-second anti-spam wait; duplicate code "
     "detection; rejudging; and submission history."),
    ("check_system.py", "Integration_Scoreboard_Freeze_Backup_Check.txt",
     "All members working together. Shows the scoreboard with penalty time, the scoreboard "
     "freeze (contestants cannot see late results, the admin can, everyone can after "
     "publishing), problem difficulty statistics, CSV export, saving/loading the data file "
     "and restoring a backup."),
    ("check_member_d.py", "MemberD_Scoring_Storage_Check.txt",
     "Member D (scoring and storage) quick check. One example of each of the 9 functions: "
     "score, penalty, ranking, freeze, difficulty, save, load, CSV export, backup/restore."),
]

TECHNIQUES = [
    ("blackbox", "category_partition", "BlackBox_CategoryPartition",
     "Category partition: inputs are split into groups (valid, invalid, special) using only "
     "the user stories, and one test is written for each important combination."),
    ("blackbox", "boundary_value", "BlackBox_BoundaryValue",
     "Boundary values: every limit is tested just below, exactly on, and just above it "
     "(for example freeze starting at minute 240: minutes 239, 240, 241)."),
    ("blackbox", "combinatorial", "BlackBox_Combinatorial",
     "Combinatorial (pairwise): tables where every pair of input values appears together "
     "at least once, catching bugs caused by two settings interacting."),
    ("blackbox", "random_testing", "BlackBox_RandomTesting",
     "Random testing: hundreds of random inputs (fixed seed, so repeatable) checked against "
     "rules that must always be true, e.g. a score is never above the maximum points."),
    ("whitebox", "statement_coverage", "WhiteBox_StatementCoverage",
     "Statement coverage: the smallest set of tests that makes every line of code run."),
    ("whitebox", "branch_coverage", "WhiteBox_BranchCoverage",
     "Branch coverage: every if-decision (B1, B2, ... in the code) is made both True and False."),
    ("whitebox", "condition_coverage", "WhiteBox_ConditionCoverage",
     "Condition coverage (MC/DC): in every if with 'and'/'or', each small condition is shown "
     "to change the result on its own."),
    ("whitebox", "path_coverage", "WhiteBox_PathCoverage",
     "Path coverage: every route through each function from start to end (loops run 0, 1 "
     "and 2 times)."),
    ("whitebox", "symbolic_execution", "WhiteBox_SymbolicExecution",
     "Symbolic execution (research): inputs are treated as symbols, each route through the "
     "code gets a path condition, and each condition is solved to get a test input. Trees "
     "and conditions are in docs/symbolic_execution.md."),
    ("whitebox", "concolic_testing", "WhiteBox_ConcolicTesting",
     "Concolic testing (research): run a real input, record the route it took, flip the last "
     "decision to get the next input, and repeat until every route is explored."),
]


def find_username_folder():
    for name in sorted(os.listdir(ROOT)):
        if os.path.isdir(os.path.join(ROOT, name, "test", "blackbox")):
            return name
    raise SystemExit("No <username>/test/blackbox folder found")


def run(command, cwd=ROOT, stdin=None, env=None):
    result = subprocess.run(command, cwd=cwd, input=stdin, capture_output=True,
                            text=True, env=env)
    return result.returncode, result.stdout + result.stderr


def write(name, text):
    with open(os.path.join(EVIDENCE, name), "w", encoding="utf-8") as handle:
        handle.write(text)


def main():
    os.makedirs(EVIDENCE, exist_ok=True)
    username = find_username_folder()
    guide = ["# Evidence guide - Judge System (CO7095 Project 21)", "",
             "Every file in this folder was produced by `python3 make_evidence.py`.", ""]

    guide += ["## Working software", ""]
    for script, out_name, description in CHECKS:
        if not os.path.exists(os.path.join(ROOT, script)):
            print("skipped (missing):", script)
            continue
        code, output = run([sys.executable, script])
        write(out_name, output)
        status = "OK" if code == 0 else "ERROR"
        print("%-24s %-5s -> evidence/%s" % (script, status, out_name))
        guide += ["- **%s** (%s): %s" % (out_name, status, description)]

    demo_input = ("3\n2\nalice\nPass@1234\n6\nC1\nP1\nt\n"
                  "a, b = map(int, input().split())\nprint(a + b)\nEND\n8\nC1\n0\n"
                  "2\nadmin\nAdmin@123\n10\nC1\n14\nC1\nresults.csv\n0\n0\n")
    temp = tempfile.mkdtemp()
    env = dict(os.environ, PYTHONPATH=ROOT)
    code, output = run([sys.executable, os.path.join(ROOT, "main.py")], cwd=temp,
                       stdin=demo_input, env=env)
    csv_text = ""
    if os.path.exists(os.path.join(temp, "results.csv")):
        with open(os.path.join(temp, "results.csv")) as handle:
            csv_text = handle.read()
    shutil.rmtree(temp, ignore_errors=True)
    write("App_TextMenu_DemoRun.txt", output + "\n--- results.csv ---\n" + csv_text)
    print("%-24s %-5s -> evidence/App_TextMenu_DemoRun.txt" % ("main.py demo", "OK" if code == 0 else "ERROR"))
    guide += ["- **App_TextMenu_DemoRun.txt**: the real program used through its text menu: "
              "demo data loaded, alice logs in and submits a correct solution (AC, 100 points), "
              "views the scoreboard, then the admin views problem statistics and exports the "
              "results to CSV (the CSV content is at the end of the file).", ""]

    guide += ["## Testing (Member D: judge/scoring.py and judge/storage.py)", "",
              "For each technique there are two files: `..._TestResults.txt` (every test "
              "case by name and whether it passed) and `..._Coverage.txt` (how much of the "
              "code the tests ran: statements and branches). An HTML coverage report is in "
              "`coverage_html/<technique>/index.html`.", "",
              "| Technique | Tests | Result | Coverage | What it means |",
              "|---|---|---|---|---|"]
    summary = ["%-10s %-20s %6s %8s %9s" % ("Type", "Technique", "Tests", "Result", "Coverage"),
               "-" * 58]
    total_tests, percentages, all_ok = 0, [], True
    for kind, technique, prefix, description in TECHNIQUES:
        package = os.path.join(username, "test", kind, technique)
        code, output = run([sys.executable, "-m", "unittest", "discover", "-s", package,
                            "-t", ".", "-v"])
        write(prefix + "_TestResults.txt", output)
        ran = re.search(r"Ran (\d+) test", output)
        ran = int(ran.group(1)) if ran else 0
        ok = code == 0 and ran > 0
        data_file = os.path.join(ROOT, ".coverage_" + technique)
        run([sys.executable, "-m", "coverage", "run", "--branch", "--data-file=" + data_file,
             "--include=" + INCLUDE, "-m", "unittest", "discover", "-s", package, "-t", "."])
        cov = coverage.Coverage(data_file=data_file)
        cov.load()
        report = io.StringIO()
        percent = cov.report(file=report, show_missing=True)
        write(prefix + "_Coverage.txt", report.getvalue())
        cov.html_report(directory=os.path.join(EVIDENCE, "coverage_html", technique))
        os.remove(data_file)
        status = "PASS" if ok else "FAIL"
        all_ok = all_ok and ok
        total_tests += ran
        percentages.append(percent)
        summary.append("%-10s %-20s %6d %8s %8.1f%%" % (kind, technique, ran, status, percent))
        guide.append("| %s | %d | %s | %.1f%% | %s |" % (prefix, ran, status, percent, description))
        print("%-24s %-5s %4d tests %6.1f%%" % (technique, status, ran, percent))

    average = sum(percentages) / len(percentages)
    summary += ["-" * 58, "%-31s %6d %8s %8.1f%%" % ("TOTAL / average coverage", total_tests,
                                                    "ALL PASS" if all_ok else "SOME FAIL", average)]
    write("Summary_All_Tests.txt", "\n".join(summary) + "\n")
    guide += ["", "**Total: %d tests, %s, average coverage %.1f%%** (the brief's top band "
              "needs 85%%). Full table: `Summary_All_Tests.txt`." %
              (total_tests, "all passed" if all_ok else "SOME FAILED", average), "",
              "## Screenshots", "",
              "Screenshots (.png) in this folder show the same outputs on the developer's "
              "own computer in PyCharm.", ""]
    with open(os.path.join(EVIDENCE, "EVIDENCE_GUIDE.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(guide))
    print("\n" + "\n".join(summary))
    print("\nAll evidence is in the evidence/ folder. Start with evidence/EVIDENCE_GUIDE.md")


if __name__ == "__main__":
    main()