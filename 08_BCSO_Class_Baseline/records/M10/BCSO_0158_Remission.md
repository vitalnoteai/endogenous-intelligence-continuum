---
id: BCSO:0158
label: Remission
module: M10
parent: System state
constraints: A02, A12, A22, A46
predicates: none
links:
  - BCSOR:050 BCSO:0165 | meets recovery criterion: remission is declared against a stated criterion of reduced manifestations
  - BCSOR:070 BCSO:0222 | persists for: remission criteria usually require a minimum duration
  - BCSOR:027 BCSO:0086 | moderated by: durability of remission depends on maintaining factors still present
  - BCSOR:038 BCSO:0128 | has prognosis: remission carries a prognosis that includes relapse risk
  - BCSOR:044 BCSO:0168 | precedes: remission is the period from which relapse is measured
---
# BCSO:0158 Remission

## 1. Identity
ID BCSO:0158, label Remission, module M10 Response, Recovery & Prevention, RC-3.0 parent System state.
RC-3.0 definition: "A state in which defined manifestations of a condition are reduced or absent, without asserting that the underlying mechanism is eliminated."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A system state defined by the absence or reduction of manifestations, explicitly agnostic about mechanism. Parent System state fits: the RC-3.0 definition names the state in which the manifestations are reduced or absent, not the change into it. [authoring judgment]

## 3. Scope and distinctions
An instance is a state in which defined manifestations of a named condition are reduced or absent by a declared criterion. Complete remission in acute myeloid leukaemia: marrow blasts below 5 percent, no circulating blasts, neutrophils at least 1.0 × 10^9/L and platelets at least 100 × 10^9/L, while measurable residual disease may still be present [S1, high].
- Recovered state BCSO:0235: requires function restored, reserve adequate, burden acceptable and persistence. Remission says only that manifestations are reduced. Test: are reserve, burden and residual deficit assessed?
- Stabilized state BCSO:0156: deterioration ceased; manifestations may still be present.
- Partial response BCSO:0151: an assessment of response to an intervention; remission is a state of the condition, with or without treatment.

## 4. Necessary conditions
- A named condition with defined manifestations.
- A criterion for "reduced" or "absent".
- The criterion met at a time or over an interval (A02).
- No claim that the mechanism is eliminated. If elimination is claimed, the class is cure or recovery, not remission.

## 5. Required attributes
- `condition_ref`, `manifestations[]`, `criterion_ref` (complete or partial), `onset` (A02), `minimum_duration`, `mechanism_status` (eliminated, persists, unknown), `residual_markers[]`.

## 6. Connections
- is_a System state BCSO:0016 (release parent, M02).
- meets recovery criterion (BCSOR:050) BCSO:0165 Recovery criterion: remission criteria are used here as the declared criterion (field 24).
- persists for (BCSOR:070) BCSO:0222 Duration.
- moderated by (BCSOR:027) BCSO:0086 Maintaining factor: persistent measurable residual disease shortens remission.
- has prognosis (BCSOR:038) BCSO:0128 Prognosis.
- precedes (BCSOR:044) BCSO:0168 Relapse.

## 7. Domain profile bindings
In a haematological oncology profile, complete remission and its variants are defined by the European LeukemiaNet response criteria [S1, high]. The binding is profile-specific. [authoring judgment]

## 8. Physiological exemplar
The haemorrhage exemplar does not fit well: acute haemorrhage resolves or recurs but is not usually said to remit. The honest example is AML complete remission as defined in field 3, where the ELN criteria also recognise complete remission with or without measurable residual disease, so the mechanism may persist below morphological detection [S1, high]. In bleeding disorders, a related use is remission of immune thrombocytopenia with platelet counts restored while the autoimmune mechanism may persist [S2, moderate].

## 9. Failure and pathophysiology
Remission ends in relapse when the persisting mechanism reasserts itself [S1, high]. The reasoning failure is treating remission as cure: stopping surveillance or maintenance because manifestations are gone, when the definition deliberately makes no claim about mechanism [authoring judgment].

## 10. Observables and measurement
Condition-specific: marrow blast percentage (percent), blood counts (× 10^9/L), measurable residual disease by flow cytometry or molecular methods, with assay detection limits [S1, high].

## 11. Temporal behaviour
Begins when criteria are first met; many definitions require a minimum duration. It may last indefinitely or end in relapse; the hazard of relapse often falls with time in remission [S1, high] [authoring judgment].

## 12. Clinical reasoning use
Question: are the manifestations gone, and what does that say, and not say, about the disease? Ignoring the mechanism-agnostic wording leads to premature stopping of therapy or surveillance [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: remission is the state an intervention aims at in a condition-specific profile, and evidence for achieving it belongs to those condition-specific intervention records.

## 14. Non-biological realization
A recurring software defect whose symptom (crash reports) has stopped after a configuration change, though the root cause was never found: remission, not fix [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Rem([t_r, t]) = ∀ m ∈ M_def: severity_m(τ) ≤ θ_m for τ ∈ [t_r, t], with M_def the defined manifestations and θ_m the remission threshold (0 for complete remission); mechanism status is a separate variable μ ∈ {eliminated, persists, unknown} and is not implied by Rem. [authoring judgment]

## 16. Parameters and ranges
- AML complete remission marrow blast threshold | blasts | below 5 | percent | [S1, high]
- AML complete remission neutrophil count | ANC | at least 1.0 | × 10^9/L | [S1, high]
- AML complete remission platelet count | PLT | at least 100 | × 10^9/L | [S1, high]

## 17. Computational realization
A `Remission` state with a `mechanism_status` field that defaults to UNKNOWN. RT05 (semantic validator) refuses to infer recovered or cured from remission; RT11 (monitor) schedules surveillance for relapse at profile-defined intervals; RT06 (event-sourced state store) records start and end [S3, high]. [authoring judgment]

## 18. Predicate roles
No release predicate names Remission in its source basis. It is the "prior_state" argument of P011 Recurrence, whose definition refers to a period meeting declared recovery or remission criteria [S4, high].

## 19. Executable check
`remission(condition, manifestations, criterion, time)` refuses a record with no named condition or criterion, and refuses a `mechanism_status` of "eliminated" without separate evidence; it never returns Recovered.

## 20. Falsifier
If patients in remission by the declared criteria relapsed as often and as early as patients not meeting them, the criteria do not capture a meaningful state.

## 21. Competency questions
- Which manifestations are reduced or gone, by which criterion, and since when?
- Is the mechanism known to persist, known to be gone, or unknown?
- What surveillance horizon applies for relapse?

## 22. Axiom bindings
- A02 State-time binding: remission has a start time and duration.
- A12 Uncertainty explicitness: mechanism status stays UNKNOWN unless evidenced.
- A22 Recovery persistence: remission criteria name a duration and horizon.
- A46 Outcome realization distinction: meeting remission criteria does not imply global recovery.

## 23. Source register
- S1: Döhner H et al., 2022, Diagnosis and management of AML in adults: 2022 recommendations from an international expert panel on behalf of the ELN, Blood 140(12):1345 to 1377.
- S2: Rodeghiero F et al., 2009, Standardization of terminology, definitions and outcome criteria in immune thrombocytopenic purpura of adults and children: report from an international working group, Blood 113(11):2386 to 2393.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P011.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): there is no "remission criterion" class, so this record uses BCSOR:050 to BCSO:0165 Recovery criterion, which over-reads remission as recovery; a remission criterion class or a "meets remission criterion" relation would be cleaner. RC-3.0 C047 reworded the definition to name the state rather than a "reduction or disappearance", so the class and its parent System state now name the same kind of thing, and the record no longer has to read a change as a state. The cardiovascular exemplar does not fit; oncology and immune thrombocytopenia are used instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
