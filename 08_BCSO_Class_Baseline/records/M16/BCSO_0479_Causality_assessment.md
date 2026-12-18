---
id: BCSO:0479
label: Causality assessment
module: M16
parent: Planned process
constraints: A12, A13, A14, A15
predicates: none
links:
  - BCSOR:104 BCSO:0435 | assesses: an observed adverse event in an individual exposed to an intervention
  - BCSOR:036 BCSO:0149 | the assessment concludes, with a graded likelihood, whether the event is an adverse effect of the intervention
  - BCSOR:093 BCSO:0273 | the assessment applies a declared algorithm or criteria set (Naranjo scale, WHO-UMC categories)
  - BCSOR:112 BCSO:0113 | tests: the hypothesis that this intervention caused this event in this case
  - BCSOR:035 BCSO:0115 | the assessment discriminates among the intervention and alternative causes of the event
---
# BCSO:0479 Causality assessment

## 1. Identity
ID BCSO:0479, label Causality assessment, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Planned process. Tier 2.
Definition (RC-3.0 additions): "A planned process judging the likelihood that an intervention caused a specific observed event in an individual case."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A planned process (an assessment) producing a graded judgment. Parent Planned process fits. [authoring judgment]

## 3. Scope and distinctions
Instances: Naranjo adverse drug reaction probability scale applied to a suspected reaction [S1, high]; WHO-UMC case causality categories (certain, probable/likely, possible, unlikely, conditional/unclassified, unassessable/unclassifiable) [S2, high].
- Adverse event BCSO:0435: an untoward occurrence, not necessarily causal (ICH E2A) [S3, high]; the assessment decides whether it is attributable.
- Adverse effect BCSO:0149: the conclusion when causation is judged likely.
- Failure attribution BCSO:0436: assigns an unmet response to causes; causality assessment attributes an event to an intervention.
- Causal effect estimate BCSO:0262: a population-level contrast; causality assessment is individual-case and judgmental.

## 4. Necessary conditions
- A specific observed event in an individual case.
- A candidate intervention with known timing.
- A declared method that weighs temporal relation, alternative causes, dechallenge or rechallenge, and prior knowledge. Without a method, the judgment is unstructured opinion.

## 5. Required attributes
- `event_ref`, `intervention_ref`, `case_ref`, `method` (Naranjo, WHO-UMC, other), `item_responses[]`, `alternative_causes[]`, `score_or_category`, `assessor`, `time`, `evidence_refs`.

## 6. Connections
- is_a Planned process (RC-3.0 parent).
- assesses (BCSOR:104) BCSO:0435 Adverse event.
- diagnoses (BCSOR:036) BCSO:0149 Adverse effect.
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule: Naranjo or WHO-UMC.
- tests (BCSOR:112) BCSO:0113 Hypothesis: the drug-caused hypothesis.
- discriminates among (BCSOR:035) BCSO:0115 Differential set: drug versus disease, other drugs, procedure.

## 7. Domain profile bindings
Pharmacovigilance profile: ICH E2A definitions of adverse event and adverse drug reaction [S3, high]; WHO-UMC causality categories [S2, high].

## 8. Physiological exemplar
A patient in septic shock on noradrenaline develops digital ischaemia. Candidate causes: vasopressor-induced vasoconstriction, the shock state itself (low flow, disseminated intravascular coagulation), and arterial line complications. Temporal relation and dose are compatible, but alternative causes exist and rechallenge is not possible, so a Naranjo-type assessment typically lands at "possible" or "probable" rather than "definite". [authoring judgment] Naranjo items include previous reports, timing, dechallenge, rechallenge, alternative causes, placebo response, drug levels, dose relationship, prior similar reaction and objective evidence [S1, high].

## 9. Failure and pathophysiology
Failures: attributing an event to a drug because of timing alone (A15); ignoring the disease as cause; algorithms that assume dechallenge and rechallenge information that critical care rarely has; low inter-rater agreement. [authoring judgment]

## 10. Observables and measurement
Item responses and total score (Naranjo: integer from −4 to 13) or category; inter-rater agreement measured by kappa where studied [S1, high].

## 11. Temporal behaviour
Performed after the event, revised as dechallenge outcome, drug levels or alternative-cause evidence arrive; time-to-onset is a key item. [authoring judgment]

## 12. Clinical reasoning use
Question: did this intervention cause this event in this patient? It decides whether to stop the drug, report it, and avoid rechallenge. Ignoring the structure leads to false attribution (stopping a needed drug) or missed adverse reactions. [authoring judgment]

## 13. Intervention and pharmacological evidence
Pharmacovigilance systems use structured causality assessment for individual case safety reports; WHO-UMC criteria are the standard for the WHO Programme for International Drug Monitoring [Evidence: guideline] [S2, high]. The Naranjo scale was developed and tested for inter-rater reliability [Evidence: observational] [S1, high].

## 14. Non-biological realization
Incident root-cause attribution of a failure to a specific model update or component, with timing, rollback (dechallenge), re-deployment (rechallenge) and alternative causes. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Naranjo: score s = Σ_k w_k·r_k over 10 items, r_k ∈ {yes, no, do not know}, mapped to category by thresholds [S1, high]. Bayesian form: posterior odds (drug caused event | case data) = prior odds × Π likelihood ratios of case features, with alternative causes as competing hypotheses.

## 16. Parameters and ranges
- Naranjo score threshold for definite | N_definite | 9 or above | score points | [S1, high]
- Naranjo score range for probable | N_probable | 5 to 8 | score points | [S1, high]
- Naranjo score range for possible | N_possible | 1 to 4 | score points | [S1, high]
- Naranjo score for doubtful | N_doubtful | 0 or below | score points | [S1, high]

## 17. Computational realization
A `CausalityAssessment` record linking event, intervention, method, items and result, held in RT06; RT07 (reasoning engine) maintains alternative causes as competing hypotheses; RT05 (semantic validator) refuses an adverse-effect assertion without an assessment; RT12 replays the assessment. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Its result informs P017 ReassessmentRequired (an adverse response reopens the differential) and the HardContraindication term of P007 ActionAdmissible for rechallenge. [authoring judgment]

## 19. Executable check
`assess_causality(event, intervention, method)` refuses an assessment where the event precedes the intervention, refuses a category without item responses, and refuses "certain" or "definite" when alternative causes are unexcluded.

## 20. Falsifier
If cases assessed as "definite" or "certain" showed rechallenge recurrence no more often than cases assessed "possible", the assessment would not be discriminating causation.

## 21. Competency questions
- How likely is it that this drug caused this event, by which method?
- Which alternative causes were considered and how were they excluded?

## 22. Axiom bindings
- A12 Uncertainty explicitness: "do not know" responses and unassessable cases are kept, not collapsed.
- A13 Provenance requirement: high-consequence attributions carry their evidence and assessor.
- A14 Causal-claim burden: the attribution names its method.
- A15 Association non-equivalence: timing alone does not establish causation.

## 23. Source register
- S1: Naranjo CA et al., 1981, A method for estimating the probability of adverse drug reactions, Clinical Pharmacology and Therapeutics 30(2):239 to 245.
- S2: Uppsala Monitoring Centre, The use of the WHO-UMC system for standardised case causality assessment (who-umc.org; current version to confirm).
- S3: ICH, 1994, E2A Clinical Safety Data Management: Definitions and Standards for Expedited Reporting.

## 24. Known gaps and limitations
Naranjo was not designed for critical care, where rechallenge and placebo items are rarely answerable and many drugs are given together; its categories are coarse. The definition says "likelihood", but most tools give ordinal categories, not probabilities.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
