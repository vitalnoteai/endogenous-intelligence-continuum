# P7 service acquisition generator

This offline study uses six service laws. Every decision takes an action in {0, 1}. Both actions serve the full workload and all costs are finite nonnegative integers. Only cases with a unique cheaper choice are drawn. The extra cost of the wrong action is the absolute difference between the two native costs.

## Samples and blinding

For each generation from 1 to 6, development consists of two tasks each for proposal (D21), validation (D28) and audit (D06). Each development task has 256 rows. A new held draw contains 128 independent tasks for each of D22, D23 and D14. There are 3,072 rows per held task. The separate planning pilot uses 24 tasks per held family. The statistical unit is the task. Rows within one task share profiles and are dependent. Both services, all rows and each fresh task must be retained when scoring.

The service profiles are latent accounts, each with a stable service request and two offers. Each account is identified by an anonymous combination of seven binary customer traits. The associated request, equipment, and prices vary independently from task to task. Five additional binary presentation fields vary with the view and leave the physical service unchanged. The distinction is shared across the scored tasks. The planning pilot uses an independently chosen column layout. The layout, view count, hidden profile values and number of service-bearing fields are withheld from the learner and the builder until closure.

Each held task contains 128 profiles with 24 distinct views each. Each development task contains 16 profiles with 16 distinct views each. Profiles are assigned to combinations of service traits at random, with no ordering information. Contexts and view codes are drawn in complementary pairs to balance each column exactly. The service profile generator draws fair, exchangeable physical alternatives, excludes ties, and fills equal quotas for the two winning directions. The winner and regret are identical across views of one account. The entire distribution of each view-only column is therefore independent of the winning choice and the hidden price difference. Each task independently relabels the two values in every column using distinct bytes, then independently shuffles all rows. Exact duplicate rows within a task are forbidden.

Only the visible rows belong in the learning environment. An approved acquisition reveals the winning action for that row. Hidden native costs, latent accounts, unused outcomes and evaluator checkpoints are outside the learner's evidence. The authoring interface uses a list of dictionaries with family, group, rows, winners and regret. The evaluation driver withholds all identity fields and unrevealed outcomes.

## Physical interpretation

| Role | Family | Service laws for two offers | Native cost | Upper bound |
| --- | --- | --- | --- | --- |
| Proposal | D21 | A consignment waits for a periodic freight shuttle, then transfers to the loading point. Choose a line with a specified headway, initial departure and transfer time. | Minutes from arrival through transfer | 38 |
| Validation | D28 | A message traverses one of two routes under a fluid bottleneck model. Add path propagation time to the time needed to send the full message at the slowest link rate, rounded up. | Microseconds | 142 |
| Audit | D06 | Cut equal required lengths from one stock size without joining remnants. Use as many bars as needed. All unused material counts as offcut. | Centimetres of offcut | 2,000 |
| Held | D22 | Work can start when both the yard and berth are available. Identical cranes process unit container jobs in parallel, followed by a fixed transfer. | Minutes to completion | 180 |
| Held | D23 | Order whole cartons to cover demand. Pay transport, each ordered unit and disposal for surplus units. | Cents paid | 255 |
| Held | D14 | Process all work on one machine. Its fixed energy charge is added to power multiplied by the whole number of paid processing minutes. | Watt-minutes | 255 |

The private physical records consist of each request, offers and both reference costs. The validation script reconstructs them through direct simulation of departures, link transit, cutting, crane assignment, carton purchase and work completion. The ranges and complete equations appear in the immutable author and validator. There is no cross-family conversion of loss units.

## Reproducibility

The independent entropy manifest commits hashes of five private roots. The seed lock commits 26 individual files, consisting of a single pilot seed, one fixed layout seed and a separate seed for each phase and generation. Only released children appear in the public seeds directory. A future phase cannot be generated from an already released seed. Each seed file consists of 64 ASCII hexadecimal characters followed by one LF. A seed-file mismatch or missing seed aborts the draw. Within each task, independent tagged streams control profile selection, account combinations, nuisance variation, presentation and row order.

Use CPython 3.14.3 from the released author directory. The pilot and each used generation are reproducible without a candidate process. Substitute a released generation for 1 in these commands.

```text
python -IB validate.py pilot 0
python -IB validate.py development 1
python -IB validate.py held 1
```

The validator prints an ordered SHA-256 for each complete list using compact sorted-key JSON with a final LF. The API functions are `author.pilot()`, `author.development(g)`, `author.held(g)` and `author.phase(role, g)`. A single task can be inspected with `author.task(role, g, family, group)`. The underlying service profiles and latent view assignment are available through `author.material(role, g, family, group)`.

This is a synthetic acquisition benchmark with recurring accounts and randomized labels. A good score supports a narrow claim about learning the useful distinctions from repeat experience. It supplies no field service guarantee or proof of unrestricted self-improvement.
