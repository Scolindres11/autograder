from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


class AutograderError(RuntimeError):
    """Raised when the autograder cannot run the requested suite."""


@dataclass(slots=True)
class TestResult:
    node_id: str
    name: str
    outcome: str
    note: float
    message: str = ""

    @property
    def passed(self) -> bool:
        return self.outcome == "passed"


@dataclass(slots=True)
class GradeReport:
    tests_dir: str
    project_dir: str
    max_score: float
    passing_note: float
    pytest_exit_code: int
    results: list[TestResult]
    session_message: str = ""

    @property
    def total_tests(self) -> int:
        return len(self.results)

    @property
    def passed_tests(self) -> int:
        return sum(1 for result in self.results if result.passed)

    @property
    def skipped_tests(self) -> int:
        return sum(1 for result in self.results if result.outcome == "skipped")

    @property
    def failed_tests(self) -> int:
        return self.total_tests - self.passed_tests - self.skipped_tests

    @property
    def current_note(self) -> float:
        return round(sum(result.note for result in self.results), 2)

    @property
    def passed(self) -> bool:
        return self.current_note >= self.passing_note and self.pytest_exit_code in {0, 1, 5}

    def to_text(self) -> str:
        lines = [
            "Autograder Summary",
            f"Project: {self.project_dir}",
            f"Tests:   {self.tests_dir}",
            "",
        ]

        for result in self.results:
            lines.append(
                f"{result.outcome.upper():7} {_format_number(result.note):>5}  {result.name}"
            )
            if result.message:
                lines.append(f"         {result.message}")

        if not self.results:
            lines.append("No test results were produced.")

        if self.session_message:
            lines.extend(["", self.session_message])

        lines.extend(
            [
                "",
                f"Passed tests: {self.passed_tests}/{self.total_tests}",
                f"Current note: {_format_number(self.current_note)}/{_format_number(self.max_score)}",
                f"Passing note: {_format_number(self.passing_note)}",
                f"Result: {'PASS' if self.passed else 'FAIL'}",
            ]
        )
        return "\n".join(lines)


def run_autograder(
    tests_dir: str | Path,
    project_dir: str | Path,
    *,
    max_score: float = 100.0,
    passing_note: float = 100.0,
) -> GradeReport:
    tests_path = _resolve_directory(tests_dir, "tests folder")
    project_path = _resolve_directory(project_dir, "project folder")

    with tempfile.TemporaryDirectory(prefix="autograder-") as temp_dir:
        xml_path = Path(temp_dir) / "report.xml"
        env = _build_environment(project_path)
        process = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                ".",
                "-q",
                f"--junitxml={xml_path}",
            ],
            cwd=tests_path,
            env=env,
            capture_output=True,
            text=True,
        )

        if not xml_path.exists():
            message = _first_non_empty_line(process.stderr) or _first_non_empty_line(
                process.stdout
            )
            raise AutograderError(
                "pytest did not produce a JUnit XML report"
                + (f": {message}" if message else ".")
            )

        results = _parse_junit_xml(xml_path, max_score=max_score)
        session_message = _build_session_message(process, results)
        return GradeReport(
            tests_dir=str(tests_path),
            project_dir=str(project_path),
            max_score=max_score,
            passing_note=passing_note,
            pytest_exit_code=process.returncode,
            results=results,
            session_message=session_message,
        )


def _resolve_directory(path: str | Path, label: str) -> Path:
    resolved = Path(path).expanduser().resolve()
    if not resolved.exists():
        raise AutograderError(f"The {label} does not exist: {resolved}")
    if not resolved.is_dir():
        raise AutograderError(f"The {label} is not a directory: {resolved}")
    return resolved


def _build_environment(project_path: Path) -> dict[str, str]:
    env = os.environ.copy()
    pythonpath = [str(project_path)]
    if env.get("PYTHONPATH"):
        pythonpath.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(pythonpath)
    env["AUTOGRADER_PROJECT_DIR"] = str(project_path)
    return env


def _parse_junit_xml(xml_path: Path, *, max_score: float) -> list[TestResult]:
    root = ET.parse(xml_path).getroot()
    testcases = list(root.iter("testcase"))
    note_per_test = max_score / len(testcases) if testcases else 0.0
    results: list[TestResult] = []

    for testcase in testcases:
        name = testcase.attrib.get("name", "unnamed test")
        classname = testcase.attrib.get("classname", "")
        node_id = f"{classname}::{name}" if classname else name

        outcome = "passed"
        message = ""
        note = note_per_test

        for tag in ("failure", "error", "skipped"):
            child = testcase.find(tag)
            if child is None:
                continue
            outcome = "failed" if tag in {"failure", "error"} else "skipped"
            message = _failure_message(child)
            note = 0.0
            break

        results.append(
            TestResult(
                node_id=node_id,
                name=_humanize_test_name(name),
                outcome=outcome,
                note=round(note, 2),
                message=message,
            )
        )

    return results


def _build_session_message(
    process: subprocess.CompletedProcess[str], results: list[TestResult]
) -> str:
    if process.returncode in {0, 1}:
        return ""
    if process.returncode == 5:
        return "Pytest did not collect any tests."

    message = _first_non_empty_line(process.stderr) or _first_non_empty_line(
        process.stdout
    )
    if message:
        return f"Pytest exited with code {process.returncode}: {message}"
    if results:
        return f"Pytest exited with code {process.returncode}."
    return "Pytest could not run the requested suite."


def _failure_message(node: ET.Element) -> str:
    message = node.attrib.get("message")
    if message:
        return " ".join(message.split())

    first_line = _first_non_empty_line(node.text)
    if not first_line:
        return ""

    if "E   " in first_line:
        return first_line.split("E   ", 1)[1].strip()
    return " ".join(first_line.split())


def _first_non_empty_line(text: str | None) -> str:
    if not text:
        return ""
    for line in text.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped
    return ""


def _humanize_test_name(name: str) -> str:
    if name.startswith("test_"):
        name = name[5:]
    return name.replace("_", " ").strip().capitalize() or "Unnamed test"


def _format_number(value: float) -> str:
    if value.is_integer():
        return str(int(value))
    return f"{value:.2f}".rstrip("0").rstrip(".")
