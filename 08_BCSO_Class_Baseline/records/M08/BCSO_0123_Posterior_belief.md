---
id: BCSO:0123
label: Posterior belief
module: M08
parent: Information content entity
constraints: A12, A13, A33, A35
predicates: none
links:
  - BCSOR:044 BCSO:0122 | follows: the posterior comes after the prior once the declared evidence is incorporated
  - BCSOR:018 BCSO:0115 | constrained by: the posterior is defined over the hypotheses held in the differential
  - BCSOR:031 BCSO:0109 | has provenance: the prior, evidence, likelihoods and inference procedure used
  - BCSOR:032 BCSO:0104 | has uncertainty: residual uncertainty after the update
  - BCSOR:014 BCSO:0132 | feeds back to: the posterior is the input that drives diagnostic revision
---
# BCSO:0123 Posterior belief

## 1. Identity
ID BCSO:0123, label Posterior belief, module M08 Diagnostic Reasoning, RC-3.0 parent Information content entity.
RC-3.0 definition: "Belief state after declared evidence has been incorporated using a stated inference procedure."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a belief state relative to a declared evidence item and inference procedure. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a belief distribution over the differential after a named update: "after positive FAST, using LR+ ≈ 18: P(intra-abdominal bleeding) rises from 0.4 to about 0.92".
- Prior belief BCSO:0122: the state before the same evidence.
- Diagnostic confidence BCSO:0125: support assigned to a conclusion on a declared scale. When the scale is probabilistic, confidence can be read off the posterior; on other scales it cannot.
- Diagnosis BCSO:0124: an accepted conclusion. A high posterior does not by itself make a diagnosis; acceptance is a separate, recorded step.
- A belief state updated by an undeclared procedure ("gestalt") is outside this class until the procedure is stated.

## 4. Necessary conditions
- A prior or earlier belief state.
- Declared evidence that was incorporated.
- A stated inference procedure (Bayes' rule with named likelihoods, a validated score, a structured rule). Remove the procedure and the state is an unaudited opinion.

## 5. Required attributes
- `subject_ref`, `differential_ref`, `distribution` (including residual), `prior_ref`, `evidence_refs[]`, `likelihood_refs[]`, `procedure` with version, `dependence_assumptions`, `time`, `version`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- follows (BCSOR:044) BCSO:0122 Prior belief.
- constrained by (BCSOR:018) BCSO:0115 Differential set.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: prior, evidence, likelihoods, procedure.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- feeds back to (BCSOR:014) BCSO:0132 Diagnostic revision: the posterior is what revision acts on.

## 7. Domain profile bindings
Not warranted: posterior belief states are reasoning artifacts with no code in clinical terminologies or record standards.

## 8. Physiological exemplar
A hypotensive blunt-trauma patient with prior P(intra-abdominal bleeding) = 0.4 (odds 0.67). A positive FAST with LR+ near 18 (pooled for any thoracoabdominal injury, applied here to the intra-abdominal question) gives posterior odds about 12, probability about 0.92; a negative FAST with LR− near 0.27 gives posterior odds about 0.18, probability about 0.15 [S1, moderate] [S2, high]. A posterior of 0.15 is still too high to stop looking for abdominal bleeding in an unstable patient. [authoring judgment]

## 9. Failure and pathophysiology
Posteriors fail when correlated evidence is counted as independent, when likelihoods from another population are used, or when an update is applied twice (double counting the same result entered by two people) [S2, high]. Under-updating from anchoring and over-updating from vivid recent cases are recognized cognitive failures [S3, high]. A posterior built on heart rate as evidence of improving compensation fails at the phase II switch, near 30 percent blood loss, where heart rate falls as the patient worsens [S4, moderate].

## 10. Observables and measurement
A posterior is computed, not observed. Its quality is assessed over many cases by calibration (observed frequency against predicted probability) and by proper scoring rules such as the Brier score [S5, high].

## 11. Temporal behaviour
A posterior is valid for the state at the evidence times it incorporates and goes stale as the patient changes; in active haemorrhage, minutes. Each new result produces a new posterior; the sequence is kept for replay. [authoring judgment]

## 12. Clinical reasoning use
Question: given everything declared so far, how likely is each hypothesis now? The error from ignoring the class is acting on the latest result alone, ignoring how likely the hypothesis was before it [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: a posterior is a belief state; it informs intervention through the decision threshold, and no intervention acts on it.

## 14. Non-biological realization
The posterior fault probabilities in a Bayesian network used for aircraft system troubleshooting after each built-in test result. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
P(h | e, E_{<t}, M) = P(e | h, E_{<t}, M) · P(h | E_{<t}, M) / Σ_{h'} P(e | h', E_{<t}, M) · P(h' | E_{<t}, M). In odds form for two hypotheses, O_post = O_prior × LR(e) [S2, high].

## 16. Parameters and ranges
- posterior probability range | P(h given e) | 0 to 1, summing to 1 over the differential | dimensionless | [S2, high]
- worked example, posterior after positive FAST from prior 0.4 | P_post+ | about 0.92 | dimensionless | [S1, moderate]
- worked example, posterior after negative FAST from prior 0.4 | P_post- | about 0.15 | dimensionless | [S1, moderate]

## 17. Computational realization
A `BeliefState` object with role `posterior`, linking prior, evidence, likelihoods and procedure version. RT07 inference adapters produce it; RT05 (semantic validator) compares it with decision thresholds; RT12 can replay it from pinned inputs (A35). A posterior may be proposed by an automated engine but does not silently replace the authoritative belief when governance requires review (A33). [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0123 in its source basis; P006 and P017 act on evidence and responses, not on the posterior directly.

## 19. Executable check
`validate_posterior(q)` requires a prior reference, evidence references, a named procedure and a distribution summing to one. It refuses a posterior with no stated procedure, refuses one that incorporates the same evidence item twice, and refuses an update using evidence items declared dependent as if independent.

## 20. Falsifier
If posteriors produced by the declared procedure were not better calibrated against verified diagnoses than the priors they started from, the evidence or likelihoods being incorporated would be shown to carry no usable information in that profile.

## 21. Competency questions
- Given the declared evidence, how likely is each hypothesis now?
- Which prior, evidence, likelihoods and procedure produced this number?
- Has any evidence been counted twice or as independent when it is not?

## 22. Axiom bindings
- A12 Uncertainty explicitness: residual uncertainty, including the "other" member, is kept explicit.
- A13 Provenance requirement: the inputs and procedure are reconstructable.
- A33 No hidden semantic mutation: an automatically computed posterior does not silently replace an authoritative assessment under review rules.
- A35 Version provenance: the procedure and likelihood versions are identifiable later.

## 23. Source register
- S1: Stengel D et al., 2018, Point-of-care ultrasonography for diagnosing thoracoabdominal injuries in patients with blunt trauma, Cochrane Database of Systematic Reviews 2018(12):CD012669, doi:10.1002/14651858.CD012669.pub2; 34 studies, 8635 participants of all ages, target condition any thoracoabdominal injury, pooled sensitivity 0.74 (95% CI 0.65 to 0.81) and specificity 0.96 (95% CI 0.94 to 0.98); children-only pooled sensitivity 0.62 and specificity 0.91; verified 2026-12-18.
- S2: Sox HC, Higgins MC and Owens DK, 2013, Medical Decision Making, 2nd edition, Wiley-Blackwell, ISBN 978-0-470-65866-6, chapter 4 (Understanding New Information: Bayes' Theorem, from p. 61); verified 2026-12-18.
- S3: Tversky A and Kahneman D, 1974, Judgment under uncertainty: heuristics and biases, Science 185(4157):1124 to 1131.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S5: Brier GW, 1950, Verification of forecasts expressed in terms of probability, Monthly Weather Review 78(1):1 to 3.

## 24. Known gaps and limitations
The relation BCSOR:014 "feeds back to" is the nearest available link from a belief state to the revision process that uses it; a relation such as "input to" would be cleaner. As with Prior belief BCSO:0122, prior and posterior are roles of one belief state, which the RC-2.2 core, carried into RC-3.0 splits into two classes.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
