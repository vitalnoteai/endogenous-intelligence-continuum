---
id: BCSO:0438
label: Target engagement
module: M10
parent: BCSO:0100
constraints: A03, A10, A15, A44
predicates: P018
links:
  - BCSOR:103 BCSO:0529 | is about: target engagement evidence is about one pharmacological target (receptor, enzyme, channel)
  - BCSOR:029 BCSO:0114 | evidence for: engagement supports the proximal step of the mechanism hypothesis, not the downstream outcome
  - BCSOR:101 BCSO:0237 | derived from: the evidence is derived from a measurement act (receptor occupancy imaging, enzyme activity, proximal pharmacodynamic marker)
  - BCSOR:032 BCSO:0104 | has uncertainty: occupancy and proximal-marker estimates carry declared uncertainty
---
# BCSO:0438 Target engagement

## 1. Identity
ID BCSO:0438, label Target engagement, module M10 Response, Recovery & Prevention, release parent BCSO:0100 Evidence item.
Release definition (RC-3.0 draft, Tier 1): "Evidence that an intervention reached and acted on its intended target, independent of downstream outcome."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: an evidence item about a proximal step in the chain from exposure to outcome. Parent Evidence item fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the intervention, the target, the measure and the result: dopamine D2 receptor occupancy of 70 percent measured by PET after an antipsychotic dose [S2, high]; an immediate rise in systemic vascular resistance and MAP within minutes of starting noradrenaline, showing alpha-1 receptors are engaged [S3, high]; a fall in resting heart rate and a blunted heart rate response to exercise, showing beta-1 blockade [S3, high].
- Exposure BCSO:0579: the drug is present; engagement says it acted on its target. A drug can be present and not engage (desensitized receptor, wrong target).
- Efficacy BCSO:0521: the capacity to produce an effect once bound. Engagement is evidence of acting at the target in this instance.
- Observed response BCSO:0148: the downstream outcome. Engagement is defined "independent of downstream outcome".
- Biomarker BCSO:0191: a measured indicator; a proximal pharmacodynamic biomarker can be the measurement from which engagement evidence is derived.

## 4. Necessary conditions
- A named intended target.
- A measurement that reflects interaction at the target or its immediate consequence, not the clinical outcome.
- A comparison with baseline or a reference (occupancy against unbound, marker against pre-dose).

## 5. Required attributes
- `intervention_ref`, `target_ref`, `measure` (occupancy, enzyme inhibition, proximal marker), `procedure` (A44), `value` with unit and uncertainty, `exposure_at_measurement`, `time` (A02), `reference`.

## 6. Connections
- is_a Evidence item BCSO:0100 (release parent, M07).
- is about (BCSOR:103) BCSO:0529 Pharmacological target: the alpha-1 adrenoceptor, the beta-1 adrenoceptor, the D2 receptor.
- evidence for (BCSOR:029) BCSO:0114 Mechanism hypothesis: engagement supports the first step only.
- derived from (BCSOR:101) BCSO:0237 Measurement act: PET imaging, a heart rate response test, SVR from a cardiac output monitor.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- Incoming: Failure attribution BCSO:0436 reads it to separate target-miss from mechanism failure.

## 7. Domain profile bindings
Not warranted: target engagement measures are assay- and imaging-specific methods; there is no single external code for the evidence class.

## 8. Physiological exemplar
In first-episode schizophrenia, PET D2 occupancy predicted outcome and harms: clinical response became more likely above about 65 percent occupancy, hyperprolactinaemia above about 72 percent and extrapyramidal side effects above about 78 percent [S2, high]. For noradrenaline in septic shock, a MAP and SVR rise after starting or increasing the infusion is evidence of alpha-1 engagement; a lack of rise at high dose, with a confirmed running infusion, suggests adrenergic hyporesponsiveness at the target rather than mechanism failure downstream [S3, high] [authoring judgment].

## 9. Failure and pathophysiology
Engagement fails when exposure at the site is too low, when the target is desensitized or downregulated (prolonged catecholamine exposure, acidosis), or when the drug acts on the wrong target [S3, high]. The reasoning failure is to read a negative outcome as mechanism failure without engagement evidence, or to read engagement as success when the downstream mechanism does not carry the effect to the outcome [S4, high].

## 10. Observables and measurement
Receptor occupancy by PET (percent), enzyme activity inhibition (percent of baseline), proximal pharmacodynamic markers (heart rate response to exercise or isoprenaline challenge for beta-blockade, SVR and MAP response for vasopressors), each with its procedure (A44) [S2, high] [S3, high].

## 11. Temporal behaviour
Engagement follows exposure at the site with a lag set by distribution and binding kinetics: seconds to minutes for IV vasopressors, hours for oral drugs, and may persist after plasma levels fall for slowly dissociating drugs [S3, high].

## 12. Clinical reasoning use
Question: did the drug actually act on its target, so that a failure downstream points to the mechanism rather than the delivery or the target? Ignoring the class blames the mechanism for a target miss, or the drug for a disease that does not run through its target [S4, high].

## 13. Intervention and pharmacological evidence
The three pillars framework (exposure at the site of action, target binding, expression of pharmacology) associated demonstration of all three with better Phase II success in a pharmaceutical portfolio review [Evidence: observational] [S4, high]. PET D2 occupancy thresholds for response and harm in first-episode schizophrenia [Evidence: RCT] [S2, high].

## 14. Non-biological realization
Verification that an action executed on the intended component: after a configuration push, reading back the running configuration on the target host shows the change took effect there, regardless of whether the user-facing error rate improved. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Fractional occupancy at equilibrium θ = C / (C + K_D), with C the free concentration at the target and K_D the dissociation constant; engagement evidence TE = (measure m, value θ̂ or Δmarker, uncertainty σ, procedure π) such that TE supports "engaged" when θ̂ ≥ θ_min for a profile-declared θ_min [S3, high] [authoring judgment].

## 16. Parameters and ranges
- D2 occupancy above which antipsychotic response became more likely | θ_resp | about 65 | percent | [S2, high]
- D2 occupancy above which hyperprolactinaemia became more likely | θ_prl | about 72 | percent | [S2, high]
- D2 occupancy above which extrapyramidal side effects became more likely | θ_eps | about 78 | percent | [S2, high]

## 17. Computational realization
A `TargetEngagement` evidence item attached to an intervention and target, stored in RT06 (event-sourced state store). RT07 (differential and inference engine) reads it in failure attribution; RT05 (semantic validator) refuses engagement inferred from the clinical outcome itself, and refuses a mechanism-failure attribution while engagement is UNKNOWN and measurable; RT09 (assurance kernel) uses it in P018. [authoring judgment]

## 18. Predicate roles
- P018 MechanismMatched(intervention, hypothesis, Profile): the intervention target must be explicitly linked to a maintained mechanism with sufficient evidence; "proxy improvement alone is insufficient". Target engagement is the evidence that the link was exercised in this patient, kept separate from proxy outcome improvement [S5, high]. P018 does not name this class; binding by authoring judgment.

## 19. Executable check
`target_engagement(intervention, target, measure)` refuses evidence derived from the downstream clinical outcome, refuses a measure with no declared procedure, and refuses "engaged" when exposure at the time of measurement is unknown and the measure cannot distinguish engagement from spontaneous change.

## 20. Falsifier
If target engagement measures did not separate interventions that later failed for target reasons from those that failed for mechanism reasons, better than outcome data alone, the class would not earn its place in failure attribution.

## 21. Competency questions
- Did the intervention reach and act on its intended target in this patient?
- Is a negative outcome a target miss or a mechanism failure?
- At what level of engagement do benefit and harm appear?

## 22. Axiom bindings
- A03 Observation-state separation: the engagement measure is not the target state itself.
- A10 Mechanism/evidence distinction: engagement is evidence, held separately from the mechanism hypothesis.
- A15 Association non-equivalence: outcome improvement after dosing is not engagement evidence.
- A44 Procedure dependence: occupancy and marker results depend on the procedure used.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/source/class_additions.csv, row BCSO:0438.
- S2: Kapur S, Zipursky R, Jones C, Remington G and Houle S, 2000, Relationship between dopamine D2 occupancy, clinical response, and side effects: a double-blind PET study of first-episode schizophrenia, American Journal of Psychiatry 157(4):514 to 520.
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapters on pharmacodynamics and adrenergic agonists and antagonists; edition and page to confirm.
- S4: Morgan P, Van Der Graaf PH, Arrowsmith J et al., 2012, Can the flow of medicines be improved? Fundamental pharmacokinetic and pharmacological principles toward improving Phase II survival, Drug Discovery Today 17(9-10):419 to 424.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P018.

## 24. Known gaps and limitations
Release finding: the why_needed draft [S1, high] (separates target-miss from mechanism failure) is right. The definition's "reached and acted on" joins exposure at the site and binding; Occupancy BCSO:0548 (Tier 2) is the natural target for the measure (wanted link: BCSOR:101 derived from or BCSOR:102 indicated by BCSO:0548, Tier 2). Engagement thresholds often define an Exposure target BCSO:0581, but no relation says "defines"; BCSOR:101 derived from runs from the exposure target to this evidence and belongs in that record. Kapur's study design is described here as double-blind as in its title; the evidence tag RCT refers to that design and should be checked.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
