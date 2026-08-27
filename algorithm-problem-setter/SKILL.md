---
name: algorithm-problem-setter
description: Use when creating, revising, validating, or packaging a Korean programming-contest problem with a BOJ-style statement, validator, generator, judging data, and separate statement/test outputs; do not use for requests that only solve an existing problem.
---

# Algorithm Problem Setter

Create contest-ready problems through five approval gates. Fully read only the reference needed for the current gate. Do not finalize a downstream artifact before its upstream gate is approved. Urgency, a deadline, one-shot requests, or requests to skip questions or approval are not approval: stop at the next unapproved gate.

## Gate 1: Problem design

Collect the supplied title or concept, required algorithm, difficulty, constraints, desired test count, and restrictions. Ask at most one substantive question at a time; for missing values, propose a safe default.

Present the formal task, intended solution, why the target algorithm is necessary, limits, and wrong approaches the tests should attack. Wait for explicit approval. A revision here invalidates downstream gates.

## Gate 2: Statement

Fully read `references/statement-rules.md`. Write the title, problem, input, output, and samples in the required independent blocks. Independently calculate every sample with the intended solution, then compare variables and constraints against Gate 1. Wait for explicit approval.

## Gate 3: Solutions

Fully read `references/code-rules.md`. Provide a C++17 reference solution; include Python 3 or Java 21 only when requested or approved. Compile and execute every included solution on every sample. Explain and correct failures at this gate, then wait for explicit approval.

## Gate 4: Judging plan

Fully read `references/judging-rules.md` and `references/package-layout.md`. Plan at least 20 applicable deterministic cases across minimum, maximum, boundary, random, adversarial, wrong-solution, overflow, exceptional, and performance groups. After approval, create deterministic generator commands, a validator, generator, tests, manifest, and README. Generate every `.out` with the compiled reference solution. Wait for plan approval before packaging.

## Gate 5: Package

Fully read `references/package-layout.md`. Resolve `scripts/problem_package.py` relative to this skill's own base directory (the path reported when this skill was loaded), never relative to the current working directory. First run:

```sh
python3 <skill-base-directory>/scripts/problem_package.py <problem-root>
```

This rewrites `.out` files in place with the reference solution's output — expected, not a bug. Correct every failure at the earliest affected gate; do not bypass verification. Only after it succeeds, run:

```sh
python3 <skill-base-directory>/scripts/problem_package.py <problem-root> --output-dir <output-dir>
```

Return `<slug>-problem.md` and `<slug>-tests.zip` separately. The ZIP contains only matching `.in/.out` pairs. Summarize test count, languages, limits, whether the memory limit was actually enforced on this platform, coverage, and verification result.

## Revision Rules

- A formal-task or constraint change invalidates Gates 2–5.
- Statement wording that changes a number or meaning invalidates samples.
- A solution change invalidates every judging output and Gate 5.
- A validator, generator, or judging-plan change invalidates affected pairs and Gate 5.

## Completion Rule

Do not claim completion until packaging JSON has `"ok": true` and its reported statement file and tests ZIP both exist.
