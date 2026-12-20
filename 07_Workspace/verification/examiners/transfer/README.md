# Transfer study evidence

A separate AI evaluator prepared and scored these synthetic cases on the same machine as the implementation work. This provides a procedural blind. It does not establish independent third-party validation or secure isolation. The released cases are suitable for reproduction and regression tests. Future blind evaluations need fresh cases.

The four families test new instances of known program types. Their targets depend on synthetic conventions, so performance here makes a limited claim about this distribution. The [study design](spec.md), [development report](development.report.json) and [final report](final.report.json) give the rules, counts and accuracies. The primary comparison is the candidate versus the frozen EIC baseline on all 400 final cases.

## Final result

The candidate scored 397/400 (99.25%) against 150/400 (37.50%) for frozen EIC. The 61.75 percentage point improvement passes the precommitted criterion. The candidate gained 248 cases and lost one. The remaining 151 had equal correctness. The primary two-sided exact McNemar test gives p = 5.52715e-73. Every system emitted a valid symbol on every case.

| Family | Candidate | Frozen EIC | Pooled vote | Exact vote | Last event |
| --- | ---: | ---: | ---: | ---: | ---: |
| Demand | 100 | 38 | 38 | 38 | 40 |
| Grants | 98 | 38 | 32 | 38 | 33 |
| Rotation | 99 | 41 | 39 | 42 | 43 |
| Zones | 100 | 33 | 33 | 33 | 33 |
| All 400 | 397 | 150 | 142 | 151 | 149 |

Each family contains 100 cases. The frozen candidate received all 400 shuffled, unlabeled histories in one call. The primary result measures transfer within these four synthetic families after development examples were available.

## Verify the recorded evidence

From this folder, use Python 3.14 (originally 3.14.3) and its standard library.

~~~sh
python -B verify.py
~~~

The command regenerates both splits in a temporary directory using the published seeds. It checks the original commitments for the source, inputs and keys, recomputes the three simple comparators, and re-scores the saved predictions against every target. It also verifies the release checksums. It requires no network access or model execution.

## Replay both models

Use the repository's Python environment with both Git commits available locally. Run from this folder inside the checkout.

~~~sh
python -B verify.py --replay
~~~

For a standalone copy, add the option --repo followed by the repository root. Replay reads the revisions recorded in [release.json](release.json) using local Git archives. It checks every archived baseline source and model file against the original commitment. ZIP metadata and compression can vary by platform, so the original ZIP container hash is retained for reference. The verifier replays the baseline on both splits and the candidate on the final split, checking every token. Prediction subprocesses receive only a JSON array of event histories and queries.

## Provenance

The pre-exam SHA-256 digest of [commit.json](commit.json) was 18fd76e7e19124a99e379d2ef30fdb1511ab0bd15f07cb4ab924166761583cc9. That manifest identifies the original generator, private seeds, scorer, prediction adapter, specification, data files and archived baseline. The saved outputs, reports, release metadata and verification utility were added for publication. SHA256SUMS detects accidental changes to the release files. The external precommitment provides the reference for comparing the original study bytes.

The bundle recreates deterministic data files on demand. The original scorer assumes the private evaluation directory layout. Use the verification command above to reconstruct the needed files without modifying the checkout.
