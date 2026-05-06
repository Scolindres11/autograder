from __future__ import annotations

import os
from pathlib import Path
import subprocess

import pytest


FILE1_LINES = [
    "This is the first line.",
    "This is the second line.",
    "This is the third line.",
    "This is the fourth line.",
    "This is the fifth line.",
    "This is the sixth line.",
]
FILE2_TEXT = "This is the first line."
FEATURE_REF = "origin/feature"


@pytest.fixture(scope="session")
def project_dir() -> Path:
    project = os.environ.get("AUTOGRADER_PROJECT_DIR")
    assert project, "AUTOGRADER_PROJECT_DIR is not set."
    return Path(project)


def git(project_dir: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=project_dir,
        capture_output=True,
        text=True,
        check=check,
    )


def branch_exists(project_dir: Path, branch: str) -> bool:
    return git(project_dir, "rev-parse", "--verify", branch, check=False).returncode == 0


def show_file(project_dir: Path, ref: str, path: str) -> str | None:
    result = git(project_dir, "show", f"{ref}:{path}", check=False)
    if result.returncode != 0:
        return None
    return result.stdout.rstrip("\n")


def commits(project_dir: Path, revspec: str, *extra_args: str) -> list[str]:
    result = git(project_dir, "rev-list", "--reverse", revspec, *extra_args)
    return [line for line in result.stdout.splitlines() if line]


def test_project_is_a_git_repository(project_dir: Path) -> None:
    result = git(project_dir, "rev-parse", "--is-inside-work-tree")
    assert result.stdout.strip() == "true"


def test_main_exists(project_dir: Path) -> None:
    assert branch_exists(project_dir, "main")


def test_feature_exists(project_dir: Path) -> None:
    assert branch_exists(project_dir, FEATURE_REF)


def test_feature_includes_tip_of_main(project_dir: Path) -> None:
    merge_base = git(project_dir, "merge-base", "main", FEATURE_REF).stdout.strip()
    main_tip = git(project_dir, "rev-parse", "main").stdout.strip()
    assert merge_base == main_tip


def test_main_file1_contains_exactly_three_lines(project_dir: Path) -> None:
    file1 = show_file(project_dir, "main", "file1.txt")
    assert file1 is not None
    assert file1.splitlines() == FILE1_LINES[:3]


def test_main_does_not_contain_file2(project_dir: Path) -> None:
    assert show_file(project_dir, "main", "file2.txt") is None


def test_feature_file1_contains_exactly_six_lines(project_dir: Path) -> None:
    file1 = show_file(project_dir, FEATURE_REF, "file1.txt")
    assert file1 is not None
    assert file1.splitlines() == FILE1_LINES


def test_feature_file2_exists_and_contains_the_expected_text(project_dir: Path) -> None:
    assert show_file(project_dir, FEATURE_REF, "file2.txt") == FILE2_TEXT


def test_main_contains_three_incremental_milestones_for_file1(project_dir: Path) -> None:
    history = commits(project_dir, "main", "--", "file1.txt")
    assert len(history) == 3

    assert show_file(project_dir, history[0], "file1.txt").splitlines() == FILE1_LINES[:1]
    assert show_file(project_dir, history[1], "file1.txt").splitlines() == FILE1_LINES[:2]
    assert show_file(project_dir, history[2], "file1.txt").splitlines() == FILE1_LINES[:3]


def test_feature_contains_two_incremental_milestones_after_branching(project_dir: Path) -> None:
    history = commits(project_dir, f"main..{FEATURE_REF}")
    assert len(history) == 2

    assert show_file(project_dir, history[0], "file1.txt").splitlines() == FILE1_LINES[:4]
    assert show_file(project_dir, history[0], "file2.txt") == FILE2_TEXT
    assert show_file(project_dir, history[1], "file1.txt").splitlines() == FILE1_LINES
    assert show_file(project_dir, history[1], "file2.txt") == FILE2_TEXT
