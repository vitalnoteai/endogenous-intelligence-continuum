---
id: BCSO:0415
label: De-escalation
module: M09
parent: BCSO:0133
constraints: A19, A21, A38
predicates: none
links:
  - BCSOR:105 BCSO:0098 | triggered by: de-escalation is started by a finding that permits it, such as culture and susceptibility results or resolving shock
  - BCSOR:041 BCSO:0156 | de-escalation requires a stabilized state as its precondition
  - BCSOR:018 BCSO:0192 | constrained by: the reduction must preserve the declared care goal
  - BCSOR:044 BCSO:0177 | follows: de-escalation follows an earlier escalation or a broad empirical start
  - BCSOR:093 BCSO:0409 | reduction of a titrated drug uses the same titration rule run downward, with its steps, interval and target
  - BCSOR:126 BCSO:0758 | counteracts: antimicrobial de-escalation narrows therapy to the agent that opposes the identified infection
---
# BCSO:0415 De-escalation

## 1. Identity
ID BCSO:0415, label De-escalation, module M09 Intervention & Treatment Logic, release parent BCSO:0133 Intervention.
Release definition (RC-3.0 draft, Tier 2): "Planned reduction of intervention intensity, breadth or invasiveness when evidence or state permits, while preserving goals."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: an intervention that acts on other interventions, reducing them. Parent Intervention fits, with the note that its object is the treatment plan as well as the patient. [authoring judgment]

## 3. Scope and distinctions
Three dimensions of reduction fit the definition: intensity (weaning noradrenaline as shock resolves), breadth (narrowing broad-spectrum antimicrobials to the identified organism's susceptibilities) and invasiveness (central to peripheral access, arterial line removal, step-down from intensive care). The Surviving Sepsis Campaign suggests daily assessment for antimicrobial de-escalation over fixed durations without daily reassessment [S2, high].
- Stopping rule BCSO:0153: ends an intervention. De-escalation reduces it, and may end at a stop.
- Weaning BCSO:0442: gradual withdrawal of support while watching tolerance; a form of de-escalation of intensity, the release placing it under M10 response.
- Dose adjustment BCSO:0401: a change driven by kinetic parameters, not by permission from improved state or evidence.
- Escalation BCSO:0177: the reverse movement; de-escalation follows it.
- Deprescribing: de-escalation of chronic medication lists [S4, high].

## 4. Necessary conditions
- An active intervention whose intensity, breadth or invasiveness can be reduced.
- A finding or state that permits reduction (evidence, stabilization).
- A plan that preserves the care goal and a monitoring step to detect failure of the reduction.

## 5. Required attributes
- `intervention_ref`, `dimension` (intensity, breadth, invasiveness), `trigger` (finding, state), `precondition_check`, `steps` and `interval`, `goal_ref`, `failure_criterion` and re-escalation rule, `monitoring_plan_ref`.

## 6. Connections
- is_a Intervention BCSO:0133 (release parent, M09).
- triggered by (BCSOR:105) BCSO:0098 Finding: susceptibility results, falling vasopressor need.
- requires precondition (BCSOR:041) BCSO:0156 Stabilized state.
- constrained by (BCSOR:018) BCSO:0192 Care goal.
- follows (BCSOR:044) BCSO:0177 Escalation.
- uses decision rule (BCSOR:093) BCSO:0409 Titration rule: weaning of noradrenaline uses the titration rule run downward.
- counteracts (BCSOR:126) BCSO:0758 Infection: narrowed therapy stays matched to the identified infection (P018).

## 7. Domain profile bindings
Not warranted: de-escalation is a care-process concept, recorded through the orders it changes rather than through a terminology code of its own.

## 8. Physiological exemplar
Septic shock on day three: blood cultures grow a susceptible organism, the source is controlled, and noradrenaline need is falling. Antimicrobials are narrowed to the susceptibility profile, noradrenaline is weaned toward zero while MAP is held at 65 mmHg, and hydrocortisone, if given, is stopped when vasopressors are no longer needed [S2, high]. Definitions of antimicrobial de-escalation vary across studies, and observational data have not shown harm from it [S3, moderate].

## 9. Failure and pathophysiology
Failures: de-escalating before stabilization (re-escalation, recurrence); narrowing to a colonizer rather than the pathogen; weaning a titrated drug faster than its response time allows (with noradrenaline's half-life of about 2.4 minutes, steps can be minutes apart, but MAP must be rechecked after each); and never de-escalating, which leaves broad therapy and invasive devices in place [S2, high] [authoring judgment].

## 10. Observables and measurement
Culture and susceptibility results, procalcitonin with clinical assessment for antimicrobial stopping decisions, vasopressor dose trajectory, MAP and perfusion markers after each step, and device-days [S2, high].

## 11. Temporal behaviour
Antimicrobial de-escalation is assessed daily, usually once culture results are available at 48 to 72 hours [S2, high] [S3, moderate]. Vasopressor weaning proceeds in minutes-to-hours steps. Chronic deprescribing proceeds over weeks with follow-up for withdrawal effects [S4, high].

## 12. Clinical reasoning use
Question: has the evidence or state changed so that this intervention can be reduced without losing the goal, and how will we know if the reduction fails? Ignoring the class leaves maximal treatment in place after it is no longer needed; the why_needed draft (antimicrobial de-escalation, step-down care, deprescribing) holds [S1, high].

## 13. Intervention and pharmacological evidence
Daily assessment for antimicrobial de-escalation in sepsis [Evidence: guideline] [S2, high]. Observational evidence that antimicrobial de-escalation is not associated with harm, with heterogeneous definitions [Evidence: observational] [S3, moderate]. A structured deprescribing process for polypharmacy [Evidence: expert consensus] [S4, high].

## 14. Non-biological realization
Scaling in a fleet and narrowing permissions after an incident is contained: fewer instances and narrower access once monitoring shows the threat has passed, each step reversible if alerts return. The release note names scale-in and permission narrowing [S1, high]. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A downward step law with guard: u_{k+1} = max(u_min, u_k − Δ) if P(x_k ∈ target | evidence) ≥ p* for N consecutive checks, else hold; re-escalate if x_k leaves the target band. For breadth, choose the narrowest agent a in the option set such that P(susceptible | culture) ≥ p_s [authoring judgment].

## 16. Parameters and ranges
- MAP held during noradrenaline weaning in septic shock | MAP_target | 65 | mmHg | [S2, high]
- noradrenaline mean half-life, setting the minimum step interval | t_half_NE | about 2.4 | min | [S5, high]
- typical time to culture and susceptibility results | t_culture | 48 to 72 | h | [S3, moderate]

## 17. Computational realization
A `DeEscalation` plan element: target intervention, dimension, trigger, steps, re-escalation rule. RT11 (monitor) raises a daily de-escalation review for antimicrobials and a review when vasopressor dose falls; RT05 (semantic validator) refuses a reduction without a goal and failure criterion; RT08 (planner) refuses breadth de-escalation without a culture or other evidence. [authoring judgment]

## 18. Predicate roles
No predicate names this class, so none is bound. A de-escalation is an action checked by P007 ActionAdmissible (precondition: stabilization); narrowed therapy must still satisfy P018 MechanismMatched against the identified infection; a failed de-escalation feeds P017 ReassessmentRequired.

## 19. Executable check
`validate_deescalation(d)` refuses a reduction without a permitting finding or state; refuses one that drops the care goal; refuses antimicrobial narrowing to an agent the culture shows resistant; and refuses a vasopressor weaning step shorter than the profile's minimum interval or without a MAP check.

## 20. Falsifier
If planned antimicrobial de-escalation in septic patients with susceptible cultures were consistently followed by more treatment failure than continued broad therapy, the class's premise that reduction can preserve goals when evidence permits would be false for that use.

## 21. Competency questions
- What has changed that permits reducing this intervention, and along which dimension?
- What goal must be preserved, and what would show the reduction has failed?
- Is the narrowed therapy still matched to the identified cause?

## 22. Axiom bindings
- A19 Sequence semantics: de-escalation follows escalation and stabilization as ordered dependencies.
- A21 Adverse response monitoring: each reduction step is watched for loss of benefit.
- A38 Goal plurality: reducing harms and burden is traded against preserving the goal, explicitly.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/source/class_additions.csv, row BCSO:0415.
- S2: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Tabah A, Cotta MO, Garnacho-Montero J et al., 2016, A systematic review of the definitions, determinants, and clinical outcomes of antimicrobial de-escalation in the intensive care unit, Clinical Infectious Diseases 62(8):1009 to 1017.
- S4: Scott IA, Hilmer SN, Reeve E et al., 2015, Reducing inappropriate polypharmacy: the process of deprescribing, JAMA Internal Medicine 175(5):827 to 834.
- S5: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3 (as cited in the M21 records; not opened in this session).

## 24. Known gaps and limitations
Release finding: Weaning BCSO:0442 (M10, parent Process) and De-escalation overlap; weaning is de-escalation of support intensity with tolerance testing, and could be a subclass of this class. Relation wished for: "reduces / reduced by" from a de-escalation to the intervention it acts on (no relation names an intervention acting on another intervention). The 48 to 72 hour culture time is a common clinical figure graded moderate. The weaning step for noradrenaline is protocol-specific and not given.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
