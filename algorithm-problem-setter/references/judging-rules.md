# Judging Rules

## Coverage

- Provide at least 20 deterministic `.in/.out` pairs.
- Cover applicable minimum, maximum, boundary, random, structured adversarial, common-wrong-solution, overflow, exceptional, and performance cases.
- Record the seed and category in `README.txt`.

## Programs

- Provide a C++17 validator that enforces values and structure.
- Reject trailing non-whitespace tokens and allow a normal final newline.
- Provide a deterministic C++17 generator with an explicit seed.
- Use V1 exact token comparison.

## Output Authority

- Generate every `.out` with the compiled reference solution.
- Never hand-write judging output.
- Re-run the reference solution and compare tokens before final output.
