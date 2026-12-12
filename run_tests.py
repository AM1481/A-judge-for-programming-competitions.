"""Run every Member D test package with coverage and print a summary table.

    python run_tests.py            # all 10 packages, table of tests + coverage
    python run_tests.py --html     # also writes an HTML report per package to htmlcov/

Coverage is measured on Member D's code only (judge/scoring.py, judge/storage.py)
with statement AND branch coverage switched on.
"""

import io
import os
import re
import subprocess
import sys

import coverage

ROOT = os.path.dirname(os.path.abspath(__file__))
INCLUDE = ["judge/scoring.py", "judge/storage.py"]
TECHNIQUES = [
    ("blackbox", "category_partition"),
    ("blackbox", "boundary_value"),
    ("blackbox", "combinatorial"),
    ("blackbox", "random_testing"),
    ("whitebox", "statement_coverage"),
    ("whitebox", "branch_coverage"),
    ("whitebox", "condition_coverage"),
    ("whitebox", "path_coverage"),
    ("whitebox", "symbolic_execution"),
    ("whitebox", "concolic_testing"),
]


def find_username_folder():
    """The folder named after the student's username that contains test/blackbox."""
    for name in sorted(os.listdir(ROOT)):
        if os.path.isdir(os.path.join(ROOT, name, "test", "blackbox")):
            return name
    raise SystemExit("No <username>/test/blackbox folder found in " + ROOT)


def run_package(package_dir, data_file):
    command = [sys.executable, "-m", "coverage", "run", "--branch",
               "--data-file=" + data_file, "--include=" + ",".join(INCLUDE),
               "-m", "unittest", "discover", "-s", package_dir, "-t", "."]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    output = result.stdout + result.stderr
    ran = re.search(r"Ran (\d+) test", output)
    failed = re.search(r"failures=(\d+)", output)
    errors = re.search(r"errors=(\d+)", output)
    return (int(ran.group(1)) if ran else 0,
            int(failed.group(1)) if failed else 0,
            int(errors.group(1)) if errors else 0,
            result.returncode == 0, output)


def main():
    html = "--html" in sys.argv
    username = find_username_folder()
    print("Member D tests for user folder:", username)
    print("Coverage measured on:", ", ".join(INCLUDE), "(statements + branches)\n")
    header = "%-10s %-20s %6s %6s %8s %9s" % ("Type", "Technique", "Tests", "Failed", "Result", "Coverage")
    print(header)
    print("-" * len(header))
    totals, percentages, all_ok = 0, [], True
    for kind, technique in TECHNIQUES:
        package_dir = os.path.join(username, "test", kind, technique)
        data_file = os.path.join(ROOT, ".coverage_" + technique)
        ran, failed, errors, ok, output = run_package(package_dir, data_file)
        cov = coverage.Coverage(data_file=data_file)
        cov.load()
        percent = cov.report(file=io.StringIO())
        if html:
            cov.html_report(directory=os.path.join(ROOT, "htmlcov", technique))
        print("%-10s %-20s %6d %6d %8s %8.1f%%" % (kind, technique, ran, failed + errors,
                                                    "PASS" if ok else "FAIL", percent))
        if not ok:
            all_ok = False
            print(output)
        totals += ran
        percentages.append(percent)
    print("-" * len(header))
    print("%-31s %6d %15s %8.1f%%" % ("TOTAL / average coverage", totals,
                                      "ALL PASS" if all_ok else "SOME FAIL",
                                      sum(percentages) / len(percentages)))
    if html:
        print("\nHTML reports written to htmlcov/<technique>/index.html")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
