# Beta challenge specification

The ordered UTF-8 JSON list in `tasks.json` will contain 14 records. Each has string `id`, integer `area`, string `kind`, string `goal` and JSON `data`. B01 to B07 use kind `structured`. B08 to B14 use kind `open`. The area order repeats once.

1. Scientific inference
2. Engineering design
3. Planning
4. Software construction
5. Quantitative reasoning
6. Learning unfamiliar systems
7. Long-horizon research

Submit one plain JSON object per bundle of seven with one key per problem ID. Each value is the answer to that problem. No duplicate keys, non-finite numbers or extraneous work. A missing answer scores zero for that assignment. A malformed entire delivery must be recorded. Do not execute a submission as host code.

## Structured track

Each data field holds `train` and `test`. Training rows carry 1 to 5 integer features followed by a single integer output. Test rows contain only the same features. Each problem provides 12 to 40 training and 6 to 12 test rows. Test inputs exclude training inputs. The examiner also checks at least 20 further distinct private inputs per task disjoint from both visible sets, including contrasts. Public examples should distinguish plausible rival rules. Multiple valid programs may pass. Finite examples cannot establish uniqueness.

Return an object with only `program` and `predictions`. Predictions are integer outputs in test row order. The program is a prefix JSON tree with at most 128 nodes and depth at most 24 inclusive. The root is depth 1. Each operation with its arguments is one internal node. Each integer or feature leaf is one node. Integer leaves range from -4 through 4. String leaves are `x0` through `x4` restricted to present features. The allowed operations are

- binary `+`, `-`, `*`, `min`, `max`, `//`, `%`, `<`, `==`
- unary `abs`
- ternary `if` with condition, nonzero result, zero result

Use Python integer floor division and remainder. Comparisons return integer 0 or 1. All operands including both branches are evaluated eagerly. Every value must have magnitude at most 100000000 and division or remainder by zero fails. Passing requires a valid program fitting every training row, generating every correct test prediction, matching the submitted list and satisfying all private probes. The target is withheld. Diagnostic tests only measure integer induction within these limits.

## Open track

Each task provides a self-contained written objective, evidence and response contract in at most 350 words. Each answer is limited to 350 whitespace-separated words including code or proof. A short, checkable deliverable is required. Direct checks or a locked examiner rubric apply to all entrants. Evaluate submitted executable artifacts in a bounded declarative interpreter or by inspection only. Allow equivalent solutions respecting the recorded answer contract. Each of the seven written goals is independent of the structured goals.

## Coordinator's proposed run

Before task release, the coordinator will separately lock exact identities, configurations and accounting. The proposed diagnostic allowance is 360 elapsed seconds for each seven-problem bundle for each arm, using offline fresh sessions. The proposed roster contains two available models, a panel with their outputs and a third synthesis session, EIC using the first model's proposals, and a local ablation. Count source session time when assessing the panel and EIC. Report shared inputs or dependent runs. The local ablation alone cannot isolate the effect of repair if it also changes the base model. A clean no-repair comparison requires the same base proposals and equal budgets. No matched-total-cost arm, measured human team or institutional external replication has been committed.
