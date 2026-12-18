---
id: BCSO:0402
label: Dosing regimen
module: M09
parent: BCSO:0193
constraints: A16, A19, A34, A42
predicates: none
links:
  - BCSOR:103 BCSO:0574 | is about: a regimen is about one administered agent in one formulation
  - BCSOR:001 BCSO:0141 | has part: the dose or intensity (amount, rate) is a part of the regimen
  - BCSOR:001 BCSO:0142 | has part: the intervention duration is a part of the regimen
  - BCSOR:001 BCSO:0409 | has part: a titrated regimen contains its titration rule
  - BCSOR:008 BCSO:0581 | has target: the regimen is designed to reach and hold a declared exposure target
  - BCSOR:018 BCSO:0152 | constrained by: every dose the regimen can produce lies within the therapeutic window
---
# BCSO:0402 Dosing regimen

## 1. Identity
ID BCSO:0402, label Dosing regimen, module M09 Intervention & Treatment Logic, release parent BCSO:0193 Care plan.
Release definition (RC-3.0 draft, Tier 1): "Specification combining agent, formulation, route, dose, interval, duration and any loading or titration structure for an intervention."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a full schedule of an input to the system. Parent Care plan fits loosely: a regimen is the dosing part of a care plan, but it also exists in labels and protocols outside any patient's plan (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance specifies all seven items: noradrenaline bitartrate, 4 mg in 1000 mL 5% dextrose (4 micrograms/mL), IV continuous infusion, start 8 to 12 micrograms/min, titrated to MAP 65 mmHg, until vasopressor no longer needed [S2, moderate] [S3, high].
- Dose or intensity BCSO:0141: one quantity. The regimen combines dose with agent, formulation, route, interval, duration and structure.
- Titration rule BCSO:0409: the feedback law inside a titrated regimen; a part of it.
- Order BCSO:0194: the authorized instruction to deliver a regimen to a patient; the regimen is the content.
- Monitoring plan BCSO:0406: what is watched while the regimen runs.
- Administration event BCSO:0575: one delivery; a regimen generates many.

## 4. Necessary conditions
- An agent and formulation.
- A route.
- A dose (amount or rate) with unit, and an interval or continuous-infusion statement.
- A duration or an end condition. A regimen without one is open-ended and must say so.

## 5. Required attributes
- `agent_ref`, `formulation` and concentration, `route`, `dose` (value, quantity kind, unit, basis per kg or fixed), `interval` or `infusion: continuous`, `duration` or `end_condition`, `loading` structure if any, `titration_rule_ref` if titrated, `exposure_target_ref`, `version` and source.

## 6. Connections
- is_a Care plan BCSO:0193 (release parent, M12).
- is about (BCSOR:103) BCSO:0574 Administered agent: noradrenaline bitartrate.
- has part (BCSOR:001) BCSO:0141 Dose or intensity: 8 to 12 micrograms/min starting rate.
- has part (BCSOR:001) BCSO:0142 Intervention duration: until shock resolves.
- has part (BCSOR:001) BCSO:0409 Titration rule: adjust to MAP 65 mmHg.
- has target (BCSOR:008) BCSO:0581 Exposure target: for most drugs an exposure range; for noradrenaline the target is in effect a response (MAP), see field 24.
- constrained by (BCSOR:018) BCSO:0152 Therapeutic window.
- Incoming: Adherence BCSO:0400 and Implementation failure BCSO:0437 are measured against it.

## 7. Domain profile bindings
In a medication profile, the agent and formulation can be bound to RxNorm or dm+d codes and the regimen structure to the HL7 FHIR Dosage datatype [authoring judgment]. Those codes belong to the profile, not the neutral class.

## 8. Physiological exemplar
Noradrenaline for septic shock: the Surviving Sepsis Campaign recommends noradrenaline as first-line vasopressor, an initial MAP target of 65 mmHg, starting peripherally rather than delaying until central access is available, and adding vasopressin rather than escalating noradrenaline when the dose reaches 0.25 to 0.5 micrograms/kg/min [S3, high]. The label gives an adult starting rate of 8 to 12 micrograms/min and an average maintenance of 2 to 4 micrograms/min, from a 4 micrograms/mL dilution [S2, moderate].

## 9. Failure and pathophysiology
Regimen failures: missing element (no unit, no route), concentration ambiguity between institutions (4, 16 or 32 micrograms/mL) leading to ten-fold errors, weight-based and fixed-rate doses confused (micrograms/min versus micrograms/kg/min), and a regimen whose structure cannot reach its target in time (no loading dose for a long half-life drug) [S4, high] [authoring judgment].

## 10. Observables and measurement
The regimen itself is read from the order or protocol. Whether it was followed is read from pump logs and administration records (Intervention fidelity BCSO:0405); whether it reached its target from exposure or response measurement [authoring judgment].

## 11. Temporal behaviour
A regimen has a start, an interval structure, an optional loading phase and an end condition. Time to steady state is set by elimination half-life: about 4 to 5 half-lives, which for noradrenaline (half-life about 2.4 minutes) is roughly 10 to 15 minutes [S4, high] [S5, moderate].

## 12. Clinical reasoning use
Question: what exactly is being given, by what route, how much, how often, for how long, and against which target? Ignoring the class leaves nonresponse uninterpretable and makes PK prediction impossible [authoring judgment].

## 13. Intervention and pharmacological evidence
Noradrenaline first line, MAP target 65 mmHg, peripheral start acceptable, vasopressin added at 0.25 to 0.5 micrograms/kg/min noradrenaline [Evidence: guideline] [S3, high]. A higher MAP target (80 to 85 mmHg) did not reduce 28-day mortality compared with 65 to 70 mmHg in septic shock [Evidence: RCT] [S6, high].

## 14. Non-biological realization
A full input policy schedule: a backup job's agent (tool), configuration, channel, batch size, interval, retention period and a ramp-up rule. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
R = (a, f, r, d, τ, T, L, g): agent a, formulation f, route r, dose d (quantity value), interval τ or continuous rate, duration or end condition T, loading structure L, titration rule g. The input function is u(t) = L(t) + Σ_k d δ(t − kτ) for intermittent dosing, or u(t) = g(y(t)) for titrated infusion, on [t_0, T] [S4, high].

## 16. Parameters and ranges
- noradrenaline label adult starting infusion rate | r_0 | 8 to 12 | micrograms/min | [S2, moderate]
- noradrenaline label average maintenance rate | r_maint | 2 to 4 | micrograms/min | [S2, moderate]
- noradrenaline label dilution | c_inf | 4 | micrograms/mL | [S2, moderate]
- noradrenaline dose at which adding vasopressin is suggested | r_add | 0.25 to 0.5 | micrograms/kg/min | [S3, high]
- initial MAP target, septic shock | MAP_target | 65 | mmHg | [S3, high]

## 17. Computational realization
A typed `DosingRegimen` object, versioned, referenced by orders. RT04 (type and unit checker) refuses missing units, mixed micrograms/min and micrograms/kg/min without weight, and incompatible concentration arithmetic (A42, A43 via BCSO:0141); RT05 (semantic validator) refuses a regimen with any of the seven elements missing or a titrated regimen without a titration rule; RT08 (planner) instantiates it into administration events; RT11 (monitor) compares delivered events against it. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names the dosing regimen; P007 ActionAdmissible evaluates the intervention it specifies, and the regimen enters only as content of that action.

## 19. Executable check
`validate_regimen(r)` refuses a regimen missing agent, formulation, route, dose with unit, interval or continuous statement, or end condition; refuses a weight-based dose without a weight; refuses a titrated regimen without a titration rule and target; and refuses a dose range extending outside the therapeutic window.

## 20. Falsifier
If two regimens identical in all seven declared elements produced systematically different exposure in comparable patients for reasons outside the regimen (for example concentration not captured), the element list would be incomplete.

## 21. Competency questions
- What agent, route, dose, interval and duration are being given?
- Does the regimen include a loading or titration structure, and against what target?
- Did delivered administrations follow the regimen?

## 22. Axiom bindings
- A16 Intervention rationale: a regimen carries a target that its expected response and monitoring can be checked against.
- A19 Sequence semantics: loading then maintenance is represented as structure, not narrative.
- A34 Semantic determinacy: all elements typed for deterministic validation.
- A42 Measurement determinacy: doses and concentrations carry quantity kind and unit.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0402.
- S2: Levophed (norepinephrine bitartrate) injection, US prescribing information, DailyMed (US National Library of Medicine); label version and section to confirm.
- S3: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapter on pharmacokinetics; edition and page to confirm.
- S5: Smith MD and Maani CV, Norepinephrine, StatPearls, NCBI Bookshelf NBK537259, Treasure Island (FL): StatPearls Publishing; update year to confirm (half-life about 2.4 minutes).
- S6: Asfar P, Meziani F, Hamel JF et al., 2014, High versus low blood-pressure target in patients with septic shock, New England Journal of Medicine 370(17):1583 to 1593.

## 24. Known gaps and limitations
Release finding: parent Care plan (a patient-level plan) does not fit generic regimens in labels and protocols; Intervention protocol BCSO:0418 (Tier 2) or a plan specification would be a better parent for the generic form, with Care plan for the patient instance. The why_needed draft [S1, high] calls the regimen the unit of prescribing and of PK prediction, which the record supports. Wanted links (Tier 2): BCSOR:123 administered by route BCSO:0587 Administration route; BCSOR:001 has part BCSO:0420 Loading dose and BCSO:0421 Maintenance dose. For vasopressors the "exposure target" is really a response target (MAP); BCSOR:008 to Exposure target BCSO:0581 is kept for the general case and the MAP target is carried by the titration rule. The noradrenaline weight-based range used in practice (roughly 0.01 to 1 micrograms/kg/min) is not sourced here and was left out of field 16.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
