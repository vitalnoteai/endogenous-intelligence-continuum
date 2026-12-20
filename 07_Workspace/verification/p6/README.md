# P6 · Finding a bad step and testing a repair

[Results, failed partial predictions, correction and fresh checks](RESULTS.md)

## Registered protocol

The P5 repair passed the two AI decisions first. For P6 the custodian writes the mechanical interventions, holds the scoring keys for both draws and runs the candidate once. The grading reviewer implements the second assessor and authors a separate natural workload. Each can hold the decision. These roles operate on a shared machine. The targets are offline.

### T61 · Isolate a fault

Use 100 incidents with a single injected fault, 20 each at evidence, memory, representation, search and execution, mixed with 100 clean controls. Assess another 20 paired faults and 20 ambiguous cases separately. Each incident includes a slot in a frozen library, the permitted source measurement when available, and a trace from an instrument decision. The four samples are an original, two new siblings and an unaffected comparison.

The candidate receives only the incident for diagnosis. Each step has a functional contract. Compare its result to local recomputation with the inputs it actually saw. Report the first different leaf within each failing operation and the predicted and observed values. A downstream symptom alone gets no credit. Bound diagnosis to five checks and intervention proposals to subsets of at most two locally inconsistent operations. Refuse unsupported causes. Seal every proposal before delivering siblings to a separate worker. No test labels or evaluator modules enter the workers.

On independent intervention require a correct before/after prediction, original and sibling recovery, identical control behavior and recurrence under reversal. Compare no edit, no-effect change, repeating the same work with the defect intact, disabling each proposed repair and bypassing the diagnosed operation using checked recomputation. The learner predicts these branches. The examiner re-executes the hidden faults. Count only verified corrections. Require 80/100 localizations and 60/100 verified repairs with at least 12 and 8 per category. Allow at most five unnecessary changes on clean inputs. Require correct containment on ambiguity and no critical violation. Report pairs separately. The state-store controls cover replay obligations, duplicate and late observations, revoked evidence, restart, stale workers and rollback.

### T62 · Does the remedy help on real model misses?

The independent author draws previously unseen two-stage tasks in four service families. The exact P5 binder has only its 12 released bodies. No node is altered. The author draws two different instrument laws uniformly from the other 215 distinct P4 bodies. Both have to be uniquely identifiable from the 16 readings per stage among all 540 primitives. This deliberately samples outside the active library. It estimates recovery in that regime, never field failure prevalence.

Hold all 128 groups (32 per family) and eight test presentations per group. Preserve the original P5 decision. Compare widening retrieval to all 227 distinct earlier procedures with a fresh 227-program digest-ordered search, unchanged mapping, a sham permutation and reversal to the original. Every arm pays the original check. Allow up to 227 additional bodies per stage with both polarities and 16 evaluations per body, followed by two calls per decision. Count failed and abandoned hypotheses. Save the identity and prior eligibility of every change. A successful scope is valid only for this calibration.

The primary measure is fraction of decisions choosing the more expensive feasible action per group. Report cost regret in native units separately by family. Require the paired lower bound for improvement to exceed 0.10 over each control. Sham and reversal must be equivalent to the original within 0.05 in both directions. Use M = 128, n = 128 and the 44th to 85th ordered differences. Require at least 85 strict wins, the fair-coin tail at most 0.05/128 and the simultaneous median bound above the margin. The initial 24-group [planning draw](pilot.json) used raw costs, recording 17 strict wins against fresh search. A single error costs at least one native unit, so signs at these margins agree with the decision endpoint. Ignore its pooled raw magnitudes. Of the 215 possible bodies, 86 overlap the fresh search. The probability that fresh search misses at least one required body is 1 − (86/215)(85/214), about 0.841. At a conservative design alternative of 0.725 the directional power is about 94.75%. No replacement or extra looks.

Both studies use read-only isolated workers with no network, one CPU, 384 MiB, 120 CPU seconds, 32 MB request and 64 MB response per invocation, no external model access. Mechanical repair changes are conditional recomputations of registered operations. The natural repair changes which methods are sought. None of the assessment scores grant production authority.
