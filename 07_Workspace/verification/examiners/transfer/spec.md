# Transfer exam 19

An AI evaluator developed this synthetic benchmark with no inspection of system implementation. The evaluator and developer share the same machine. This is an internal blinded evaluation, with procedural separation and no filesystem security boundary. It is not an independent third-party audit.

## Precommitted design

Two disjoint sets of 400 cases each have 100 cases per program family. Each case has its own independent random seed, token assignments, observed stream and local program parameters. Each split is shuffled with a separate private seed. Neither the query nor the event stream carries an explicit scenario identifier. No repeated program seeds or duplicate cases are permitted. The same four program families occur in both splits, with a small shift in stream lengths and cycle length support. This tests generalization to new instances of related programs, not to entirely unfamiliar tasks. The exact script defines the distribution.

Each history has 24 to 96 observations [symbol, numeric setting, positive size] and a single numeric query. All 2 to 4 ASCII symbols, including the target, have appeared in the history. Synthetic labels are defined by the programs. These hidden conventions are not logically entailed by the input. The generator verifies each label with a family-specific consistency check.

- Zones route a held-out numeric probe within a contiguous interval. Adjacent lower and higher observations agree on its token.
- Grants select the largest sum of transaction amounts at the queried setting. Contributions originate from separate budgets with independent transaction counts.
- Rotation continues a repeated local sequence across interleaved schedules. Three or more complete local periods are visible.
- Demand chooses the largest latent demand beyond the observed range. Separate positive, noisy linear curves permit extrapolation with a checked margin.

## Scoring and blinding

Primary metric is strict categorical accuracy over all 400 final cases, with equal weights across cases and families. The primary comparison is the difference in accuracy versus the frozen apply_case at d70e8e14ab050c483cdae46daaf9c58056285e39. Report the numerator, denominator, paired wins, losses and two-sided exact conditional McNemar p-value for this primary comparison. A positive primary difference with p < 0.05 is evidence of improvement on this synthetic suite. Family-level and other comparator results are descriptive. No data-dependent exclusions or replacements. Tokens are compared directly with no case folding or normalization. An unobserved or malformed token is an error. A malformed batch fails the run.

Additional comparators use pooled plurality, plurality at the exact query setting with pooled fallback when absent, and the most recent event token. Vote ties go to the most recently observed tied symbol. Frozen EIC uses the result object of the bundled language-study.json.gz model.

Development results may be disclosed after committing the hashes. Final scoring follows candidate freeze. The predictor is run in a separate Python process with a clean working directory. Its only benchmark input is a JSON array of cases in precommitted order delivered over stdin. The candidate callable receives those cases once via predict_many and returns an ordered list of tokens. Neither labels, metadata, generator, nor seeds are supplied to the predictor. Predictions are persisted before scoring. No final scoring feedback is supplied during the run.
