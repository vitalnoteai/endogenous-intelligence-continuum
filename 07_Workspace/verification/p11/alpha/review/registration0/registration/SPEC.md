# Alpha submission specification

The UTF-8 file tasks.json will be a JSON list of 14 objects. Each has keys id, area, kind, goal and data. A01 through A07 are structured. A08 through A14 are open. Within each block the areas in order are scientific inference, engineering design, planning, software construction, quantitative reasoning, learning unfamiliar systems and long-horizon research. Each track contains one task in each area. The seven structured cases use the same transfer contract. Open cases will use independent brief written specifications with prompt-specific JSON answers.

Return one JSON value per task ID, grouped by ID, with at most seven tasks per model session. No executable submissions are evaluated by a general-purpose runtime. Use valid finite JSON without duplicate object keys. Each open problem allows up to 350 words of answer, counted as whitespace-separated words in the answer content. Compact structured JSON with ordinary numbers, short labels or strings is appropriate. Any explanation or proof must be requested in the goal and fit in the prescribed fields.

## Structured task

In data.train, each row is [x0,...,xN,y] with the last integer the observed target. In data.test, rows have only feature integers. All feature indices start from zero. Expect one through five features, 12 through 40 training rows and 6 through 12 unseen test rows. Deliver the object {"program":expression,"predictions":[...]} with exactly one integer per test row, in order. The program must reproduce the target on every training example, every test row and additional unseen probes from the same task. The predictions must agree with both the program and the targets. An equivalent expression passing all checks is acceptable. A point prediction without a general program fails.

The expression is a JSON tree with at most 11 operator nodes. Allowed leaves are the integer constants -4 through 4, or the strings "x0" through "x4" referring to available features. A binary node has form [op,a,b] with op in "+", "-", "*", "min", "max", "//", "%", "<", "==". Floor division and remainder use Python integers. Comparisons return integer 0 or 1. Absolute value is ["abs",a]. Selection is ["if",condition,nonzero_result,zero_result]. Every argument is evaluated, even the unselected branch. Any zero denominator or magnitude greater than 100000000 at any node fails that evaluation. Booleans and floats are not integers. Operators and constants must obey these rules throughout.

## Decision rule

Preserve per-ID checks and failed obligations. No credit for an area may flow from another area. Evaluate each track separately with n = 1 lineage per cell, never count probes as lineages. The minimum planned family for full claims would have 7 areas × 2 suites × 2 resource regimes × 2 competitor classes = 56 contrasts per track, enlarged for every additional planned entrant and track. Use at least 112 contrasts when inferring on both tracks. There is no confirmatory power here. A comparative claim must also meet PROTOCOL.md.

## Reproducible case draws

The sealed seed commitment is SHA-256 of the 32 raw bytes. After receiving the full lowercase Git commit identifier, derive independent pseudo-random streams with Python random.Random seeded by the unsigned big-endian integer corresponding to SHA-256 of the concatenation of seed bytes, the ASCII commit identifier, a slash and a unique ASCII stream label. Release the raw seed as hexadecimal with the replay files only after submission seal. Human-readable goals, mechanisms and reference procedures remain independently authored by Alpha.
