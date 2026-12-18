---
id: BCSO:0480
label: Comparator
module: M16
parent: Information content entity
constraints: A14, A45, A49
predicates: none
links:
  - BCSOR:103 BCSO:0259 | is about: the reference condition that stands in for the counterfactual state of the treated units
  - BCSOR:103 BCSO:0133 | is about: the reference intervention when the comparator is active treatment or usual care
  - BCSOR:118 BCSO:0840 | member of: the comparator is specified in the study protocol
---
# BCSO:0480 Comparator

## 1. Identity
ID BCSO:0480, label Comparator, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Information content entity. Tier 2.
Definition (RC-3.0 additions): "An information content entity specifying the reference condition (placebo, active control, usual care, no intervention, historical) against which an intervention is compared."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A specification (information content entity) of the reference arm. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
Instances: placebo in CRASH-2 (tranexamic acid versus matching placebo) [S3, high]; active control (one vasopressor versus another); usual care; no treatment; external or historical control [S1, high].
- Counterfactual state BCSO:0259: the unobservable state of the treated under the alternative; the comparator is the observed stand-in.
- Intervention BCSO:0133: the comparator may itself be an intervention.
- Nonspecific response BCSO:0483: a placebo comparator is chosen to separate it from the specific effect.
- Baseline state BCSO:0462: the same unit before treatment; a before-after contrast is not a comparator arm.

## 4. Necessary conditions
- A specified reference condition.
- An intervention it is compared against.
- Specification precise enough to replicate. Without it, effects are undefined.

## 5. Required attributes
- `type` (placebo, active, usual care, no treatment, dose-comparison, external), `content` (agent, dose, schedule, or care description), `blinding`, `concurrency` (concurrent or external), `protocol_ref`.

## 6. Connections
- is_a Information content entity (RC-3.0 parent).
- is about (BCSOR:103) BCSO:0259 Counterfactual state and BCSO:0133 Intervention.
- member of (BCSOR:118) BCSO:0840 Study protocol.

## 7. Domain profile bindings
Regulatory trials profile: ICH E10 control-group types (placebo, no treatment, dose-response, active, external) [S1, high].

## 8. Physiological exemplar
CRASH-2 compared tranexamic acid with matching placebo in bleeding trauma patients, so the effect estimate is relative to placebo plus usual care [S3, high]. In septic shock, trials comparing vasopressin with noradrenaline use an active comparator; their result says nothing about vasopressin versus no vasopressor. [authoring judgment]

## 9. Failure and pathophysiology
Failures: an unstated or poorly specified usual care; historical controls that differ in case mix and co-interventions; an underdosed active comparator making the new treatment look better; placebo use where effective treatment exists, contrary to research ethics [S2, high]. [authoring judgment]

## 10. Observables and measurement
Not measured; specified. Adherence and co-intervention in the comparator arm are measured to show what the comparator actually was. [authoring judgment]

## 11. Temporal behaviour
Fixed in the protocol; usual care drifts over long trials and between eras (a problem for historical controls). [authoring judgment]

## 12. Clinical reasoning use
Question: better than what? Applying an effect estimate without its comparator misleads: "reduces mortality versus placebo" does not imply superiority over current active treatment. [authoring judgment]

## 13. Intervention and pharmacological evidence
ICH E10 sets out the types of control and their ability to show efficacy [Evidence: guideline] [S1, high]. The Declaration of Helsinki restricts placebo to situations without proven intervention or with compelling methodological reasons and no serious harm [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
The baseline model or policy in an evaluation (current production model, a random policy, a human baseline). Mapping kind: identity; TM0. [authoring judgment]

## 15. Mathematical representation
Comparator c defines the reference level a = 0 of exposure A; the causal contrast is E[Y^{a=1}] vs E[Y^{a=c}]. Changing c changes the estimand.

## 16. Parameters and ranges
Not warranted: a comparator is a categorical specification; doses within it belong to the intervention's own records.

## 17. Computational realization
A `Comparator` specification attached to each effect estimate and estimand; RT05 (semantic validator) refuses an effect claim without a comparator and refuses to merge estimates with different comparators without an explicit model (for example network meta-analysis). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Effect evidence without a comparator fails the scope condition of P006 EvidenceSufficient for causal use. [authoring judgment]

## 19. Executable check
`check_comparator(estimate)` refuses an effect estimate with no comparator, refuses "usual care" without a description, and refuses to compare estimates across different comparators as if equal.

## 20. Falsifier
If effect estimates for the same intervention were invariant to the comparator used (placebo, active, historical), the comparator would not be a necessary part of the effect specification.

## 21. Competency questions
- Against what reference was this effect measured?
- Is that comparator relevant to the decision now (current standard of care)?

## 22. Axiom bindings
- A14 Causal-claim burden: the reference condition is part of the causal model.
- A45 Reference contextuality: the comparator states context and era.
- A49 Estimand declaration: the exposure contrast names its comparator.

## 23. Source register
- S1: ICH, 2000, E10 Choice of Control Group and Related Issues in Clinical Trials.
- S2: World Medical Association, 2013, Declaration of Helsinki: ethical principles for medical research involving human subjects, paragraph 33.
- S3: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.

## 24. Known gaps and limitations
No relation reads "compared against"; is about (BCSOR:103) is used. Wished relation: "compared against / comparator for" between an intervention or estimand and a comparator. Nonspecific response BCSO:0483 links to the comparator from its side.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
