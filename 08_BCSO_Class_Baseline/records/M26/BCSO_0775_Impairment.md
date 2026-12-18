---
id: BCSO:0775
label: Impairment
module: M26
parent: BCSO:0026
constraints: A07, A37, A45, A53
predicates: none
links:
  - BCSOR:117 BCSO:0003 | quality of: an impairment inheres in a component's structure or function, not in the whole agent
  - BCSOR:025 BCSO:0774 | an impairment contributes to activity limitation but is neither necessary nor sufficient for it
  - BCSOR:082 BCSO:0247 | the deviation is judged against a declared reference interval for the component's structure or function
  - BCSOR:037 BCSO:0126 | an impairment has a severity, graded on the ICF generic qualifier scale
  - BCSOR:094 BCSO:0276 | an impairment claim is valid at the component scale and is not projected upward without an aggregation rule
---
# BCSO:0775 Impairment

## 1. Identity
ID BCSO:0775, label Impairment, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0026 Functional loss. Tier 1.
Definition (RC-3.0 additions): "A functional loss located at the level of a component's structure or function, as a significant deviation or loss relative to a declared reference."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A quality of a component: a deviation of its structure or function from a reference. Parent Functional loss fits, with the qualification that the ICF includes structural deviations (an amputated limb) that are not losses of function in the narrow sense. [S1, high]

## 3. Scope and distinctions
This is the body-level layer of the WHO ICF: problems in body function or structure such as a significant deviation or loss [S1, high]. Examples: reduced left ventricular ejection fraction; loss of a lower limb after vascular injury and haemorrhage; reduced glomerular filtration after shock-induced acute kidney injury.
- Activity limitation BCSO:0774: difficulty of the whole agent in executing a task. Test: a below-knee amputee with a good prosthesis has an impairment and may have no walking limitation.
- Participation restriction BCSO:0776: involvement in life situations and roles.
- Dysfunction BCSO:0078: a system state of abnormal operation, which may be transient and need not be located in one component; an impairment is a component-level deviation, often persistent.
- Damage BCSO:0342: physical harm to structure; damage may cause impairment, and impairment can exist without damage (congenital absence).
- Residual deficit BCSO:0161: what remains after recovery; residual deficits are often impairments.

## 4. Necessary conditions
- A located component (body structure or function, or a system component).
- A declared reference (population norm, prior baseline, design specification) (A45).
- A deviation from the reference judged significant under a declared rule. Remove the reference and "impairment" cannot be asserted.

## 5. Required attributes
- `component_ref`, `structure_or_function` (s or b in ICF terms), `reference_ref` with population or baseline, `deviation` with value and unit, `severity_qualifier` (0 to 4), `onset`, `persistence`, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0026 Functional loss (RC-3.0 parent).
- quality of (BCSOR:117) BCSO:0003 Component: the heart, kidney, limb.
- contributes to (BCSOR:025) BCSO:0774 Activity limitation: impairment of exercise tolerance contributes to difficulty walking, moderated by compensation and environment.
- has reference interval (BCSOR:082) BCSO:0247 Reference interval: an eGFR reference for age, a normal ejection fraction range.
- has severity (BCSOR:037) BCSO:0126 Severity: ICF qualifier mild, moderate, severe, complete.
- valid at scale (BCSOR:094) BCSO:0276 Scale: component or organ scale.

## 7. Domain profile bindings
ICF profile: body functions chapter codes (b, for example b410 heart functions, b610 urinary excretory functions) and body structures codes (s, for example s750 structure of lower extremity), each with the generic qualifier, are a clean match to this class [S1, high].

## 8. Physiological exemplar
A patient survives haemorrhagic shock from a crushed lower leg. Below-knee amputation leaves an impairment of structure (s750, complete loss), and acute kidney injury from hypoperfusion may leave a reduced filtration rate (b610 impairment) [S1, high]. Both are deviations at component level, recorded whether or not the person can walk or work. [authoring judgment]

## 9. Failure and pathophysiology
Impairments arise from damage, disease, developmental absence or degeneration. The reasoning failure is to read impairment as disability: the ICF model is explicitly non-linear, so the same impairment yields different activity and participation outcomes depending on compensation, assistive devices and environment [S1, high]. The reverse failure is to conclude no impairment because task performance is normal; compensation can hide it (A07). [authoring judgment]

## 10. Observables and measurement
Component-level measures against a reference: ejection fraction (percent), eGFR (mL/min/1.73 m²), joint range (degrees), muscle strength grade, visual acuity; the ICF generic qualifier expresses severity as a percentage band of deviation [S1, high].

## 11. Temporal behaviour
Acute (post-injury), progressive (degenerative) or stable (after amputation); recovery can reduce impairment, rehabilitation often reduces activity limitation without changing impairment. [authoring judgment]

## 12. Clinical reasoning use
Question: which component is deviating, by how much, against which reference? Ignoring the class merges a component fault with its task consequence, so that treatment aimed at the impairment is judged by activity outcomes or rehabilitation is withheld because the impairment cannot be reversed [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Interventions can target the impairment (restoring renal perfusion), compensate for it at activity level (prosthesis), or remove environmental barriers; the ICF framework treats these as distinct targets [Evidence: expert consensus] [S1, high]. Rehabilitation services aim at functioning across all three levels, not at impairment alone [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
A component fault in an engineered or AI system: a failed sensor, a degraded storage disk, a corrupted layer of weights, recorded whether or not the system's tasks still succeed through redundancy. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
For component c with observed property y_c and reference interval R_c: dev = distance(y_c, R_c) normalized to the reference span; Impaired(c, t) iff dev ≥ θ (profile threshold). Severity q = band(dev) with bands 0 to 4%, 5 to 24%, 25 to 49%, 50 to 95%, 96 to 100% mapped to qualifiers 0 to 4 [S1, high].

## 16. Parameters and ranges
- ICF qualifier 1 mild impairment band | q1 | 5 to 24 | percent of deviation | [S1, high]
- ICF qualifier 2 moderate impairment band | q2 | 25 to 49 | percent of deviation | [S1, high]
- ICF qualifier 3 severe impairment band | q3 | 50 to 95 | percent of deviation | [S1, high]
- ICF qualifier 4 complete impairment band | q4 | 96 to 100 | percent of deviation | [S1, high]

## 17. Computational realization
An `Impairment` quality attached to a component, with reference, deviation and qualifier. RT04 (type and unit checker) refuses a deviation without a reference of compatible unit; RT05 (semantic validator) refuses projecting an impairment to an activity limitation without a declared rule (A37); RT11 (monitor) tracks impairment as a residual deficit when evaluating recovery. [authoring judgment]

## 18. Predicate roles
No predicate names Impairment. A persisting impairment is a candidate for ResidualDeficitAcceptable inside P009 Recovered, and for DeficitPersists in P002 Compensated when task performance is preserved by compensation [S3, high]. [authoring judgment]

## 19. Executable check
`validate_impairment(i)` refuses an impairment with no located component, refuses one with no declared reference, refuses a severity qualifier inconsistent with the deviation band, and refuses an inference from impairment alone to activity limitation.

## 20. Falsifier
If ICF-coded impairments predicted activity limitation one-to-one, with no residual variation explained by compensation or environment, the separate impairment layer would be redundant.

## 21. Competency questions
- Which component deviates from its reference, and how severely?
- Does this impairment produce an activity limitation, or is it compensated?
- Is the impairment part of a residual deficit that blocks a recovery claim?

## 22. Axiom bindings
- A07 Compensation distinction: preserved task performance does not mean no impairment.
- A37 Multi-scale consistency: component-level impairment is not projected to agent-level limitation without a rule.
- A45 Reference contextuality: the reference population or baseline must be declared.
- A53 Scale binding: the claim is bound to component scale.

## 23. Source register
- S1: World Health Organization, 2001, International Classification of Functioning, Disability and Health (ICF), Geneva: WHO; definitions of components and the generic qualifier scale (page to confirm).
- S2: World Health Organization and World Bank, 2011, World Report on Disability, Geneva: WHO.
- S3: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P002, P009.

## 24. Known gaps and limitations
The parent Functional loss fits impairment of function but not structural impairment (absence of a limb) unless "functional loss" is read broadly; the ICF treats structure and function as separate chapters. The ICF qualifier percentages are a guide, and the WHO notes that calibrated assessment instruments are needed to apply them. Wanted link: BCSOR:001 BCSO:0785 Disability, Tier 2 (part of: disability comprises impairments, activity limitations and participation restrictions). Wished link: from Rehabilitation BCSO:0159, which cannot be added from this side.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only.
