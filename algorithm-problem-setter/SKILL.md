---
name: algorithm-problem-setter
description: Use when creating, revising, validating, or packaging a Korean programming-contest problem with a BOJ-style statement, validator, generator, judging data, and separate statement/test outputs; do not use for requests that only solve an existing problem.
---

# Algorithm Problem Setter

Create contest-ready problems after one consolidated content confirmation. Once the brief is confirmed, continue through statement, solution, judging artifacts, verification, and packaging without intermediate approval stops.

## Single confirmation

Collect the supplied title or concept, required algorithm, difficulty, constraints, desired test count, limits, output location, and restrictions. Fill missing values with safe defaults whenever possible.

Present one compact confirmation brief containing the formal task, intended solution, why the target algorithm is necessary, constraints, limits, test count, output location, and wrong approaches the tests should attack. Ask for confirmation exactly once. A reply that approves the brief, or supplies changes and instructs you to proceed, confirms it. After the user's confirming reply, complete every remaining stage without another content approval. Urgency or a deadline does not remove this single confirmation.

## Statement

Fully read `references/statement-rules.md`. Write the title, problem, input, output, and samples in the required independent blocks. Independently calculate every sample with the intended solution, then compare variables and constraints against the confirmed brief. Continue directly to the solution.

## Solutions

Fully read `references/code-rules.md`. Provide a C++17 reference solution; include Python 3 or Java 21 only when requested in the confirmed brief. Compile and execute every included solution on every sample. Correct failures and continue directly to judging artifacts.

## Judging artifacts

Fully read `references/judging-rules.md` and `references/package-layout.md`. Build the judging artifacts directly. Do not present a separate judging plan or request its approval. Create at least 20 applicable deterministic cases across minimum, maximum, boundary, random, adversarial, wrong-solution, overflow, exceptional, and performance categories, then create deterministic generator commands, a validator, generator, tests, manifest, and README. Generate every `.out` with the compiled reference solution and continue directly to packaging.

## Package

Fully read `references/package-layout.md`. Resolve `scripts/problem_package.py` relative to this skill's own base directory (the path reported when this skill was loaded), never relative to the current working directory. First run:

```sh
python3 <skill-base-directory>/scripts/problem_package.py <problem-root>
```

This rewrites `.out` files in place with the reference solution's output — expected, not a bug. Correct every failure at the earliest affected stage, automatically rebuild invalidated downstream artifacts, and rerun verification. Do not bypass verification. Only after it succeeds, run:

```sh
python3 <skill-base-directory>/scripts/problem_package.py <problem-root> --output-dir <output-dir>
```

Return `<slug>-problem.md` and `<slug>-tests.zip` separately. The ZIP contains only matching `.in/.out` pairs. Summarize test count, languages, limits, whether the memory limit was actually enforced on this platform, coverage, and verification result.

## Revision Rules

- A formal-task or constraint change invalidates the statement and every downstream artifact.
- Statement wording that changes a number or meaning invalidates samples.
- A solution change invalidates every judging output and the package.
- A validator or generator change invalidates affected pairs and the package.

A user-directed revision after confirmation authorizes rebuilding the affected artifacts; do not request another content approval. Pause only when required permission, a destructive action outside the confirmed scope, or missing information without a safe default prevents continued work.

## Completion Rule

Do not claim completion until packaging JSON has `"ok": true` and its reported statement file and tests ZIP both exist.
