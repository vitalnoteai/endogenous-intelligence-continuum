---
id: BCSO:0122
label: Prior belief
module: M08
parent: Information content entity
constraints: A12, A35, A45
predicates: none
links:
  - BCSOR:044 BCSO:0123 | precedes: the prior is the belief state before the declared evidence is incorporated
  - BCSOR:018 BCSO:0115 | constrained by: the prior is defined over the hypotheses held in the differential
  - BCSOR:031 BCSO:0109 | has provenance: the base rate, earlier posterior or expert judgment it came from
  - BCSOR:032 BCSO:0104 | has uncertainty: how firmly the prior itself is known
  - BCSOR:066 BCSO:0213 | has boundary condition: the population and setting a base-rate prior applies to
---
# BCSO:0122 Prior belief

## 1. Identity
ID BCSO:0122, label Prior belief, module M08 Diagnostic Reasoning, RC-3.0 parent Information content entity.
RC-3.0 definition: "Belief state regarding hypotheses before incorporation of a specified evidence item or set."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a belief state, relative to a named evidence item or set. "Prior" is a role: the same belief is the posterior of an earlier update and the prior of the next. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a belief distribution over the current differential, indexed to the evidence about to be incorporated: "before FAST: P(intra-abdominal bleeding) = 0.4 in this hypotensive blunt-trauma patient".
- Posterior belief BCSO:0123: the belief after incorporation. The test of which is which is the named evidence item: the prior excludes it, the posterior includes it.
- Likelihood BCSO:0121: compatibility of evidence with a hypothesis, not a belief about the hypothesis.
- Risk BCSO:0129: a probability of a future adverse outcome. A prior is about current hypotheses, which may include a present state.
- A population prevalence is a source for a prior, not the prior itself; the prior is for this subject in this context.

## 4. Necessary conditions
- A set of hypotheses over which it is defined.
- A named evidence item or set that it precedes. Remove the reference and "prior" has no meaning.
- A declared representation (probabilities summing to one, odds, or an ordinal ranking).

## 5. Required attributes
- `subject_ref`, `differential_ref` and version, `distribution` over hypotheses (including the residual "other"), `before_evidence_ref`, `source` (base rate | earlier posterior | structured judgment), `source_population` (A45), `time`, `version`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- precedes (BCSOR:044) BCSO:0123 Posterior belief.
- constrained by (BCSOR:018) BCSO:0115 Differential set: the prior is defined on its members.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.

## 7. Domain profile bindings
Not warranted: prior belief states are reasoning artifacts that clinical terminologies and record standards do not code.

## 8. Physiological exemplar
In trauma, haemorrhage is the most common cause of shock, so for a hypotensive injured patient the prior for haemorrhage is high before any test, and the prior for tension pneumothorax depends on mechanism and chest findings [S1, high]. The prior for major haemorrhage also rises with simple bedside features: the ABC score (penetrating mechanism, systolic pressure at or below 90 mmHg, heart rate at or above 120 beats/min, positive FAST) was derived to predict massive transfusion [S2, moderate].

## 9. Failure and pathophysiology
Base-rate neglect (ignoring the prior and reading a result as if prevalence were 50 percent) and anchoring (holding a prior too firmly and under-updating) are well-described failures [S3, high]. A prior taken from the wrong population, for example an urban penetrating-trauma prevalence applied to rural blunt trauma, distorts every later posterior. [authoring judgment]

## 10. Observables and measurement
A prior is stated, not observed: probability on [0, 1], odds, or an ordinal rank, with its source [S4, high]. Base rates come from registries and studies with defined populations. [authoring judgment]

## 11. Temporal behaviour
A prior exists for an instant: the moment before a named evidence item is added. In sequential reasoning each posterior becomes the next prior, so a trauma resuscitation produces a chain of belief states over minutes [S4, high].

## 12. Clinical reasoning use
Question: before this result, how likely was each hypothesis for this patient? The error from ignoring the class is overreacting to a test in a low-prior patient or dismissing a negative test in a high-prior one, for example stopping the search for bleeding after a negative FAST in a hypotensive patient with a pelvic fracture [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: a prior is a belief state; no drug or procedure acts on it, and treatment decisions depend on the posterior and the decision threshold.

## 14. Non-biological realization
The prior probability assigned to each failure cause in an automated diagnosis engine for a fleet of servers, taken from historical incident frequencies for that hardware generation. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
π_t(h) = P(h | E_{<t}, M) for h in the differential D, with Σ_h π_t(h) = 1, where E_{<t} is all evidence incorporated before the named item e_t [S4, high]. In odds form, O_prior(h) = π(h) / (1 − π(h)). [authoring judgment]

## 16. Parameters and ranges
- prior probability range | π(h) | 0 to 1, summing to 1 over the differential | dimensionless | [S4, high]
- massive transfusion prediction rule, threshold score | ABC_thr | 2 or more of 4 criteria | count | [S2, moderate]

## 17. Computational realization
A `BeliefState` object with role `prior` relative to an evidence reference, produced by RT07 inference adapters and checked by RT05 (semantic validator). RT06 (event-sourced state store) records its source and version so the update chain can be replayed (A35). [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0122 in its source basis, and no predicate takes a prior belief as an argument.

## 19. Executable check
`validate_prior(p)` requires a differential reference, a distribution summing to one (with a residual member), a named evidence item it precedes and a source. It refuses a prior with no source or population, refuses one with no named evidence reference, and refuses a missing prior silently replaced by a uniform distribution without declaring it (A12).

## 20. Falsifier
If posterior probabilities computed from registry-based priors were no better calibrated against verified diagnoses than posteriors computed from a uniform prior, in the declared population, the claim that the prior adds information would fail for that profile.

## 21. Competency questions
- Before this result, how likely was each hypothesis, and where did that number come from?
- Does the prior's population match this patient?
- Which evidence has already been incorporated into it?

## 22. Axiom bindings
- A12 Uncertainty explicitness: an unknown prior is declared, not replaced silently by a default.
- A35 Version provenance: the source and version of the prior remain identifiable after later revisions.
- A45 Reference contextuality: a base-rate prior names its population and setting.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, shock chapter (chapter numbers and pages not verified); verified 2026-12-18.
- S2: Nunez TC, Voskresensky IV, Dossett LA, Shinall R, Dutton WD and Cotton BA, 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)?, Journal of Trauma 66(2):346 to 352, doi:10.1097/TA.0b013e3181961c35; verified 2026-12-18.
- S3: Tversky A and Kahneman D, 1974, Judgment under uncertainty: heuristics and biases, Science 185(4157):1124 to 1131.
- S4: Sox HC, Higgins MC and Owens DK, 2013, Medical Decision Making, 2nd edition, Wiley-Blackwell, ISBN 978-0-470-65866-6, chapter 3 (Probability: Quantifying Uncertainty, from p. 27) and chapter 4 (Understanding New Information: Bayes' Theorem, from p. 61); verified 2026-12-18.

## 24. Known gaps and limitations
Prior and posterior are roles of one belief state relative to an evidence item; the RC-2.2 core, carried into RC-3.0 models them as two classes, so the same object can be an instance of both at different references. A profile needs an identity rule to avoid duplication. "Belief state" is undefined in the RC-2.2 core, carried into RC-3.0.
Source check 2026-12-18: S2 (Nunez 2009) page range corrected from 346 to 350 to 346 to 352 and DOI added; the cited ABC score content matched the abstract.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
