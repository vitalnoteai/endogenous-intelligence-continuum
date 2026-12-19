---
id: BCSO:0140
label: Intervention rationale
module: M09
parent: Information content entity
constraints: A10, A13, A14, A16, A50
predicates: P018
links:
  - BCSOR:031 BCSO:0109 | has provenance: the rationale records where its evidence and reasoning came from
  - BCSOR:032 BCSO:0104 | has uncertainty: the expected effect is stated with its uncertainty
  - BCSOR:086 BCSO:0264 | depends on assumption: applying trial evidence to this patient rests on a transportability assumption
  - BCSOR:066 BCSO:0213 | has boundary condition: the rationale holds only within declared validity limits
  - BCSOR:055 BCSO:0175 | reviewed by: high-consequence rationales are subject to human review
---
# BCSO:0140 Intervention rationale

## 1. Identity
ID BCSO:0140, label Intervention rationale, module M09 Intervention & Treatment Logic, RC-3.0 parent Information content entity.
RC-3.0 definition: "Explicit justification linking evidence and mechanism to an intervention target and expected effect."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a structured argument, not the evidence and not the mechanism themselves. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance links named evidence and a named mechanism to a named target and expected effect. For tranexamic acid in trauma: mechanism (antifibrinolytic), evidence (CRASH-2), target (fibrinolysis), expected effect (fewer bleeding deaths), boundary (within 3 hours of injury).
- Mechanism hypothesis BCSO:0114: the claim about how the system works. The rationale uses it.
- Evidence set BCSO:0101: the evidence. The rationale cites it.
- Decision record BCSO:0184: records the decision; the rationale is the justification the decision rests on.
- Expected response BCSO:0147: the predicted measurable change. The rationale explains why that change is expected.

## 4. Necessary conditions
- Names evidence and a mechanism (or, for policy-based actions, a policy relation).
- Names the intervention target and expected effect.
- Explicit: an implicit "standard practice" is not a rationale.

## 5. Required attributes
- `intervention_ref`, `target_ref`, `mechanism_hypothesis_ref`, `evidence_refs[]` with grades, `expected_effect` with uncertainty, `boundary_conditions[]`, `transport_assumptions[]`, `author`, `time`, `provenance_ref`, `review_status`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has provenance (BCSOR:031) BCSO:0109 Provenance record: guideline version, trial publication, who assembled the argument.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the absolute reduction in bleeding death is modest and uncertain for an individual.
- depends on assumption (BCSOR:086) BCSO:0264 Transportability assumption: that CRASH-2's population resembles this patient.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: no benefit, and possible harm, beyond 3 hours.
- reviewed by (BCSOR:055) BCSO:0175 Human review: the team leader or reviewer checks the rationale for high-consequence actions.
- Incoming: Intervention BCSO:0133 and its subclasses are justified by it.

## 7. Domain profile bindings
Not warranted: rationale is a neutral argument structure, and clinical terminologies do not code justifications as concepts.

## 8. Physiological exemplar
Tranexamic acid rationale: mechanism, a lysine analogue that inhibits plasminogen activation and so fibrinolysis [S1, high]; evidence, reduced all-cause mortality in bleeding trauma patients (14.5 versus 16.0 percent) [S2, high]; boundary, treatment after 3 hours appeared to increase death due to bleeding in an exploratory analysis [S3, moderate]; expected effect, fewer bleeding deaths, not a visible change in blood pressure.

## 9. Failure and pathophysiology
Rationales fail by citing a mechanism without evidence, evidence without mechanism, evidence from a population that does not transport, or by omitting boundary conditions (giving tranexamic acid at 5 hours on the strength of the overall trial). A rationale whose expected effect is a proxy (raising blood pressure) rather than the target is a mismatch P018 should catch. [authoring judgment]

## 10. Observables and measurement
Not warranted: a rationale is an argument, not a measurable quantity, and its quality is judged by review against evidence and mechanism.

## 11. Temporal behaviour
A rationale is time-stamped and can go stale: new evidence, a changed state (time since injury passing 3 hours) or a revised mechanism hypothesis invalidates it [S3, moderate]. [authoring judgment]

## 12. Clinical reasoning use
Question: why this intervention, for this target, in this patient, now? The error from ignoring the class is habitual treatment that cannot be audited or revisited when the response is not as expected. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: the rationale is where evidence is assembled for an intervention, so evidence claims belong to the intervention it justifies.

## 14. Non-biological realization
An architecture decision record or change justification that names the failure mechanism, the evidence (logs, tests) and the expected effect. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A tuple ρ = (a, τ, m, E, Δy_expected ± σ, B, T) where m is a mechanism hypothesis, E an evidence set, B boundary conditions and T transport assumptions. Validity requires a path a → m → τ → Δy in a declared causal model, E supporting each edge, and the current state inside B.

## 16. Parameters and ranges
Not warranted: a rationale is a structured argument, and its numeric content belongs to the target, dose and response it references.

## 17. Computational realization
A `Rationale` document in RT06 (event-sourced state store), versioned and linked to evidence, mechanism hypothesis, target and expected response. RT09 (assurance kernel) evaluates P018 MechanismMatched from it and refuses consequence-bearing action whose rationale is missing, stale or outside its boundary conditions; RT12 can replay the decision with the rationale as it stood. [authoring judgment]

## 18. Predicate roles
- P018 MechanismMatched(intervention, hypothesis, Profile): the rationale supplies the explicit link between intervention target and maintained mechanism hypothesis that P018 tests [S4, high]. P018's release source names BCSO:0133 and BCSO:0114, not this class; it is bound here because the predicate reads it.
- P006 EvidenceSufficient evaluates the evidence the rationale cites [S4, high].

## 19. Executable check
`validate_rationale(r)` refuses a rationale with no evidence, no mechanism or policy relation, no target or no expected effect; refuses one whose expected effect is stated only as a proxy indicator; and refuses one used outside its declared boundary conditions.

## 20. Falsifier
If interventions with complete rationales were no more often matched to the correct mechanism, or no more often revisited correctly after nonresponse, than interventions without them, the structure would not be adding value.

## 21. Competency questions
- Which evidence and which mechanism justify this intervention for this target?
- Under what conditions does the justification stop holding?
- Does the evidence transport to this patient?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the rationale names both, separately.
- A13 Provenance requirement: high-consequence rationales carry reconstructable provenance.
- A14 Causal-claim burden: the expected effect is a causal claim tied to a model.
- A16 Intervention rationale: required for mechanism-targeted interventions.
- A50 Transportability burden: applying evidence from a trial population to this patient declares the transport assumption.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapter/page not verified; verified 2026-12-18.
- S2: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.
- S3: CRASH-2 collaborators, 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients: an exploratory analysis of the CRASH-2 randomised controlled trial, Lancet 377(9771):1096 to 1101.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006 and P018.

## 24. Known gaps and limitations
Finding for the RC-2.2 core, carried into RC-3.0: no BCSOR relation links a rationale to the evidence set it cites or the mechanism hypothesis it uses; BCSOR:029 evidence for runs from evidence to proposition, and BCSOR:040 justified by runs from the intervention. Relations such as "cites evidence" and "uses mechanism" would let the graph carry the definition's own content. P018 does not name this class in its source basis.
Source check 2026-12-18: Rang and Dale's Pharmacology register entry corrected to the current 10th edition (2023), whose first author is Ritter JM, not Rang HP.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
