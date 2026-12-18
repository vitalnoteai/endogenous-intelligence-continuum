---
id: BCSO:0270
label: Harm
module: M17
parent: Outcome assessment
constraints: A21, A36, A46, A49
predicates: none
links:
  - BCSOR:090 BCSO:0268 | has loss: a harm is weighted on a declared loss scale
  - BCSOR:085 BCSO:0261 | has estimand: a harm against a counterfactual comparator estimates a causal effect
  - BCSOR:032 BCSO:0104 | has uncertainty: rare harms are estimated from few events
  - BCSOR:030 BCSO:0140 | evidence against: an assessed harm weakens the rationale for the intervention
  - BCSOR:069 BCSO:0232 | ends at: a harm is assessed at a declared outcome horizon
---
# BCSO:0270 Harm

## 1. Identity
ID BCSO:0270, label Harm, module M17 Decision, Objective & Value Semantics, RC-3.0 parent Outcome assessment.
RC-3.0 definition: "An assessment of adverse consequence relative to a comparator, baseline, or safety objective under a declared value model."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: an assessment that judges a consequence adverse against a reference under a value model. It is not the adverse event itself. Parent Outcome assessment fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the adverse consequence, the comparator (another option, a baseline, or a safety objective), the value model, magnitude and uncertainty, and horizon. "Tranexamic acid started more than 3 hours after injury increased death from bleeding against placebo" is one.
- Adverse effect BCSO:0149: the realized adverse outcome attributed to an intervention. Harm is the assessment of it against a reference (A46).
- Complication BCSO:0170: a realized secondary adverse outcome. Same distinction: realization versus assessment.
- Hazard BCSO:0288: a potential source of harm. A hazard exists before anything has happened; a harm is assessed for a consequence realized or expected.
- Benefit BCSO:0269: the mirror assessment. Both are assessed concurrently for the same option (A21).
- Loss BCSO:0268: the weight given to a harm in a decision; the harm is what is being weighted.

## 4. Necessary conditions
- A named adverse consequence.
- A comparator, baseline or safety objective. Without a reference, "adverse" cannot be judged (a transfusion reaction is adverse relative to no transfusion, not relative to death from exsanguination).
- A declared value model.

## 5. Required attributes
- `consequence_ref`, `comparator_ref`, `value_model_ref`, `magnitude` with unit and contrast type, `severity`, `reversibility` (A36), `uncertainty`, `population_or_system`, `horizon`, `evidence_ref`, `time`.

## 6. Connections
- is_a Outcome assessment (release parent, M02).
- has loss (BCSOR:090) BCSO:0268 Loss: the weight a decision gives to transfusion-associated circulatory overload or to a late-tranexamic-acid death.
- has estimand (BCSOR:085) BCSO:0261 Causal effect: the risk difference in death from bleeding with tranexamic acid started after 3 hours, against placebo.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: rare transfusion reactions are estimated from haemovigilance reports with under-reporting.
- evidence against (BCSOR:030) BCSO:0140 Intervention rationale: late harm weakens the case for starting tranexamic acid after 3 hours.
- ends at (BCSOR:069) BCSO:0232 Outcome horizon: some harms (thrombosis, infection) appear only on longer horizons.

## 7. Domain profile bindings
Not warranted: harm as a valued assessment has no clean terminology code; adverse event codes describe realized events under Adverse effect BCSO:0149.

## 8. Physiological exemplar
In an exploratory analysis of CRASH-2, tranexamic acid given more than 3 hours after injury was associated with an increase in death due to bleeding against placebo, while earlier treatment reduced it [S1, moderate]. Transfusion carries its own harms against no transfusion: transfusion-associated circulatory overload and transfusion-related acute lung injury [S2, high], as well as haemolytic reactions and transfusion-transmitted infection [authoring judgment]. Crystalloid given to restore a normal pressure in uncontrolled haemorrhage dilutes clotting factors and can increase bleeding [S3, high].

## 9. Failure and pathophysiology
Reasoning about harm fails when harms are not looked for because the intervention seems beneficial (A21), when rare harms are dismissed because a trial was too small to see them, when a harm is assessed against the wrong comparator, and when irreversible harms are weighted like reversible ones (A36) [S2, high] [authoring judgment].

## 10. Observables and measurement
Harm is assessed from adverse event observations (event counts, rates per unit transfused, time to onset) in the compared groups, with contrast measures such as absolute risk increase and number needed to harm [S4, high]. Rare harms are measured by haemovigilance and observational data rather than trials [S2, high].

## 11. Temporal behaviour
Harms have their own onset windows: transfusion-related acute lung injury during or within 6 hours of transfusion and circulatory overload up to 12 hours [S2, high]; haemolytic reactions can begin within minutes, thrombosis develops over days and infection later [authoring judgment]. The assessment horizon must cover the slowest relevant harm or say that it does not. [authoring judgment]

## 12. Clinical reasoning use
Question: what can this option make worse, against what, and can it be undone? The error from ignoring the class is choosing on benefit alone, or continuing an intervention past the window in which its benefit outweighs its harm. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Tranexamic acid started more than 3 hours after injury is not recommended because of a possible increase in bleeding deaths [Evidence: guideline] [S3, high], based on exploratory RCT subgroup data [Evidence: RCT] [S1, moderate].
- Restricting crystalloid volume in bleeding trauma limits dilutional coagulopathy [Evidence: guideline] [S3, high].

## 14. Non-biological realization
A degradation in latency or error rate caused by a software release, assessed against the previous version under a reliability objective. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
H = g(Y^a, Y^c; V), where Y^a and Y^c are outcome distributions under the option and the comparator or safety objective, V a value model that marks consequences adverse, and g a contrast (absolute risk increase, ratio, or expected loss difference). With a counterfactual comparator, H estimates a causal effect for a declared population and horizon [S4, high]. A reversibility weight may scale H (A36). [authoring judgment]

## 16. Parameters and ranges
- latest start of tranexamic acid beyond which it is not recommended | t_TXA_max | 3 | h | [S3, high]
- onset window for transfusion-related acute lung injury after transfusion | t_TRALI | within 6 | h | [S2, high]

## 17. Computational realization
A `Harm` assessment object linked to an option, a comparator, a value model and evidence, with severity and reversibility. RT05 reads it beside the matching benefit; RT09 treats a harm that crosses a safety invariant as a block, not as a weight (A32); RT11 opens a monitoring obligation for each expected harm within its onset window. An unknown harm is UNKNOWN, not zero (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names harm in its source basis or takes it directly as an argument.

## 19. Executable check
`validate_harm(h)` confirms consequence, comparator, value model, magnitude with unit, reversibility, uncertainty and horizon. It refuses a harm with no comparator, refuses to record "no harm" when harm was not assessed (that is UNKNOWN), and refuses a horizon shorter than the declared onset window of the harm without a flag.

## 20. Falsifier
If assessing harm concurrently with benefit, against a declared comparator and horizon, did not change any decision compared with assessing benefit alone, the separate harm assessment would add nothing for that decision class.

## 21. Competency questions
- Harm against which comparator, under which value model, over what horizon?
- Is the harm reversible, and does the evidence threshold reflect that?
- Which harms are expected but not yet assessed, and when will they show?

## 22. Axiom bindings
- A21 Adverse response monitoring: harm is monitored concurrently with benefit.
- A36 Reversibility awareness: irreversible harms raise evidence and authority thresholds.
- A46 Outcome realization distinction: the assessment of harm is separate from the realized adverse outcome.
- A49 Estimand declaration: a causal harm claim names estimand, population, contrast, outcome, horizon and uncertainty.

## 23. Source register
- S1: CRASH-2 collaborators (Roberts I et al.), 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients: an exploratory analysis of the CRASH-2 randomised controlled trial, Lancet 377(9771):1096 to 1101.
- S2: Serious Hazards of Transfusion (SHOT) Steering Group, Annual SHOT Report 2019, United Kingdom haemovigilance scheme, chapter 17 Pulmonary complications (Malhotra P et al.), definitions of TRALI (during or within 6 hours of transfusion) and TACO (during or up to 12 hours) (page not verified); verified 2026-12-18.
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S4: Hernán MA and Robins JM, Causal Inference: What If, 2020, Chapman and Hall/CRC, Boca Raton (chapter/page not verified); bibliographic details not web-verified on 2026-12-18 (search budget exhausted); flagged for a later check.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): as with Benefit BCSO:0269, there is no "assesses" relation from a harm to the adverse effect or complication it assesses, so that tie is an attribute. BCSOR:048 has adverse effect runs from intervention to outcome, not from assessment. The definition names a "safety objective" as one possible reference, which overlaps Safety invariant BCSO:0181; a harm that crosses an invariant should block, not be traded, and the RC-2.2 core, carried into RC-3.0 does not say so for this class. Haemovigilance definitions and time windows differ between schemes.
Source check 2026-12-18: S2 was an unspecified SHOT report year; it is now the Annual SHOT Report 2019, chapter 17, which supports the TACO and TRALI claims and windows only, so haemolytic reaction, infection and thrombosis claims were re-marked as authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
