from __future__ import annotations

from pathlib import Path

import pytest

from autograder.grader import run_autograder


def test_run_autograder_scores_each_test_evenly(tmp_path: Path) -> None:
    tests_dir = tmp_path / "tests"
    project_dir = tmp_path / "project"
    tests_dir.mkdir()
    project_dir.mkdir()

    (project_dir / "answer.txt").write_text("hello\n", encoding="utf-8")
    (tests_dir / "test_suite.py").write_text(
        """
from pathlib import Path
import os

PROJECT_DIR = Path(os.environ["AUTOGRADER_PROJECT_DIR"])

def test_answer_file_exists():
    assert (PROJECT_DIR / "answer.txt").exists()

def test_answer_file_contains_expected_text():
    assert (PROJECT_DIR / "answer.txt").read_text(encoding="utf-8") == "hello\\n"

def test_extra_file_exists():
    assert (PROJECT_DIR / "extra.txt").exists()
""".strip(),
        encoding="utf-8",
    )

    report = run_autograder(tests_dir, project_dir)

    assert report.total_tests == 3
    assert report.passed_tests == 2
    assert report.current_note == pytest.approx(66.66, abs=0.01)
    assert report.passed is False


def test_text_report_is_easy_to_scan(tmp_path: Path) -> None:
    tests_dir = tmp_path / "tests"
    project_dir = tmp_path / "project"
    tests_dir.mkdir()
    project_dir.mkdir()

    (tests_dir / "test_suite.py").write_text(
        """
def test_simple_name():
    assert True
""".strip(),
        encoding="utf-8",
    )

    report = run_autograder(tests_dir, project_dir)
    text = report.to_text()

    assert "Autograder Summary" in text
    assert "Simple name" in text
    assert "Current note: 100/100" in text
