# P0 to P12: completion rules and real status (2026-12-21)

P12 requires P0 to P11. This table applies the owner's rule from 2026-12-21: **if an engineering fix contributed to a completion, the completion is not EIC's own.** Every study below also used two AI reviewers on one shared host, never a human or institution, so "passed" always means "passed under digital review".

Two readings of the owner's rule give different answers, so both columns are shown.

* **Strict reading.** Any engineer change made after a failure, which the later pass depended on, makes that pass engineer-assisted, even on fresh cases.
* **Baseline reading.** This is the plan's own P7 rule ("a human-supplied repair starts a new engineering baseline"). The repaired build is frozen, and it must then pass a draw it has never seen, with no further change. The pass then counts for that build. A fix that was tested on the same cases that exposed it remains engineer-assisted.

| P | Completion rule (ENGINEERING_PLAN.md) | What happened | Strict | Baseline | Needs outside humans? |
|---|---|---|---|---|---|
| P0 | Reproduce the two studies, verify inventory, run tests | Replays pass. Reproduced on Linux, macOS and Windows by PR 10 CI | Own | Own | No |
| P1 | Evaluator replays every score and catches leakage, duplicates, altered outcomes, overruns and invalid plans | The first exam failed 6 schedules. The engineer added a feasibility check, after which a fresh second draw passed. The same 76 probes passed after 32 evaluator defects were fixed | Assisted | Own (fresh second draw) | No |
| P2 | Preserve decisions under unit or name changes, detect inconsistencies, recompute | Passed first time on frozen e2ab397: 36/36 forecasts | Own | Own | No |
| P3 | ≥20% fewer simulator calls, or a preregistered gain at equal cost | Passed first time at b9d8a06. Optimal in all 96 groups and beat all six designs | Own | Own | No |
| P4 | New procedure improves ≥3 unrelated families, with controls, removal/restore and reuse | Passed on the frozen run. An author fix came before any draw or learner run | Own | Own | No |
| P5 | 3 independently authored sets of ≥4 families. ≥3 still gain after removing the top contributor. Deceptive matches refused | T51 failed, the engineer repaired it (362aabb), and the **same observations** were replayed | Assisted | **Assisted: needs a fresh draw** | The plan says "independently authored". AI authors are the digital substitute |
| P6 | ≥80/100 localized, ≥60 verified repairs, ≤5 unnecessary changes, gains on natural failures | The counted results (100/100) were unchanged by the later correction, which only made it hold 16 partial predictions. A blind panel of 20 new pairs then passed | Own on counted thresholds | Own | No |
| P7 | 3 consecutive EIC-authored generations, each better, >10% savings, fresh families | After the planning failures, the builder added an ordering choice and a training loss. The scored sequence was fresh and had no mid-series change | Assisted | Own (fresh sequence) | No |
| P8 | 3 fresh campaigns across all 30 domains. Every domain improves. Interruption, recovery and rollback | 90/90 passed with no repairs. Portable replay is in PR 10 | Own | Own | No |
| P9 | **Outside authors** supply 5 new families. ≥90% per family. No engineer adapters or hints | Two attempts failed and the reader was repaired twice. The third attempt passed on a fresh, disjoint draw | Assisted | Own for build, but authors were AI | **Yes: outside authors** |
| P10 | **Independent specialists** confirm ≥3 useful discoveries, with **replication by a group that did not develop them** | A1 failed. The engineer enabled new variables, and A2 then passed. Engineers added options after failed tests | Assisted | A2 assisted (rerun on the same field after the extension). C1 was a first submission and E1 a fresh field, so both are own. That makes **2 of the 3** required | **Yes: specialists and replication group** |
| P11 | Beat the strongest expert team and eligible system per area under matched time and cost | 0 wins of 42 against GPT models. The clean-room rival ties at 60/60. No expert teams were compared | Open | Open | **Yes: expert teams** |
| P12 | Two unaffiliated teams install, reproduce, run, upgrade, reject bad, recover, restore. Independent data-handling review | Not started. Requires P0 to P11 | Open | Open | **Yes: unaffiliated teams** |

## What this means for P12

* Under the strict reading, P1, P5, P7, P9 and P10 can never become EIC's own. Every one of them passed only after an engineer change, and no later run can undo that. P12 can then never complete.
* Under the baseline reading, two P's are short on EIC-only work that can be done digitally. P5 needs a fresh draw of the frozen repaired build with no changes. P10 needs one more discovery in a new field from the frozen search, because A2 counts as assisted.
* Whatever the reading, P9 (outside authors), P10 (specialists and a replication group), P11 (expert teams) and P12 (unaffiliated teams) each name outside humans in their pass rule. Digital substitutes can rehearse them but cannot satisfy them.
