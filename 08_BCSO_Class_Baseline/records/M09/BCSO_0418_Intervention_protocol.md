---
id: BCSO:0418
label: Intervention protocol
module: M09
parent: Plan specification
constraints: A17, A19, A35
predicates: none
links:
  - BCSOR:001 BCSO:0402 | has part: a protocol contains the generic dosing regimens it prescribes
  - BCSOR:001 BCSO:0406 | has part: a protocol contains the monitoring plan that runs with its interventions
  - BCSOR:001 BCSO:0143 | has part: a protocol contains the sequence in which its interventions are given
  - BCSOR:001 BCSO:0154 | has part: a protocol's decision points include escalation criteria
  - BCSOR:103 BCSO:0384 | is about: a protocol applies to the class of cases a case definition picks out
  - BCSOR:101 BCSO:0822 | derived from: a local protocol operationalizes one or more guidelines
  - BCSOR:126 BCSO:0114 | counteracts: a protocol is matched to the mechanism its case definition presumes (hypoperfusion in sepsis, coagulopathy in massive haemorrhage)
---
# BCSO:0418 Intervention protocol

## 1. Identity
ID BCSO:0418, label Intervention protocol, module M09 Intervention & Treatment Logic, release parent Plan specification.
Release definition (RC-3.0 draft, Tier 2): "A reusable plan specification prescribing interventions, dosing, sequence, monitoring and decision points for a defined class of cases."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a generic plan specification, instantiated per case. Parent Plan specification fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the case class, the interventions with regimens, the sequence, the monitoring and the decision points. The Surviving Sepsis Campaign Hour-1 bundle (measure lactate, take blood cultures before antibiotics, give broad-spectrum antibiotics, give 30 mL/kg crystalloid for hypotension or lactate of 4 mmol/L or more, start vasopressors if hypotensive during or after fluid to keep MAP at or above 65 mmHg) is a protocol skeleton [S2, high]. A massive transfusion protocol releasing plasma, platelets and red cells in fixed ratios is another; PROPPR compared 1:1:1 with 1:1:2 [S3, high].
- Care plan BCSO:0193: case-specific. A protocol is reusable across a class of cases and is instantiated into a care plan.
- Guideline BCSO:0822: recommendations with evidence grades; a protocol operationalizes them into executable steps for a setting.
- Policy BCSO:0179: normative (what must or must not be done); a protocol is procedural (how). The release why_needed draft states this split [S1, high].
- Dosing regimen BCSO:0402: one part of a protocol.
- Study protocol BCSO:0840: a research plan; an intervention protocol is for care.

## 4. Necessary conditions
- A case definition (entry criteria) for the class of cases.
- Interventions with regimens.
- A sequence or dependency structure.
- Monitoring and decision points (escalation, stopping, exit).

## 5. Required attributes
- `case_definition_ref`, `entry_criteria`, `exclusions`, `interventions[]` with `regimen_ref`, `sequence`, `monitoring_plan_ref`, `decision_points[]` (escalation criteria, stopping rules), `exit_criteria`, `source_guideline_ref`, `version`, `owner`, `review_date`.

## 6. Connections
- is_a Plan specification (release parent, upper level).
- has part (BCSOR:001) BCSO:0402 Dosing regimen: noradrenaline to MAP 65 mmHg.
- has part (BCSOR:001) BCSO:0406 Monitoring plan.
- has part (BCSOR:001) BCSO:0143 Intervention sequence: cultures before antibiotics.
- has part (BCSOR:001) BCSO:0154 Escalation criterion: add vasopressin at 0.25 to 0.5 micrograms/kg/min noradrenaline.
- is about (BCSOR:103) BCSO:0384 Case definition: sepsis with hypotension or raised lactate.
- derived from (BCSOR:101) BCSO:0822 Guideline: Surviving Sepsis Campaign 2021.
- counteracts (BCSOR:126) BCSO:0114 Mechanism hypothesis: the protocol presumes a mechanism for its case class, which a case must still be checked against.

## 7. Domain profile bindings
In a computable guideline profile, a protocol maps to an HL7 FHIR PlanDefinition with ActivityDefinitions for its steps [authoring judgment]; the neutral class carries no code.

## 8. Physiological exemplar
Septic shock: the Hour-1 bundle starts the protocol [S2, high]; the 2021 guideline adds noradrenaline as first-line vasopressor, MAP 65 mmHg, vasopressin at 0.25 to 0.5 micrograms/kg/min noradrenaline, and corticosteroids for ongoing vasopressor need [S4, high]. Massive haemorrhage: in PROPPR, 1:1:1 did not significantly lower 24-hour or 30-day mortality versus 1:1:2, but more patients achieved haemostasis and fewer died of exsanguination by 24 hours [S3, high].

## 9. Failure and pathophysiology
Failures: applying a protocol to a patient outside its case definition (a fluid bolus protocol in cardiogenic shock); following a protocol past the point where the case diverges (A20 nonresponse should exit to reassessment); version drift between sites; and protocols with no exit criteria [authoring judgment]. A bundle completion rate is a process measure and does not show the mechanism was matched in a given patient (A05) [authoring judgment].

## 10. Observables and measurement
Compliance with each element (time to antibiotics, lactate measured), protocol version applied, entry and exit times, deviations with reasons [S2, high] [authoring judgment].

## 11. Temporal behaviour
A protocol has its own clock (Hour-1 bundle, timed transfusion packs) and a review cycle for its content (versions). Each instantiation runs from entry to exit [S2, high].

## 12. Clinical reasoning use
Question: does this patient belong to the protocol's case class, which step is due, and has the case diverged so that the protocol should be exited? Ignoring the class merges reusable protocols with patient plans, so version, deviation and fit cannot be checked [authoring judgment].

## 13. Intervention and pharmacological evidence
Sepsis Hour-1 bundle [Evidence: guideline] [S2, high]. Balanced 1:1:1 transfusion protocol in massive haemorrhage [Evidence: RCT] [S3, high]. Vasopressor and corticosteroid steps in septic shock [Evidence: guideline] [S4, high].

## 14. Non-biological realization
An incident runbook or playbook: entry criteria (alert type), steps, checks, decision points and exit, instantiated per incident and versioned. The release note names the runbook [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A typed graph P = (E, N, A, D, X): entry predicate E over case state, nodes N (interventions with regimens), arcs A (sequence and dependencies), decision nodes D (guards over monitored variables), exit predicate X. Instantiation maps P and a case state to a care plan; a run is a path through the graph whose guards are evaluated on observed state [authoring judgment].

## 16. Parameters and ranges
- crystalloid volume in the Hour-1 bundle for hypotension or raised lactate | V_cryst | 30 | mL/kg | [S2, high]
- lactate threshold for fluid in the Hour-1 bundle | lactate_thresh | 4 | mmol/L | [S2, high]
- MAP target for vasopressors in the bundle | MAP_target | 65 | mmHg | [S2, high]
- plasma:platelet:red cell ratio in the PROPPR intervention arm | ratio_MTP | ratio 1:1:1 | units:units:units | [S3, high]

## 17. Computational realization
A versioned `InterventionProtocol` (plan definition) in RT03 (ontology and profile resolver); RT08 (planner) instantiates it into a case's care plan when entry criteria hold; RT11 (monitor) evaluates decision nodes; RT05 (semantic validator) refuses instantiation when entry criteria are not met or exclusions apply; RT12 (provenance and replay) records the protocol version used (A35). [authoring judgment]

## 18. Predicate roles
No predicate names this class, so none is bound. Protocol steps become actions checked by P007 ActionAdmissible; the protocol's presumed mechanism must still pass P018 MechanismMatched for the individual case; nonresponse inside the protocol triggers P017 ReassessmentRequired.

## 19. Executable check
`instantiate(protocol, case)` refuses when entry criteria are unmet or an exclusion applies; refuses a protocol without exit criteria or without a version; and refuses to continue past a decision node whose guard reports nonresponse without routing to reassessment.

## 20. Falsifier
If instantiations of a protocol in cases meeting its case definition produced no different process or outcome from cases outside it, the case definition, not the protocol content, would be shown not to pick out the class the protocol is for.

## 21. Competency questions
- Does this case meet the protocol's entry criteria and no exclusion?
- Which step and decision point are due now, under which version?
- Has the case diverged so that the protocol should be exited?

## 22. Axiom bindings
- A17 Precondition enforcement: entry criteria and step preconditions are checked before execution.
- A19 Sequence semantics: the protocol's order is represented as dependencies.
- A35 Version provenance: the protocol version used in a case is identifiable.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0418.
- S2: Levy MM, Evans LE and Rhodes A, 2018, The Surviving Sepsis Campaign Bundle: 2018 update, Critical Care Medicine 46(6):997 to 1000.
- S3: Holcomb JB, Tilley BC, Baraniuk S et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5):471 to 482.
- S4: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: Dosing regimen BCSO:0402 has parent Care plan, which is case-specific, yet protocols contain generic regimens; BCSO:0402 field 24 already proposes this class as the better parent for generic regimens. The BCSOR:126 link from a protocol is weaker than from an intervention: the protocol presumes a mechanism for its case class, and the match must be re-checked per case. The 1:1:1 ratio row is written as a form row ("ratio 1:1:1") so a case test does not read it as the number 1. The Hour-1 bundle has been criticized for its timing basis; that debate is not represented.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
