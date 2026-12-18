---
id: BCSO:0816
label: Safety signal
module: M27
parent: BCSO:0113
constraints: A10, A11, A13, A15, A21
predicates: P017
links:
  - BCSOR:103 BCSO:0435 | is about: the adverse event type suspected to be associated with the intervention
  - BCSOR:103 BCSO:0133 | is about: the intervention (drug, device, procedure or model) suspected of causing it
  - BCSOR:101 BCSO:0101 | derived from: the evidence set that raised it (case reports, disproportionality, trial or registry data)
  - BCSOR:112 BCSO:0817 | tested by: verification by a pharmacoepidemiological study, trial reanalysis or targeted review
  - BCSOR:032 BCSO:0104 | has uncertainty: the strength and uncertainty of the suspected association
---
# BCSO:0816 Safety signal

## 1. Identity
ID BCSO:0816, label Safety signal, module M27 Knowledge Generation & Learning Systems, release parent BCSO:0113 Hypothesis (RC-3.0 draft, Tier 1).
Definition: "A hypothesis, from one or more sources, of a new potentially causal intervention-event association, or new aspect of a known one, warranting verification (CIOMS VIII)."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A hypothesis, specifically an unverified causal hypothesis about harm from an intervention. Parent Hypothesis fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a disproportionality signal of acute kidney injury with a drug in a spontaneous-report database; a cluster of device malfunctions; an excess of a rare event in a trial's safety data; a pattern of patient harm following a deployed model's recommendations.
- Adverse event BCSO:0435: an untoward occurrence after an intervention, causal or not; a signal hypothesizes a causal association across many such events.
- Adverse effect BCSO:0149: a harm caused by the intervention; what a confirmed signal becomes.
- Alert BCSO:0373: an operational message about one case; a signal is a population-level hypothesis.
- Knowledge claim BCSO:0812: an accepted proposition. A signal is not yet accepted; verification makes it a claim (refuted or confirmed).

## 4. Necessary conditions
- An intervention and an event type.
- A suspected, potentially causal association that is new, or a new aspect (severity, population, frequency) of a known one.
- Evidence from at least one source warranting verification. Without the "warranting verification" judgment it is a statistical alert, not yet a signal.

## 5. Required attributes
- `signal_id`, `intervention_ref`, `event_type` (for example MedDRA preferred term), `sources[]`, `detection_method` (case review, disproportionality, trial data), `statistic` (PRR, ROR, IC with interval), `case_count`, `detected_at` (A02), `status` (new, under evaluation, refuted, confirmed, closed), `assessor`, `actions`.

## 6. Connections
- is_a BCSO:0113 Hypothesis (release parent).
- is about (BCSOR:103) BCSO:0435 Adverse event.
- is about (BCSOR:103) BCSO:0133 Intervention.
- derived from (BCSOR:101) BCSO:0101 Evidence set.
- tested by (BCSOR:112) BCSO:0817 Study.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- Incoming: BCSO:0813 Knowledge update can be triggered by it.

## 7. Domain profile bindings
Event types bind to MedDRA preferred terms and drugs to their authorized product identifiers in a pharmacovigilance profile; the signal itself is managed under CIOMS VIII and regulatory good pharmacovigilance practice rather than coded [S1, high].

## 8. Physiological exemplar
Kidney injury with hydroxyethyl starch in shock and sepsis: a suspected association that large randomized trials verified (more renal replacement therapy with HES than with crystalloid) [S2, high], leading to regulatory restriction. Illustrative disproportionality: if 12 of 400 reports for drug X describe acute kidney injury against 1,000 of 100,000 reports for all other drugs, PRR = (12/400)/(1,000/100,000) = 3.0, which with at least 3 cases and chi-squared ≥ 4 meets a common screening threshold [S3, high] [authoring judgment]. Haemorrhage example: a cluster of thrombotic events after a haemostatic agent in trauma patients would be a signal requiring verification against the expected background rate. [authoring judgment]

## 9. Failure and pathophysiology
Signals fail as false positives (confounding by indication, notoriety bias after media attention, duplicate reports) and as false negatives (under-reporting, masking by heavily reported drugs) [S1, high]. Treating a signal as a confirmed causal claim (A15) or ignoring it because spontaneous reports "prove nothing" are both errors. [authoring judgment]

## 10. Observables and measurement
Disproportionality statistics on spontaneous-report databases: proportional reporting ratio (PRR), reporting odds ratio (ROR), Bayesian information component (IC); case series review with causality assessment; observed-versus-expected analysis against background rates [S1, high] [S3, high].

## 11. Temporal behaviour
Signals emerge after deployment, when exposure is wide enough to reveal rare events; their life cycle is detection, validation, prioritization, assessment, and action or closure [S1, high]. Time to signal depends on exposure volume and reporting. [authoring judgment]

## 12. Clinical reasoning use
Question: is there a new, possibly causal harm from this intervention that we must verify? The error from ignoring the class is that harms invisible in pre-approval trials go undetected; the error from overreading it is withdrawing useful treatments on confounded reports. [authoring judgment]

## 13. Intervention and pharmacological evidence
Verified harm from HES (renal replacement therapy, mortality in sepsis) came from RCTs [Evidence: RCT] [S2, high]. Screening thresholds for disproportionality are conventions supported by methodological work, not by outcome trials [Evidence: expert consensus] [S3, high].

## 14. Non-biological realization
An anomaly flag suggesting a deployed model or software release causes harm (for example a rise in user-reported failures after a model update), raised for investigation before any rollback decision. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
2×2 table of reports: a (drug, event), b (drug, other events), c (other drugs, event), d (other drugs, other events). PRR = [a/(a+b)] / [c/(c+d)]; ROR = (a·d)/(b·c); screening rule PRR ≥ 2 ∧ χ² ≥ 4 ∧ a ≥ 3 [S3, high]. Signal = ⟨intervention, event, evidence, statistic, status⟩.

## 16. Parameters and ranges
- PRR screening threshold | PRR_min | 2 | ratio | [S3, high]
- chi-squared screening threshold | chi2_min | 4 | dimensionless | [S3, high]
- minimum case count for a PRR signal | a_min | 3 | reports | [S3, high]

## 17. Computational realization
A `SafetySignal` hypothesis object created by RT11 (monitor) from disproportionality or observed-versus-expected rules, or by a reviewer. It opens an evaluation obligation and is kept separate from adverse-effect claims (A10); verification by a study updates its status, and a confirmed signal triggers a knowledge update (BCSO:0813) and, if needed, a P017 reassessment of patients on the intervention. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired: a confirmed or high-priority signal is material new evidence about an adverse response, reopening the differential and the treatment plan for exposed patients. P017 does not name BCSO:0816 in its source basis; the binding is by role. [authoring judgment]

## 19. Executable check
`validate_signal(s)` requires intervention, event type, sources and status. It refuses a signal recorded as a confirmed adverse effect without a verification record, refuses closure without an assessment, and refuses a PRR-based signal with fewer than the declared minimum cases.

## 20. Falsifier
If signals meeting the screening rules were confirmed on verification no more often than random intervention-event pairs, the detection method would have no value and the record's thresholds would be wrong.

## 21. Competency questions
- Which open signals concern this intervention, and what is their status?
- What evidence raised the signal, and how strong is it?
- Which patients are exposed and need reassessment if it is confirmed?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the signal hypothesis is kept separate from the reports supporting it.
- A11 Differential preservation: alternative explanations (confounding, reporting artifacts) stay open until excluded.
- A13 Provenance requirement: reports and analyses behind the signal are traceable.
- A15 Association non-equivalence: disproportionality is not causation.
- A21 Adverse response monitoring: monitoring for harm runs alongside benefit.

## 23. Source register
- S1: Council for International Organizations of Medical Sciences, 2010, Practical Aspects of Signal Detection in Pharmacovigilance: Report of CIOMS Working Group VIII, CIOMS, Geneva.
- S2: Myburgh JA et al., 2012, Hydroxyethyl starch or saline for fluid resuscitation in intensive care, New England Journal of Medicine 367(20):1901 to 1911.
- S3: Evans SJW, Waller PC and Davis S, 2001, Use of proportional reporting ratios (PRRs) for signal generation from spontaneous adverse drug reaction reports, Pharmacoepidemiology and Drug Safety 10(6):483 to 486.

## 24. Known gaps and limitations
Release finding: the definition is drug-centred via CIOMS VIII but the class is meant to cover devices and deployed models; "intervention" is read broadly. Evidence surveillance BCSO:0819 (Tier 2) is the process that detects signals (wanted link: BCSOR:101 derivation from BCSO:0819, Tier 2). Adverse event BCSO:0435 is the in-scope target; a confirmed signal would link to Adverse effect BCSO:0149 by a "confirmed as" relation, which does not exist.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
