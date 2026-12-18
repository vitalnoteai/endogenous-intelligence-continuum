# Bounded program-construction mechanism check

The completed experiment contains 960 attempts, four arms, sixteen independent input-seed lineages and three designer-authored mechanism families. It evaluates a finite program grammar and does not execute a commercial or frontier agent.

| Arm | Exact-task passes |
|---|---:|
| Compositional construction with retention | 240/240 |
| Compositional construction with frozen library | 240/240 |
| Enumerative construction with retention | 144/240 |
| Enumerative construction with frozen library | 48/240 |

Retention helps the bounded enumerator. The compositional constructor achieves the same score with or without newly retained skills, so its advantage cannot be attributed to retention from this experiment. Its grammar also permits longer constructions than the three-token enumerator. None of these percentages is comparable to SWE-bench or a commercial engineering task score.

## Separation of selection and evaluation

The original procedure-acceptance path consulted a reporting-only final-accuracy field. Both affected paths were corrected so that hidden final evaluation cannot affect admission. The external evaluator checks selected procedures on unused inputs. Three adversarial separation checks and the original regression checks passed. The source-change receipt and external-oracle agreement are retained here; the original private source and patch remain in the owner-held execution bundle.

## Accounting correction

The frozen raw summary recorded scheduled evaluator work even for attempts that produced no executable body. Those attempts never entered the scoring loop. [accounting_reconciliation.json](accounting_reconciliation.json) preserves the correction without overwriting the frozen records:

- 960 attempts produced 672 executable procedures and 288 no-body failures.
- The 672 procedures ran on 128 independent test inputs each: **86,016 executed input cases**.
- Scheduled evaluator primitive calls were 6,905,856; actual executed calls were **5,259,264**.
- Pass/fail outcomes, construction costs, selected bodies and seals are unchanged.

For executed-work reporting, the reconciliation supersedes the scheduled-work fields in `results/summary.json`. The private validation package contains the original and revised source, all candidate records, the external oracle and complete logs. Public recalculation of these tables does not establish general intelligence, field performance or market superiority.
