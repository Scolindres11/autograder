from __future__ import annotations

import argparse
import sys

from .grader import AutograderError, run_autograder


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="autograder",
        description="Run a pytest suite against a project folder and compute a note.",
    )
    parser.add_argument("tests_dir", help="Folder containing the pytest suite.")
    parser.add_argument("project_dir", help="Folder containing the project to grade.")
    parser.add_argument(
        "--max-score",
        type=float,
        default=100.0,
        help="Maximum possible note. Defaults to 100.",
    )
    parser.add_argument(
        "--passing-note",
        type=float,
        default=100.0,
        help="Minimum note required to pass. Defaults to 100.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        report = run_autograder(
            tests_dir=args.tests_dir,
            project_dir=args.project_dir,
            max_score=args.max_score,
            passing_note=args.passing_note,
        )
    except AutograderError as error:
        parser.exit(2, f"Error: {error}\n")

    sys.stdout.write(report.to_text())
    sys.stdout.write("\n")
    return 0 if report.passed else 1
