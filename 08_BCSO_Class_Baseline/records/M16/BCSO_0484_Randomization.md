---
id: BCSO:0484
label: Randomization
module: M16
parent: Process
constraints: A13, A14, A26
predicates: none
links:
  - BCSOR:106 BCSO:0263 | satisfies: by design, randomization makes treatment groups exchangeable in expectation, the identification assumption it secures
  - BCSOR:001 BCSO:0820 | part of: randomization is the assignment step of a randomized experimental study
  - BCSOR:059 BCSO:0840 | governed by: the sequence generation, allocation ratio, stratification and concealment are prespecified in the protocol
  - BCSOR:060 BCSO:0182 | recorded in: each allocation, its time and its concealment are logged so the process can be audited
---
# BCSO:0484 Randomization

## 1. Identity
ID BCSO:0484, label Randomization, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Process. Tier 2.
Definition (RC-3.0 additions): "A process allocating units to comparison groups by a chance mechanism so that allocation is independent of prognostic factors."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process (a planned one). Parent Process fits; Planned process would fit better since a protocol prescribes it. [authoring judgment]

## 3. Scope and distinctions
Instances: simple, block, stratified or minimization-based allocation in trials [S2, high]; CRASH-2 randomized 20,211 bleeding trauma patients to tranexamic acid or placebo [S4, high]; random traffic splitting in an online experiment.
- Resource allocation BCSO:0321: distributes resources by declared criteria; randomization assigns treatments by chance.
- Identification assumption BCSO:0263: exchangeability; randomization secures it by design rather than by assumption.
- Selection mechanism BCSO:0258: a process deciding which units are included; randomization decides which arm, after inclusion.
- Comparator BCSO:0480: the reference arm units are randomized to.

## 4. Necessary conditions
- A chance mechanism generating the allocation.
- Allocation concealed until assignment, so it cannot be predicted or subverted [S1, high].
- Allocation independent of prognostic factors. Alternation or allocation by date is not randomization.

## 5. Required attributes
- `method` (simple, block, stratified, minimization), `ratio`, `strata[]`, `sequence_generator`, `concealment_method`, `allocation_log_ref`, `protocol_ref`.

## 6. Connections
- is_a Process (RC-3.0 parent).
- satisfies (BCSOR:106) BCSO:0263 Identification assumption: exchangeability.
- part of (BCSOR:001) BCSO:0820 Experimental study.
- governed by (BCSOR:059) BCSO:0840 Study protocol.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.

## 7. Domain profile bindings
Trial reporting profile: CONSORT 2010 items on sequence generation, allocation concealment and implementation [S1, high].

## 8. Physiological exemplar
Not a physiological class. Clinical example: CRASH-2 randomized patients within 8 hours of injury to tranexamic acid or matching placebo, so the 0.91 relative risk of death estimates a causal effect without needing to measure confounders such as injury severity [S4, high].

## 9. Failure and pathophysiology
Failures: predictable sequences (alternation) or unconcealed allocation, which allow selection bias and are associated with exaggerated effects; post-randomization exclusions that break exchangeability; chance imbalance in small trials [S2, high]. [authoring judgment]

## 10. Observables and measurement
Allocation log, baseline balance tables (descriptive, not hypothesis tests), concealment audit. [authoring judgment]

## 11. Temporal behaviour
Occurs at enrolment for each unit; exchangeability holds at baseline and erodes with post-randomization events (dropout, crossover). [authoring judgment]

## 12. Clinical reasoning use
Question: can this difference be read as caused by the treatment? Without randomization, confounding must be argued from assumptions; with it, chance is the main alternative. [authoring judgment]

## 13. Intervention and pharmacological evidence
CONSORT requires reporting of sequence generation and allocation concealment [Evidence: guideline] [S1, high]. Randomized evaluation is the reference design for treatment effects in regulatory guidance [Evidence: guideline] [S3, high].

## 14. Non-biological realization
Random traffic splitting in A/B tests; randomized exploration in bandit algorithms; random assignment of evaluation items. Mapping kind: identity; TM0. [authoring judgment]

## 15. Mathematical representation
Assignment A ⟂ (Y^{a=0}, Y^{a=1}, X) by design, with P(A = 1 | X) = π known; hence E[Y | A = a] = E[Y^a] (exchangeability) [S3, high]. Stratified: A ⟂ (Y^a) | strata.

## 16. Parameters and ranges
- allocation probability to intervention arm | pi_rand | form: declared, for example 0.5 for 1:1 allocation | probability | [S2, high]
- CRASH-2 sample size randomized | n_CRASH2 | 20211 | patients | [S4, high]

## 17. Computational realization
A `Randomizer` service with sealed sequence, concealment and log, held in RT06; RT09 (assurance kernel) refuses to reveal an allocation before enrolment is recorded; RT12 replays the sequence from its seed and log to audit it. [authoring judgment]

## 18. Predicate roles
No predicate names this class. A randomized design supports the identification term of P006 EvidenceSufficient for causal use; RT12 checks of the allocation log support P013 ReplayValid. [authoring judgment]

## 19. Executable check
`check_randomization(trial)` refuses alternation, date-based or clinician-chosen allocation as randomization, refuses an allocation revealed before enrolment, and refuses analyses that exclude randomized units without a declared estimand strategy.

## 20. Falsifier
If, across large properly randomized trials, baseline prognostic factors were systematically imbalanced between arms beyond chance, the allocation would not be independent of prognosis.

## 21. Competency questions
- How was the allocation sequence generated and concealed?
- Is exchangeability at baseline credible, and what post-randomization events threaten it?

## 22. Axiom bindings
- A13 Provenance requirement: the allocation log is evidence and needs provenance.
- A14 Causal-claim burden: randomization is the identification basis named in the causal claim.
- A26 Audit reconstructability: allocation can be reconstructed and audited.

## 23. Source register
- S1: Schulz KF, Altman DG and Moher D, 2010, CONSORT 2010 Statement: updated guidelines for reporting parallel group randomised trials, BMJ 340:c332.
- S2: Schulz KF and Grimes DA, 2002, Generation of allocation sequences in randomised trials: chance, not choice, Lancet 359(9305):515 to 519.
- S3: Hernán MA and Robins JM, 2020, Causal Inference: What If, Chapman & Hall/CRC (open online edition).
- S4: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2), Lancet 376(9734):23 to 32.

## 24. Known gaps and limitations
The definition requires allocation to be independent of prognostic factors, which randomization guarantees only in expectation; finite trials can be imbalanced by chance. Concealment is a necessary condition in practice but absent from the definition. Parent Process; Planned process would fit better.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
