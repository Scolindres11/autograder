# Autograder CLI

This project is a tiny `uv`-based autograder. It takes:

- a folder with a regular `pytest` suite
- a folder with the project to grade

The grader runs the tests, computes a note, and prints a friendly summary.

## Why it is simple

The design stays intentionally small:

- the CLI only parses arguments and prints the report
- the grader only runs `pytest`, reads the JUnit XML report, and calculates the note
- test suites talk to the graded project through `AUTOGRADER_PROJECT_DIR`
- the graded project is also added to `PYTHONPATH` so tests can import from it directly

## Usage

```bash
uv sync
uv run autograder tests_assignment_1 assignment_1
```

Optional flags:

```bash
uv run autograder tests_assignment_1 assignment_1 --max-score 100 --passing-note 100
```

## Sample assignment

This repo includes:

- `assignment_1/`: a sample git repository
- `tests_assignment_1/`: a pytest suite that grades that repository

## Run the project tests

```bash
uv run pytest
```
