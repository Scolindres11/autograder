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
git clone https://github.com/mcallara/my-project.git
uv run autograder tests_assignment_1 my-project
```

To grade your assignment replace `mcallara` with your GitHub username.

Optional flags:

```bash
uv run autograder tests_assignment_1 my-project --max-score 100 --passing-note 100
```

## Sample assignment

This repo includes:

- `tests_assignment_1/`: a pytest suite that grades the assignment 1.

## Run the project tests

```bash
uv run pytest
```
