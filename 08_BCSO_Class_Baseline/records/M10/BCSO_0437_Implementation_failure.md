---
id: BCSO:0437
label: Implementation failure
module: M10
parent: Process
constraints: A03, A05, A20, A26
predicates: P017
links:
  - BCSOR:102 BCSO:0405 | indicated by: implementation failure is indicated by intervention fidelity below the profile threshold on a material dimension
  - BCSOR:107 BCSO:0402 | violates: the delivered intervention fails to meet its dosing regimen in dose, timing, route or duration
  - BCSOR:111 BCSO:0579 | inhibits: the failure impedes the exposure the intervention was meant to produce
  - BCSOR:105 BCSO:0456 | triggers: implementation failure triggers reassessment, under P017
  - BCSOR:060 BCSO:0182 | recorded in: the failure and its cause are recorded in the audit trail
---
# BCSO:0437 Implementation failure

## 1. Identity
ID BCSO:0437, label Implementation failure, module M10 Response, Recovery & Prevention, release parent Process (upper level).
Release definition (RC-3.0 draft, Tier 1): "Failure to deliver an intervention at the specified dose, timing, route or duration, so that its response cannot be assessed."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: a delivery that departs from its specification. Parent Process fits, though the class is defined by a counterfactual gap (what should have been delivered) and its epistemic consequence (response not assessable), see field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the intervention, the specification, the failed dimension and the consequence for assessment: noradrenaline ordered at 0.15 micrograms/kg/min but the syringe was programmed in micrograms/min, delivering about a tenth of the dose for 40 minutes; antibiotics for septic shock started 4 hours after recognition instead of within 1 hour; a peripheral line infiltrated so the drug went into tissue.
- Nonresponse BCSO:0150: requires adequate exposure. Implementation failure is the case where exposure was not delivered; it excludes nonresponse. Test: was the intervention delivered as specified?
- Intervention fidelity BCSO:0405: the graded quality; implementation failure is declared when fidelity falls below threshold on a dimension that matters for the response.
- Adherence BCSO:0400: in self-administered regimens, non-adherence is one cause of implementation failure.
- Adverse event BCSO:0435: an extravasation is both an adverse event and an implementation failure; the classes record different consequences.
- Intervention resistance BCSO:0329: the drug was delivered and did not work.

## 4. Necessary conditions
- A specification of dose, timing, route or duration.
- A delivery that departs from it on at least one of those dimensions.
- The departure is large enough that the response cannot be assessed against the expected response. A trivial departure is low fidelity, not implementation failure.

## 5. Required attributes
- `intervention_ref`, `regimen_ref`, `dimension` (dose, timing, route, duration), `delivered` versus `specified` with units, `interval` (A02), `cause` (programming error, line failure, delay, stock-out, non-adherence, unknown), `detected_by`, `consequence` (response window invalidated).

## 6. Connections
- is_a Process (release parent, upper level).
- indicated by (BCSOR:102) BCSO:0405 Intervention fidelity: dose fidelity of 10 percent.
- violates (BCSOR:107) BCSO:0402 Dosing regimen: the regimen specified 0.15 micrograms/kg/min.
- inhibits (BCSOR:111) BCSO:0579 Exposure: plasma noradrenaline never reaches the intended level.
- triggers (BCSOR:105) BCSO:0456 Reassessment: P017 lists implementation failure as a trigger.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.
- Incoming: Failure attribution BCSO:0436 diagnoses it.

## 7. Domain profile bindings
Not warranted: medication-error taxonomies exist in patient-safety profiles, but none codes the specific consequence this class carries (an unassessable response).

## 8. Physiological exemplar
In septic shock, delay in effective antimicrobial therapy after the onset of hypotension was associated with higher mortality, each hour of delay associated with a fall in survival of about 7.6 percent in one large retrospective cohort [S2, moderate]; a delayed start is a timing implementation failure. For a vasopressor with half-life about 2.4 minutes, a disconnected or infiltrated line causes MAP to fall within minutes [S3, moderate]. In both, the failure to respond says nothing about the drug [authoring judgment].

## 9. Failure and pathophysiology
Causes are programming and unit errors, wrong concentration, line disconnection or occlusion, infiltration, missed or delayed doses, stock-outs and handoff omissions [authoring judgment]. The reasoning failure is to call the outcome nonresponse, escalate dose (dangerous if the line is then restored), switch therapy, or revise the diagnosis, all on a response that was never tested (A20) [S4, high].

## 10. Observables and measurement
Smart-pump logs, medication administration records, time stamps of order and first dose, line and site inspection, drug levels where available [authoring judgment] [S3, moderate].

## 11. Temporal behaviour
The failure has a start, a detection time and a correction time; its consequence covers the response window that overlapped it. Detection latency is the main determinant of harm for short half-life drugs [authoring judgment].

## 12. Clinical reasoning use
Question: did the patient actually receive the intervention as specified, so that the response can be read at all? Ignoring the class turns delivery failures into false nonresponse and drives escalation, switching or diagnostic revision on bad evidence [S4, high].

## 13. Intervention and pharmacological evidence
The Surviving Sepsis Campaign recommends antimicrobials immediately, ideally within 1 hour, for possible septic shock, making a delayed start a recognizable timing failure [Evidence: guideline] [S5, high]. Delayed antimicrobial therapy was associated with increased mortality [Evidence: observational] [S2, moderate].

## 14. Non-biological realization
An action that was planned but not executed as specified: a remediation script that timed out halfway, a configuration patch truncated in transit, a dropped API call. Monitoring that shows "no improvement" says nothing about whether the remediation would have worked. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
ImplFail(a, W) ⟺ ∃ dimension k ∈ {dose, timing, route, duration} : F_k(a, W) < θ_k, where F_k is the fidelity of intervention a on dimension k over window W and θ_k a profile threshold; consequence: Assessable(response(a), W) = FALSE [authoring judgment].

## 16. Parameters and ranges
- survival decrease per hour of antimicrobial delay after hypotension onset, one retrospective cohort | ΔS_h | about 7.6 | percent per hour | [S2, moderate]
- recommended maximum time to antimicrobials in possible septic shock | T_abx | 1 | h | [S5, high]

## 17. Computational realization
An `ImplementationFailure` event created by RT11 (monitor) when fidelity on a material dimension falls below threshold, or entered manually. It marks the overlapping response window as unassessable; RT05 (semantic validator) then refuses a Nonresponse assessment for that window; RT11 opens a reassessment obligation (P017) aimed first at re-delivery; RT06 (event-sourced state store) and the audit trail keep the delivered and specified values (A26). [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): implementation failure is a listed trigger and P017 names BCSO:0437 in its source basis [S4, high]. This class sets P017 TRUE with the reassessment directed at delivery before mechanism or diagnosis.
- P007 ActionAdmissible is re-evaluated before re-delivery, since the patient's state may have changed during the failure [authoring judgment].
- P018 MechanismMatched is left unchanged: a failure to deliver is not evidence against the mechanism [S4, high].

## 19. Executable check
`implementation_failure(a, window)` refuses to declare failure without a specification and a delivery observation; refuses any Nonresponse assessment over a window marked by an implementation failure; and refuses to let the failure count as evidence against the mechanism hypothesis.

## 20. Falsifier
If responses observed during windows flagged as implementation failure predicted later responses after correct delivery as well as properly delivered windows did, the claim that the response "cannot be assessed" would be false for that intervention.

## 21. Competency questions
- Was the intervention delivered at the specified dose, timing, route and duration?
- Which response windows are unassessable because of a delivery failure?
- What must be re-delivered before nonresponse can be judged?

## 22. Axiom bindings
- A03 Observation-state separation: the order is not the delivery.
- A05 Action is not success: initiating an intervention does not show it was delivered.
- A20 Nonresponse reassessment: implementation is one of the things reassessment must check.
- A26 Audit reconstructability: delivered and specified values are reconstructable.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/source/class_additions.csv, row BCSO:0437 (why_needed: RC-2.3 change C052).
- S2: Kumar A, Roberts D, Wood KE et al., 2006, Duration of hypotension before initiation of effective antimicrobial therapy is the critical determinant of survival in human septic shock, Critical Care Medicine 34(6):1589 to 1596.
- S3: Smith MD and Maani CV, Norepinephrine, StatPearls, NCBI Bookshelf NBK537259, Treasure Island (FL): StatPearls Publishing; update year to confirm.
- S4: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P017 and P018.
- S5: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: the parent Process fits the failed delivery, but the definition's clause "so that its response cannot be assessed" is an epistemic consequence, not part of a process; a profile should store it as an assessability flag on the response window. The why_needed draft [S1, high] is right that Nonresponse excluded this case with no class to hold it. The definition lists dose, timing, route and duration but not technique or content, which Intervention fidelity BCSO:0405 includes. Relation wished for: "invalidates" from an implementation failure to the response window or assessment it makes unusable.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
