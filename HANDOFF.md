# Codex App Handoff

## Goal

Implement and install the personal `algorithm-problem-setter` skill described in:

- `docs/superpowers/specs/2026-08-27-algorithm-problem-setter-skill-design.md`
- `docs/superpowers/plans/2026-08-27-algorithm-problem-setter-skill.md`

## Current State

- A dedicated Git repository is initialized on branch `main`.
- `Manifest`, `PackageError`, and `load_manifest()` are implemented.
- The two manifest tests pass.
- `algorithm-problem-setter/tests/test_runner.py` has been written first as the RED step for Task 2.
- `runner.py` does not exist yet, so the runner tests intentionally fail with `ModuleNotFoundError`.

Continue from Task 2 of the implementation plan. Preserve the RED-GREEN-REFACTOR sequence.

## First Commands

```bash
git status --short
python3 -m unittest algorithm-problem-setter/tests/test_problem_package.py -v
python3 -m unittest algorithm-problem-setter/tests/test_runner.py -v
```

Expected state:

- Manifest tests: 2 pass.
- Runner tests: fail because `runner.py` has not been implemented.

## Codex App Starter Prompt

```text
Read HANDOFF.md, the design spec, and the implementation plan completely.
Continue implementing the algorithm-problem-setter personal skill from Task 2.
Use the applicable skill-creator, writing-skills, test-driven-development,
executing-plans, and verification-before-completion workflows. Preserve the
current intentional RED test, implement each task sequentially, validate the
final skill, commit every completed task, and do not claim completion until the
full unit test suite and the end-to-end 20-case package test pass.
```

## Product Boundary

The first deliverable is a standalone personal skill for Codex App. Packaging it as a personal plugin for use in ChatGPT web is a separate follow-up task.
