# Beta replication protocol for P11

## Decision and independence

Beta is a separate digital examiner with authority to veto any comparison, repair attribution or advancement. The builder has no role in Beta's scoring. Two AI examiners in one environment can supply independent engineering judgments under the owner's amendment. Common host, software, model family and coordinator remain possible dependencies. The signatures establish continuity under a local ephemeral key. They provide no outside institutional custody or trusted time source.

The trial is diagnostic. A finding attaches to the frozen version, exact task and resource condition. The comparison requires credible competitors, sufficient independent work, a material advantage in every area under both resource conditions and successful replication. A failure or an inconclusive comparison stays visible. A missing qualification cannot be inferred from a grand mean.

## Custody before and after freeze

1. Before the freeze, commit this specification and SHA-256 fingerprints of separate 32-byte seeds for structured examples, withheld probes, open tasks and review order. No test observations or final cases are drawn in this step.
2. Wait for a coordinator's Git freeze notice. Record its identity and the actual locked runtime, initial state and permitted tool policy offered for the trial. Author both sets independently of builder changes and the other examiner's specific cases. Bind the sampling streams to the frozen revision. Describe the deterministic replay at task lock. Keep authoring choices and any feasibility corrections visible.
3. Before a solver reads the prompt file, seal the exact inputs, answer references, grader, scoring rubric, validity checks, case order and lineage by signed manifest. Register the coordinator's roster, resource caps, clocks and stopping rules in a separate trial record. Absent, substituted, materially changed or late registrations prevent a confirmatory claim.
4. Release only the inputs to each entrant. Give each entrant the same evidence for a task. Record every invocation including failed deliveries. No solution feedback, choosing a better attempt, changing the candidate or reusing test outputs for another round. A newly exposed task becomes a regression case.
5. The coordinator should seal every response and its budget receipts, then give reviewers pseudonymous submissions in a neutral order, withholding entrant identities until judgments are committed. Report any practical unblinding such as a recognizable response shape. Independently verify the other examiner's cases, grading and coverage. Decide disputed and flawed cases explicitly. A defective problem or checker invalidates a comparison until independently resolved. No selective removal of losses.
6. Release raw evidence, grading code, commitments and signed decisions after responses are sealed. Do not publish the private signing key or local credentials. The shared account gives logical separation only. Never infer tamper-proof isolation from a signature.

## Endpoints

Each attempt gets one complete-delivery indicator. Every listed requirement is critical unless marked explanatory. Exact integers exclude booleans. Reject malformed values, missing work, conflicting claims, violated assumptions, timeouts, unapproved help and unauditable delivery. Record their reason. A broken or missing comparator, missing timing, unknown cost or incomplete audit also invalidates the corresponding claim of superiority. A missing comparator never creates a win. Show subchecks only for diagnosis.

Use the same frozen rules for each entrant. For each area, suite, track, budget condition and individual challenger, record a paired difference in complete deliveries per assignment in [-1, 1]. Report both the individual comparisons and the strongest eligible expert team and competing system. The provisional useful margin is **10 more fully accepted deliverables per 100 attempts**, with zero new critical violations. This is a screening convention. Domain specialists must prespecify and justify practical thresholds in native units for definitive testing.

The independent unit is the underlying task lineage. Here there is one case per area per track on this suite. Examples, hidden probes, repeated trials, facets and multiple agents solving the same assignment each add zero independent cases. Overlapping templates can reduce effective coverage further. The structured and open tracks ask different questions. Do not combine them to claim inferential power. A short written investigation cannot establish sustained long-horizon performance.

For a future random independent sample, simultaneous conservative 95% intervals for paired means use the observed mean plus or minus sqrt(2 log(2m / 0.05) / n), clipped to [-1, 1]. This follows from the bounded differences in [-1, 1] and a union bound. Let m count all planned area, suite, track, budget and challenger comparisons, including incomplete cells. Count at least two challenger slots in each cell, one per class. The bound is vacuous with n = 1 even under random sampling. Purposive diagnostic lineages cannot support population inference. Prospectively power a new design for every prespecified margin and multiplicity before drawing that sample. Qualification requires the simultaneous lower bound strictly above the practical margin in every required cell.

## Resources and repair

Record elapsed time from first problem access to final delivery, including preparation and failed attempts. For parallel teams distinguish elapsed wall time from aggregate labor and compute. A matched-time arm needs an identical enforceable deadline with trustworthy clocks. A matched-cost arm needs the same independently priced total cap, accounting for personnel, orchestration, tools, metered inference, compute and relevant preparation. Declare the treatment of training and amortization. A lack of invoice, zero incremental subscription charge or shared message quota cannot prove equal total cost. An unfair resource comparison stays open even if correctness can be determined.

Require actual eligible competing systems, the strongest available alternatives and real expert teams using their authorized tools. Document availability, version and access gaps separately. AI specialist sessions and single models may be measured directly. Report team composition, specialist assignment, communication and any shared model or harness. Do not count a digital team as human participation.

For structured repair, compare the frozen learner with the repair removed at matched resources. Examine causal traces for evidence of a problem identified by EIC, a proposed change and its prediction before withheld outcomes, internal tests, a reversible adoption decision and checks on unseen examples and unaffected controls. An exact output alone earns no credit for causal repair. A manually chosen case solution, special branch by label or feature semantics, broader budget, or a removed method that performs equally well invalidates attribution. Distinguish within-task search, transfer to independent tasks, and lasting self-improvement.

## Verification

The companion `verify.py` checks the Ed25519 signature and SHA-256 of every listed file. Run `python verify.py` with the cryptography package installed. Pin the raw public-key fingerprint through a separate record before opening the tasks. The manifest's own digest can be used as the preregistration identifier. Preserve UTF-8 and LF line endings.
