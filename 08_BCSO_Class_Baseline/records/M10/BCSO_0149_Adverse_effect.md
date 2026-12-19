---
id: BCSO:0149
label: Adverse effect
module: M10
parent: Outcome realization
constraints: A14, A15, A21, A46
predicates: P017
links:
  - BCSOR:028 BCSO:0095 | manifests as: the adverse effect shows itself through signs, symptoms or measured changes
  - BCSOR:037 BCSO:0126 | has severity: each adverse effect is graded for severity
  - BCSOR:086 BCSO:0263 | depends on assumption: the causal-evidence status rests on declared identification assumptions
  - BCSOR:090 BCSO:0268 | has loss: the adverse effect carries a declared loss in the decision model
  - BCSOR:060 BCSO:0196 | recorded in: the adverse effect and its causality grade are written to clinical documentation
---
# BCSO:0149 Adverse effect

## 1. Identity
ID BCSO:0149, label Adverse effect, module M10 Response, Recovery & Prevention, RC-3.0 parent Outcome realization.
RC-3.0 definition: "A harmful or undesirable realized state, event, or process caused or plausibly caused by an intervention or exposure under a declared causal-evidence status."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A realized outcome (state, event or process) plus a declared causal-evidence status linking it to an intervention or exposure. Parent Outcome realization fits for the harm itself; the causal status is an attached assertion, not part of the realization (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is a real harm with a named suspected cause and a stated causality grade: ionised calcium falling to 0.85 mmol/L during massive transfusion, graded "probable" from citrate load.
- Complication BCSO:0170: an additional adverse condition arising from the primary condition, the intervention, or both. Adverse effect requires the intervention or exposure as the suspected cause; a complication of the disease alone is not an adverse effect. Test: is the intervention or exposure the declared cause?
- Harm BCSO:0270: an outcome assessment of harm in the decision model; adverse effect is the realized event. Test: does it exist in the patient (realization) or in the evaluation (assessment)?
- Hazard BCSO:0288: a potential source of harm; adverse effect is realized harm.
- Observed response BCSO:0148: any change after intervention; an adverse effect is a harmful one with a causal status.

## 4. Necessary conditions
- A realized harmful or undesirable state, event or process. A merely possible harm is a hazard or risk.
- A named intervention or exposure.
- A declared causal-evidence status (for example certain, probable, possible, unlikely). Without it, the record is only temporal association (A15).

## 5. Required attributes
- `realization_ref` (state, event or process), `suspected_cause_ref`, `causality_status` and the method used to grade it, `severity` with scale, `onset` and `latency` from exposure (A02), `dechallenge` and `rechallenge` results where known, `seriousness`, `reported_to`.

## 6. Connections
- is_a Outcome realization BCSO:0233 (release parent, M02).
- manifests as (BCSOR:028) BCSO:0095 Manifestation: hypocalcaemia manifests as hypotension refractory to volume and prolonged QT.
- has severity (BCSOR:037) BCSO:0126 Severity: graded on a declared scale.
- depends on assumption (BCSOR:086) BCSO:0263 Identification assumption: no other cause of low calcium is active.
- has loss (BCSOR:090) BCSO:0268 Loss: the harm enters the decision model as a loss.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.
- Incoming: Intervention BCSO:0133 has adverse effect (BCSOR:048); Recurrence-prevention BCSO:0164 has adverse effect.

## 7. Domain profile bindings
In a pharmacovigilance profile, adverse events are coded in a terminology such as MedDRA [authoring judgment] and the causality grade follows the WHO-UMC system [S1, high]. These codes belong to the profile, not the neutral class. [authoring judgment]

## 8. Physiological exemplar
During haemorrhage resuscitation, recognised adverse effects of the interventions include hypocalcaemia from citrate in stored blood, dilutional coagulopathy and hypothermia from large crystalloid volumes, transfusion-associated circulatory overload and transfusion-related acute lung injury; the European trauma guideline recommends monitoring and maintaining ionised calcium in the normal range during massive transfusion and limiting crystalloid [S2, high].

## 9. Failure and pathophysiology
An adverse effect arises when an intervention acts on more than its target (citrate chelates calcium systemically), overshoots (fluid overload), or interacts with the patient state (hypothermia worsening coagulopathy) [S2, high]. The reasoning failure is attributing every post-intervention harm to the intervention, or none of them: both collapse the causal status that the definition requires [S3, moderate].

## 10. Observables and measurement
The harm is observed through its manifestations: ionised calcium (mmol/L), temperature (°C), coagulation tests or viscoelastic assays, oxygenation (PaO2/FiO2) [S2, high]. Causality is graded with a structured method, such as the WHO-UMC categories or the Naranjo scale, which scores timing, dechallenge, rechallenge, alternative causes and dose relation [S1, high] [S3, moderate].

## 11. Temporal behaviour
Onset may be immediate (citrate hypocalcaemia during rapid transfusion), within hours (TRALI within 6 hours of transfusion by definition), or delayed (alloimmunisation) [S2, high] [S4, moderate]. Latency is part of the causality grade: harm before exposure excludes the intervention.

## 12. Clinical reasoning use
Question: is this new problem caused by what we did, and does that change what we should do? Ignoring the class means pressing on with a harmful intervention, or abandoning a needed one for a harm it did not cause (A21) [authoring judgment].

## 13. Intervention and pharmacological evidence
Calcium replacement to keep ionised calcium in the normal range during massive transfusion is recommended [Evidence: guideline] [S2, high]. Restricting crystalloid volume in bleeding trauma patients reduces dilutional coagulopathy [Evidence: guideline] [S2, high].

## 14. Non-biological realization
A security patch that fixes a vulnerability but doubles login latency; the latency regression is logged with a causality status after a rollback test (dechallenge) [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
AE = (h, x, c, s, τ): harm realization h, exposure x, causal status c ∈ {certain, probable, possible, unlikely, unassessable}, severity s, latency τ = t_h − t_x with τ ≥ 0 required for c above unlikely. Where a causal model exists, the attributable fraction is AF = (P(h | x) − P(h | ¬x)) / P(h | x) [S3, moderate] [authoring judgment].

## 16. Parameters and ranges
- ionised calcium normal range used as replacement target | iCa | about 1.1 to 1.3 | mmol/L | [S2, moderate]
- TRALI onset window after transfusion | τ_TRALI | within 6 | hours | [S4, moderate]
- Naranjo score categories | N | 9 or more definite, 5 to 8 probable, 1 to 4 possible, 0 or less doubtful | points | [S3, moderate]

## 17. Computational realization
An `AdverseEffect` record linking a realization to an exposure with a causality grade. RT11 (monitor) watches the harm channels named in each expected response, concurrently with benefit (A21); RT05 (semantic validator) refuses a causality grade higher than "possible" when latency is negative or no alternative causes were considered; RT09 (assurance kernel) uses active adverse effects to re-evaluate admissibility of continuing the intervention [S5, high]. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): input. An adverse response reopens the differential and the plan [S6, high]. P017 does not name this class in its source basis.
- P007 ActionAdmissible reads active adverse effects through its safety and contraindication terms. [authoring judgment]

## 19. Executable check
`adverse_effect(harm, exposure, causality, method)` refuses a record with no causality status, a causality grade of "probable" or higher when the harm began before the exposure, or a grade with no named grading method; it returns UNKNOWN causality rather than "unrelated" when alternative causes were not assessed (A12).

## 20. Falsifier
If harms graded "probable" by this record's method recurred no more often on rechallenge, and resolved no more often on dechallenge, than harms graded "unlikely", the causality grading carries no information.

## 21. Competency questions
- Is this harm plausibly caused by the intervention, and by what method was that judged?
- Should the intervention stop, change, or continue with mitigation?
- Which harms were expected and watched for, and which were not?

## 22. Axiom bindings
- A14 Causal-claim burden: the causal status names the method and assumptions.
- A15 Association non-equivalence: harm after an intervention is not caused by it without a causal grade.
- A21 Adverse response monitoring: harms are monitored concurrently with benefit.
- A46 Outcome realization distinction: the realized harm, its assessment as harm (BCSO:0270) and the specification of acceptable harm are distinct.

## 23. Source register
- S1: World Health Organization and Uppsala Monitoring Centre, The use of the WHO-UMC system for standardised case causality assessment, World Health Organization, published 5 June 2013 (3 pages); verified 2026-12-18.
- S2: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23:98.
- S3: Naranjo CA et al., 1981, A method for estimating the probability of adverse drug reactions, Clinical Pharmacology and Therapeutics 30(2):239 to 245.
- S4: Kleinman S et al., 2004, Toward an understanding of transfusion-related acute lung injury: statement of a consensus panel, Transfusion 44(12):1774 to 1789.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007 and P017.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the definition puts a causal-evidence status inside an Outcome realization, which A46 says should stay separate from assessments; a profile should store the grade as an attached assertion. Adverse effect and Complication BCSO:0170 overlap when the intervention causes a complication; the separating test in field 3 is authoring judgment. The ionised calcium range varies by laboratory and should be taken from the local reference interval.
Source check 2026-12-18: the WHO-UMC document (S1) does not prescribe MedDRA coding; that part of the claim is now authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
