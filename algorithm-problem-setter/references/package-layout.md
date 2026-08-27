# Package Layout

## Manifest

- Require `slug`, `time_limit_ms`, `memory_limit_mb`, `reference_solution`, `validator`, `generator`, `checker`, and `tests_dir`.
- Match slug with `[a-z0-9]+(?:-[a-z0-9]+)*`.

## Internal Working Tree

- Include statement, solution, validator, generator, generator-script, README, and at least 20 `.in/.out` pairs.
- Python, Java, and custom checker are not V1 default.

## Public Outputs

- Copy `statement/problem.md` byte-for-byte to `<slug>-problem.md`.
- The root of `<slug>-tests.zip` contains only .in/.out files, arranged as matching .in/.out pairs.
- Exclude solution, judging, manifest, and README.
- Produce two outputs per problem, named by slug.
