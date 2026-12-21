# Beta decision on capacity recovery

I approve enabling automatic sparse recovery when the dense solver declines a valid project for capacity. Keep the frozen dense solver available for rollback. I withhold P11 approval.

The engineering test used revision `9176dd824da6a38d208e4c721163331904a7c19c`. Its dense and adaptive arms used the same retained planning policy. The recovery code catches the dense capacity exception, joins feasible partial assignments and checks the final witness. I found no task identifiers, case rules or answer keys in that path. The controller assigns labels outside the solver.

| Group | Dense complete | Adaptive complete | Recovered |
|---|---:|---:|---|
| Original regression projects | 13/14 | 14/14 | A06 |
| New parameters in the seven areas | 13/14 | 14/14 | C06 |
| Separate stress projects | 0/2 | 2/2 | C08 and D08 |

Every original and fresh project remains in the report. Both stages of all four dense refusals passed through sparse recovery with correct counts, optimum, tie count and witness. The 52 stages already correct under dense execution retained the same answers and computation traces. The dense regression answers match the original reuse arm. No new incorrect delivery or lost success occurred.

The reviewers agreed on every reference triple, all 120 stage grades and all 60 project grades. Both signed blind locks preceded disclosure of the submission labels. My independent checks cover the published seals, exact prompts, slot assignment, output grades and logged work. The most demanding probe count was 11,626,053 of 12,000,000 on C08. The first stages of A06 and C06 needed a streamed join. The per-chunk limits are separate from total materialization and probe limits. None of these results establishes a peak memory guarantee outside the tested conditions.

The recovery algorithm was supplied after the original competition. Its join choices depend on the relations in each problem. The seven new parameter variants per reviewer are related to earlier projects. I exclude them from independent P11 sample counts, and report the two targeted stress tests separately. The original competition still has a loss on A06. No competing systems or human experts ran in this follow-up, and it cannot support a comparative time or cost claim.

## Replay

Run `python -B replay.py` from the installed beta/transfer folder with Python 3.14, NumPy 2.5.4 and cryptography. An optional first argument specifies a different parent directory for the A, B and retryA through retryD run logs. Replay verifies the signed grader inputs and recorded traces and recomputes the blinded grades. It reads local files only. Use the frozen controller separately to rerun the solver.
