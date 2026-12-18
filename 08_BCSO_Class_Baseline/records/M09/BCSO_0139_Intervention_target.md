---
id: BCSO:0139
label: Intervention target
module: M09
parent: BCSO:0173
constraints: A03, A16, A53
predicates: P018
links:
  - BCSOR:007 BCSO:0017 | has state variable: the target is characterized by state variables whose change is monitored
  - BCSOR:008 BCSO:0019 | has target: a target variable has a desired range or trajectory
  - BCSOR:010 BCSO:0236 | sensed by: change in the target is read through a declared observation act
  - BCSOR:094 BCSO:0276 | valid at scale: the target is named at a declared organizational scale
---
# BCSO:0139 Intervention target

## 1. Identity
ID BCSO:0139, label Intervention target, module M09 Intervention & Treatment Logic, RC-3.0 parent Role (BCSO:0173).
RC-3.0 definition: "The component, process, mechanism, variable, behavior, or constraint that an intervention is designed to modify."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role rather than a kind: whatever an intervention is designed to modify bears it. The RC-3.0 parent Role (BCSO:0173) states that directly, and the bearer, which may be an entity, a process or a relation, is attached by bears role (BCSOR:110). [authoring judgment]

## 3. Scope and distinctions
An instance is the specific thing an intervention is designed to change: the bleeding splenic artery (component), fibrinolysis (process), hypofibrinogenaemia (variable), circulating red cell mass (resource), a patient's refusal pattern (behaviour), a hospital transfer delay (constraint).
- Regulated variable BCSO:0027: held by an internal controller. An intervention target may be a regulated variable, but also a structure or mechanism.
- Target range BCSO:0019 and Target state BCSO:0018: the desired value of the target, not the target itself. "Fibrinogen" is the target; "above 1.5 g/L" is its target range.
- Indicator BCSO:0099: a measured proxy. Shock index is an indicator; the target is the blood volume deficit or the bleeding. Improving the indicator alone is not modifying the target (P018).
- Mechanism BCSO:0116: a common kind of target, not the only one.

## 4. Necessary conditions
- Named by an intervention as what it is designed to modify. Remove the intervention and nothing bears the role.
- Identifiable independently of the proxy used to monitor it (A03).

## 5. Required attributes
- `target_kind` (component, process, mechanism, variable, behavior, constraint), `entity_or_process_ref`, `state_variables[]`, `desired_change` or target range, `monitoring_observable` with the proxy relation stated, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0173 Role (RC-3.0 parent); the bearer holds the role through bears role (BCSOR:110) and can be an entity, a process or a relation.
- has state variable (BCSOR:007) BCSO:0017 State variable: plasma fibrinogen concentration characterizes the coagulation target.
- has target (BCSOR:008) BCSO:0019 Target range: fibrinogen above 1.5 to 2 g/L.
- sensed by (BCSOR:010) BCSO:0236 Observation act: laboratory or viscoelastic testing reads the change.
- valid at scale (BCSOR:094) BCSO:0276 Scale: a whole-body volume deficit, a single vessel, or a molecular step in fibrinolysis are targets at different scales.
- Incoming: Intervention BCSO:0133 targets it.

## 7. Domain profile bindings
Not warranted: Intervention target is a role, and clinical terminologies code the bearer (a body structure, a substance) rather than the target role itself.

## 8. Physiological exemplar
In haemorrhage, tranexamic acid targets fibrinolysis, a process: as a lysine analogue it blocks plasminogen's lysine binding sites and slows clot breakdown [S1, high]. Fibrinogen concentrate targets plasma fibrinogen, a variable, with a guideline target of about 1.5 to 2 g/L [S2, moderate]. Surgical control targets the bleeding vessel, a component [S2, moderate].

## 9. Failure and pathophysiology
The commonest failure is a proxy taken for the target: raising blood pressure with a vasopressor in uncontrolled bleeding moves the indicator while the volume deficit and bleeding continue. A second is a target at the wrong scale: correcting a laboratory value without restoring whole-body oxygen delivery. [authoring judgment]

## 10. Observables and measurement
The target itself may be unobservable (the bleeding rate); it is read through declared observables with a stated proxy relation: fibrinogen (g/L), lactate (mmol/L), haemoglobin (g/L), imaging [S2, moderate]. The record keeps the proxy relation explicit (A03).

## 11. Temporal behaviour
Targets move: the dominant target in haemorrhage shifts from the bleeding source to coagulopathy and then to organ perfusion as resuscitation proceeds. Each intervention fixes its target at a time. [authoring judgment]

## 12. Clinical reasoning use
Question: what exactly is this action meant to change, and how will we see that change in the target and not only in a proxy? The error from ignoring the class is treating the number instead of the problem. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: Intervention target is the role an intervention points at, so evidence attaches to the intervention and target pair, recorded on the intervention.

## 14. Non-biological realization
In a software incident, the target of a fix may be a component (a faulty library), a process (a retry storm) or a constraint (a rate limit). Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A target τ = (ref, kind, variables X_τ ⊆ X, desired region R_τ, scale s, observation map h: X_τ → Y). An intervention a targets τ if E[X_τ(t_end) | a] differs from E[X_τ(t_end) | no a] in the direction of R_τ, and success is judged on X_τ, with Y used only through h.

## 16. Parameters and ranges
- fibrinogen target in bleeding trauma | Fib_target | about 1.5 to 2 | g/L | [S2, moderate]

## 17. Computational realization
A `Target` node referenced by every intervention, with kind, scale and observation map. RT03 (ontology and profile resolver) resolves the bearer; RT05 (semantic validator) refuses a target expressed only as an indicator with no underlying variable or mechanism; RT09 (assurance kernel) uses the target in evaluating P018 MechanismMatched. [authoring judgment]

## 18. Predicate roles
- P018 MechanismMatched(intervention, hypothesis, Profile): the intervention target is the term that must link to a maintained mechanism or policy relation; "proxy improvement alone is insufficient" is a rule about the target [S3, high]. The release source of P018 names BCSO:0133 and BCSO:0114, not this class; it is bound here because the predicate reads it.

## 19. Executable check
`validate_target(t)` refuses a target with no kind or bearer, refuses one defined only as an indicator without the underlying variable, and refuses a target without a declared scale when the intervention acts across scales.

## 20. Falsifier
If interventions declared to target X changed outcomes only through a variable other than X, with X unchanged, the declared target was wrong.

## 21. Competency questions
- What exactly does this intervention modify, and at what scale?
- Which observable reads the target, and is it the target or a proxy?

## 22. Axiom bindings
- A03 Observation-state separation: the target is distinct from the observable used to read it.
- A16 Intervention rationale: a mechanism-targeted intervention must reference a target.
- A53 Scale binding: the target is declared at a scale.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapter/page not verified; verified 2026-12-18.
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P018.

## 24. Known gaps and limitations
RC-3.0 C030 replaced the disjunctive parent "Entity, process, or relation", which was not a class in the registry, with Role (BCSO:0173) and attaches the bearer by bears role (BCSOR:110), so the is_a link this record could not build is now available. P018's source basis names BCSO:0133 and BCSO:0114 but not this class, although its "proxy improvement" clause is about targets. No relation links a target to the indicator used as its proxy; a "proxy for" relation would help.
Source check 2026-12-18: Rang and Dale's Pharmacology register entry corrected to the current 10th edition (2023), whose first author is Ritter JM, not Rang HP.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
