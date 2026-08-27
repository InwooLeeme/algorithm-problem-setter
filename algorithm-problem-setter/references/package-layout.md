# Package Layout

## Manifest

- Require `slug`, `time_limit_ms`, `memory_limit_mb`, `reference_solution`, `validator`, `generator`, `checker`, and `tests_dir`.
- Match slug with `[a-z0-9]+(?:-[a-z0-9]+)*`.

## Internal Working Tree

- Fixed paths (not manifest-configurable): `statement/problem.md`, `judging/generator-script.txt`, `README.txt`.
- Manifest-configurable paths: `reference_solution`, `validator`, `generator` (conventionally `solutions/solution.cpp`, `judging/validator.cpp`, `judging/generator.cpp`).
- At least 20 matching `.in`/`.out` test pairs under the manifest's `tests_dir`.
- Python, Java, and a custom checker are not the version 1 default.

## Public Outputs

- Copy `statement/problem.md` byte-for-byte to `<slug>-problem.md`.
- The root of `<slug>-tests.zip` contains only .in/.out files, arranged as matching .in/.out pairs.
- Exclude solution, judging, manifest, and README.
- Produce two outputs per problem, named by slug.

## Verification Side Effects

Running the verifier — with or without `--output-dir` — rewrites every `.out` file in place with the compiled reference solution's exact output bytes. This is expected: it is how `.out` files stay reference-solution-authoritative. Do not treat post-verification diffs in `.out` files as unexpected.

## Platform Limitation

On Darwin (macOS), `memory_limit_mb` is not enforced — the process runner skips its memory limit hook there because Darwin's `RLIMIT_AS` behaves like `RLIMIT_RSS` and rejects any limit, even for trivial processes. The verification report's `memory_limit_enforced` field reflects whether the limit was actually applied on the current platform.
