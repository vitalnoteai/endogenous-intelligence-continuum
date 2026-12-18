---
id: BCSO:0211
label: Validation obligation
module: M13
parent: BCSO:0446
constraints: A29, A59, A60
predicates: P008, P012
links:
  - BCSOR:059 BCSO:0179 | governed by: which obligations apply, and how strictly, is set by policy
  - BCSOR:057 BCSO:0177 | escalates to: an obligation past its deadline creates an escalation event (P008)
  - BCSOR:060 BCSO:0218 | recorded in: each obligation, its evidence and its resolution are recorded in translation provenance
---
# BCSO:0211 Validation obligation

## 1. Identity
ID BCSO:0211, label Validation obligation, module M13 Translation, archived RC-2.2 parent Requirement; RC-3.0 parent BCSO:0446 Obligation (RC-2.3 change C051).
RC-3.0 definition: "Test, evidence, or proof condition that must be satisfied before a mapping or derived action receives a specified confidence or permission level."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact of the requirement kind: a condition with a gate attached (no confidence or permission level until satisfied). Under RC-3.0 it sits under Obligation BCSO:0446, itself under Requirement: a validation obligation is owed by someone and must be discharged before a gate opens, which is what Obligation adds. [authoring judgment]

## 3. Scope and distinctions
An instance names a condition (a test, a body of evidence, or a proof), the mapping or action it gates, and the confidence or permission level it unlocks. "A deterioration-alert model transported from another hospital must show acceptable discrimination and calibration on local emergency department data, with at least about 100 outcome events, before it may trigger alerts" is one.
- Obligation BCSO:0446: the RC-3.0 parent, a triggered duty on an agent or role with a deadline or condition for completion, cancellation or supersession. A validation obligation is the kind of obligation whose duty gates a confidence or permission level for a mapping or derived action.
- Requirement BCSO:0180: the grandparent, a stated requirement with no duty-holder or deadline of its own.
- Precondition BCSO:0144: a state that must hold before an intervention is executed now. A validation obligation must be met before an action type or mapping is permitted at all.
- Safety invariant BCSO:0181: must hold at all times. A validation obligation is discharged once and then holds until conditions change.
- Counterexample BCSO:0212: evidence of failure. Recording and reviewing counterexamples can itself be an obligation.

## 4. Necessary conditions
- A stated condition that can be checked (test, evidence, or proof).
- A gated object: a mapping or a derived action.
- A level it unlocks (a confidence level, a TM level, or a permission).
- Remove the gate and it is a recommendation, not an obligation.

## 5. Required attributes
- `obligation_id`, `condition` (test, evidence or proof specification), `gated_ref`, `unlocks` (level), `status` (open, satisfied, cancelled, superseded), `deadline`, `evidence_refs[]`, `owner`, `authority_ref`, `created_at` and `resolved_at` (A02).

## 6. Connections
- is_a Obligation BCSO:0446 (RC-3.0 parent; RC-2.2 parent was BCSO:0180 Requirement, which remains its grandparent).
- governed by (BCSOR:059) BCSO:0179 Policy: an institutional policy on model deployment sets which obligations apply.
- escalates to (BCSOR:057) BCSO:0177 Escalation: a missed deadline creates an escalation event rather than silently lapsing.
- recorded in (BCSOR:060) BCSO:0218 Translation provenance: validation history is part of a mapping's provenance.
- Incoming: Translation mapping BCSO:0205 and Mechanism-preserving mapping BCSO:0217 are governed by it; Mapping confidence BCSO:0208 and Analogy BCSO:0216 are constrained by it.

## 7. Domain profile bindings
Not warranted: no external terminology codes a validation obligation as such; reporting guidelines describe evidence, not the gate.

## 8. Physiological exemplar
Not warranted: a validation obligation is a governance requirement on a claim, with no physiological structure of its own.

## 9. Failure and pathophysiology
Obligations fail by being implicit (no one wrote down what must be shown), by being discharged on source-domain evidence alone (A29 requires target-domain validation), by lapsing silently past a deadline (P008 requires escalation instead) [S1, high], and by being met once and never reopened when the population or system changes. Externally validated prediction models frequently perform worse than in development, which is why external validation is a standing obligation rather than a formality [S3, moderate].

## 10. Observables and measurement
Status is observable (open, satisfied, cancelled, superseded) with dates. For prediction-model obligations the evidence observables are discrimination (c-statistic), calibration (calibration slope and plot) and number of outcome events [S3, moderate] [S4, moderate].

## 11. Temporal behaviour
Created when a mapping or action is proposed, satisfied or escalated by its deadline, and reopened when the population, system, source class or profile changes enough to invalidate the evidence. [authoring judgment]

## 12. Clinical reasoning use
The question it answers: "What must be shown before this borrowed rule, model or mapping is allowed to change care here?" The error from ignoring it is deploying a tool on the strength of its paper in another population. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a validation obligation gates permission for actions but does not itself carry intervention or drug evidence.

## 14. Non-biological realization
Not warranted: the class is domain-neutral, and every instance already sits in whichever target domain it gates.

## 15. Mathematical representation
o = ⟨cond, g, ℓ, status, d⟩. Gate: level(g) ≥ ℓ ⇒ status(o) = satisfied. P008: ObligationsResolved(O_t) ⇔ ∀ critical o ∈ O_t: status ∈ {satisfied, cancelled-by-policy, superseded-with-provenance}; t > d ∧ status = open ⇒ escalation event. [S1, high]

## 16. Parameters and ranges
- suggested minimum outcome events for external validation of a prediction model | n_events | at least about 100, preferably 200 or more | events | [S4, moderate]

## 17. Computational realization
An `Obligation` object held in RT06 (event-sourced state store) and tracked by RT11 (monitor), which raises an escalation event at the deadline. RT05 (semantic validator) refuses to raise a mapping's confidence or TM level while a gating obligation is open. RT09 (assurance kernel) reads obligation status in P012 when deciding whether use is entitled. RT12 retains the evidence that discharged each obligation for replay. [authoring judgment]

## 18. Predicate roles
- P008 ObligationsResolved(O_t, Profile): this class supplies the members of O_t; P008 is TRUE only when every critical obligation is completed, cancelled by authorized policy, or superseded with preserved provenance, and deadline violations create escalation events. P008 names BCSO:0211 in its release source [S2, high].
- P012 MappingEntitled(mapping, use, Profile): the mapping's validation vector is the set of obligations and their status; P012 names BCSO:0211 in its release source [S2, high].
- P009 Recovered includes ObligationsResolved as a conjunct, so open obligations also block a recovery verdict [S2, high].

## 19. Executable check
`check_obligations(g)` refuses to unlock a level while a gating obligation is open, refuses to mark an obligation satisfied without attached evidence, and refuses silent expiry: a passed deadline must produce an escalation event.

## 20. Falsifier
If mappings whose validation obligations were satisfied failed in the target domain at the same rate as mappings deployed without them, the obligations would not be testing what matters and the record would need revision.

## 21. Competency questions
- What must be shown before this mapping or action reaches the requested level?
- Which obligations are open, past due or escalated?
- What evidence discharged a satisfied obligation, and is it still current?

## 22. Axiom bindings
- A29 Target-domain validation: translated mechanisms and interventions are validated in the target domain before high-consequence reliance; obligations encode that test.
- A59 Maturity-gated use: permitted consequence is bounded by maturity, evidence, governance and counterexamples; obligations are the gates.
- A60 Executable validation: obligations are stated as machine-testable conditions.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, A_constraints_v3.0.csv (A29, A59, A60).
- S2: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P008, P009, P012.
- S3: Collins GS, Reitsma JB, Altman DG and Moons KGM, 2015, Transparent reporting of a multivariable prediction model for individual prognosis or diagnosis (TRIPOD): the TRIPOD statement, Annals of Internal Medicine 162(1):55 to 63.
- S4: Collins GS, Ogundimu EO and Altman DG, 2016, Sample size considerations for the external validation of a multivariable prognostic model: a resampling study, Statistics in Medicine 35(2):214 to 226.

## 24. Known gaps and limitations
RC-2.3 C051 added the general class Obligation BCSO:0446, made it this class's parent, and added it to P008's source basis beside this class, so the predicate's coverage of all critical triggered obligations now rests on the general class rather than on this narrower one. The release relations have no "gates" or "unlocks" relation. The 100-event figure applies to prediction-model validation and is not a general rule for other kinds of mapping.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
