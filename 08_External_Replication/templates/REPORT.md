# Replication report

- Replicating team:
- Protocol version and registration link:
- Replicator registration link:
- Environment (`python -VV`, OS, architecture):
- Dates run (UTC):
- Highest tier passed:

## Tier results

| Tier | Status (PASS / FAIL / NOT ATTEMPTED / SPEC INSUFFICIENT) | Raw output and SHA-256 | Notes |
| --- | --- | --- | --- |
| 0 | | | |
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 (label: 4A / 4B / 4C) | | | |

## Tier 2 values

Paste the output of `check_tier2.py`, including the line with the registered hash.

## Tier 4 endpoints

| Endpoint | Observed | Pass rule | Verdict |
| --- | --- | --- | --- |
| S1 identification | | Wilson lower > 80% | |
| S2 false promotion | | Wilson upper < 10% | |
| S3 error reduction | | direction only | |
| S4 rule audit | | zero violations | |
| G1 relative-gate false promotion | | Wilson upper < 10% | |
| G2 relative vs absolute gate | | McNemar p < 0.05, more relative-only successes | |
| G3 near misses | | reported | |
| C1 integrated vs reactive | | >= 21/30 wins, median reduction >= 50% | |
| C2 integrated vs current-only | | same | |
| C3 integrated vs recursive-global | | Wilcoxon one-sided p < 0.025 | |
| C4 planning-cost ratio | | reported | |

## Discordances

| Check | Class (Environment / Spec insufficient / Data discrepancy / Non-replication / Protocol deviation) | Description |
| --- | --- | --- |

## Deviations

Link `DEVIATIONS.md`.

## Maintainer response

Appended by the maintainer below this line. The maintainer may not edit any text above it.
