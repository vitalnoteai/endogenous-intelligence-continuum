---
id: BCSO:0419
label: Invasiveness
module: M09
parent: Quality
constraints: A34, A38
predicates: none
links:
  - BCSOR:117 BCSO:0133 | quality of: invasiveness inheres in an intervention, as the degree to which it breaches the system's boundary or structure
  - BCSOR:025 BCSO:0170 | invasiveness contributes to complication risk (infection, bleeding, injury to structures crossed)
  - BCSOR:080 BCSO:0243 | invasiveness is expressed on an ordinal measurement scale declared by the profile
---
# BCSO:0419 Invasiveness

## 1. Identity
ID BCSO:0419, label Invasiveness, module M09 Intervention & Treatment Logic, release parent Quality.
Release definition (RC-3.0 draft, Tier 2): "Degree to which an intervention breaches the system boundary or structural integrity to reach its target."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of an intervention, graded on an ordinal scale. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance assigns a grade to an intervention on a declared scale with the basis: non-invasive blood pressure cuff (no breach), peripheral venous cannula (skin and a superficial vein), central venous catheter (skin and a central vein), arterial cannula (an artery), laparotomy (body cavity), each graded higher [authoring judgment]. The Surviving Sepsis Campaign suggests starting vasopressors through a peripheral line rather than delaying until central access, and invasive arterial pressure monitoring as soon as practical where resources allow, choices that trade invasiveness against speed and accuracy [S2, high].
- Reversibility BCSO:0424: whether effects can be undone. Invasive procedures are often irreversible but not always (a cannula is removed); a non-invasive drug effect can be irreversible.
- Structural intervention BCSO:0425: changes structure as its purpose; invasiveness is the breach made on the way, which a structural intervention often but not always has (an endovascular coil is minimally invasive).
- Risk BCSO:0129 and Complication BCSO:0170: invasiveness predicts them but is not either.
- Treatment burden BCSO:0498: the patient's total load of care; invasiveness is one contributor.

## 4. Necessary conditions
- An intervention with a route or access to its target.
- A declared system boundary or structure that the route may breach.
- A grade on a declared scale.

## 5. Required attributes
- `intervention_ref`, `grade` on `scale_ref`, `structures_breached[]` (skin, vessel, cavity, organ), `access_route`, `duration_of_breach` (devices left in place), `basis`.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0133 Intervention.
- contributes to (BCSOR:025) BCSO:0170 Complication: line infection, pneumothorax, bleeding.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: an ordinal grade.

## 7. Domain profile bindings
Not warranted: no standard terminology grades invasiveness as such; procedure codes describe approach (open, percutaneous, endoscopic), which a surgical profile may map to grades.

## 8. Physiological exemplar
Haemorrhage control after blunt trauma offers a ladder of invasiveness for the same target (stopping splenic or hepatic bleeding): observation with monitoring, angiographic embolization (percutaneous arterial access), and laparotomy with splenectomy or packing (open cavity) [S3, moderate]. Selection weighs invasiveness against haemodynamic stability: the unstable patient goes to the more invasive, faster definitive option [S3, moderate].

## 9. Failure and pathophysiology
Failures: choosing a more invasive option when a less invasive one would reach the target (complications without benefit); choosing a less invasive one that cannot reach the target in time (delayed haemorrhage control); leaving invasive devices in after need ends (line infections) [S2, high] [authoring judgment].

## 10. Observables and measurement
Grade from procedure type and approach; structures breached; device-days for indwelling devices [authoring judgment]. No validated universal scale exists; profiles declare their own ordinal scales.

## 11. Temporal behaviour
Invasiveness is fixed at the procedure for one-off breaches and accrues with time for indwelling devices, whose complication risk rises with duration [authoring judgment].

## 12. Clinical reasoning use
Question: of the options that can reach the target in time, which breaches the least? Ignoring the class removes the least-invasive-first ordering from option selection; the why_needed draft (least-invasive-first selection; predicts complication risk) holds [S1, high].

## 13. Intervention and pharmacological evidence
Peripheral vasopressor start over delay for central access; arterial line as soon as practical [Evidence: guideline] [S2, high]. Non-operative and angiographic management of solid-organ injury in haemodynamically stable patients [Evidence: expert consensus] [S3, moderate].

## 14. Non-biological realization
The privilege or intrusion level of an agent action: read-only query, write to user data, configuration change, kernel or weight edit, each breaching deeper into the system and graded higher. The release note gives read versus write versus core edit [S1, high]. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
An ordinal map ι: interventions → {0, 1, ..., K} on a declared scale, with ι(a) ≤ ι(b) when the structures breached by a are a subset of those breached by b. Selection: argmin ι(a) over options a with P(reach target within t_max | a) ≥ p* [authoring judgment].

## 16. Parameters and ranges
- invasiveness grade | iota | profile-declared ordinal 0 to K | ordinal grade | [authoring judgment]
- initial MAP target guiding peripheral vasopressor start | MAP_target | 65 | mmHg | [S2, high]

## 17. Computational realization
An ordinal attribute on intervention options. RT08 (planner) orders feasible options by invasiveness after filtering for ability to reach the target in time; RT09 (assurance kernel) requires higher authority for options above a profile threshold; RT11 (monitor) tracks device-days for indwelling devices and prompts removal reviews. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names invasiveness; it enters P007 ActionAdmissible only through the safety and authority terms a profile ties to high grades.

## 19. Executable check
`rank_options(options)` refuses an invasiveness grade without a declared scale and breached structures; refuses to rank an option that cannot reach the target in time above one that can, on invasiveness alone; and refuses an indwelling device record without a review date.

## 20. Falsifier
If, across comparable patients, complication rates did not rise with the profile's invasiveness grade, the grade would not measure what the record says it measures.

## 21. Competency questions
- How invasive is each option that can reach this target in time?
- Which structures does the chosen option breach, and for how long?
- Is a less invasive option adequate?

## 22. Axiom bindings
- A34 Semantic determinacy: the scale and its grades are declared so ordering is deterministic.
- A38 Goal plurality: invasiveness is traded explicitly against speed, certainty and effect.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0419.
- S2: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, abdominal and pelvic trauma chapter; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: invasiveness is defined against the system boundary BCSO:0004, but no relation reads "measured against / reference for" from a quality to the boundary that defines it; BCSOR:113 defined against has a resource domain. The ordinal ladder in field 3 is authoring judgment; no validated cross-procedure scale was found. Wanted link: none outside scope.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
