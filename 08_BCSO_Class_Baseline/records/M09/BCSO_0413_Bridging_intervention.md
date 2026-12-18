---
id: BCSO:0413
label: Bridging intervention
module: M09
parent: BCSO:0136
constraints: A05, A16, A19, A23
predicates: none
links:
  - BCSOR:039 BCSO:0020 | the bridge targets keeping the system's state inside its viability envelope until the destination is reached
  - BCSOR:044 BCSO:0135 | precedes: the bridge precedes the definitive corrective intervention (or recovery, decision or transplant) it is declared to lead to
  - BCSOR:108 BCSO:0231 | a bridge carries a horizon: it is justified only for the time until its destination is reached or abandoned
  - BCSOR:098 BCSO:0440 | a bridge that never reaches its destination leaves the system in a state of support dependence
  - BCSOR:126 BCSO:0081 | counteracts: the bridge opposes the effect of the maintained pathological process (ongoing haemorrhage, failing pump) without removing it
---
# BCSO:0413 Bridging intervention

## 1. Identity
ID BCSO:0413, label Bridging intervention, module M09 Intervention & Treatment Logic, release parent BCSO:0136 Supportive intervention.
Release definition (RC-3.0 draft, Tier 2): "A temporizing intervention that holds state viable until a declared destination: recovery, decision, definitive intervention or transplant."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: an intervention defined by its temporal role (holding) and its declared destination. Parent Supportive intervention fits most instances; structural bridges such as damage-control surgery also fit Structural intervention BCSO:0425 (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names what it holds (MAP, oxygenation, circulation), the destination (recovery, decision, definitive intervention, transplant), the horizon, and the criterion for abandoning it. Damage-control laparotomy (abbreviated surgery to control bleeding and contamination, then resuscitation in intensive care, then definitive repair) is a structural bridge to definitive intervention [S2, high]. Vasopressor support in septic shock while the source is controlled is a pharmacological bridge [S3, high] [authoring judgment].
- Supportive intervention BCSO:0136: supports function without a declared destination. Test: is a destination named, and is the intervention to stop when it is reached?
- Function substitution BCSO:0403: replaces a lost function (dialysis, ECMO); often used as a bridge, but substitution can also be destination therapy.
- Corrective intervention BCSO:0135: the definitive treatment the bridge leads to.
- Palliative intervention BCSO:0138: relieves without aiming at a destination state change.

## 4. Necessary conditions
- A declared destination of one of the four kinds.
- An effect that holds the state viable (within the viability envelope) without removing the maintained cause.
- A horizon or reassessment point at which progress toward the destination is checked.

## 5. Required attributes
- `held_variables[]` with targets, `destination` (kind and specific intervention or decision), `horizon`, `reassessment_interval`, `abandonment_criterion`, `harms_of_continuation`, `transition_plan` to the destination.

## 6. Connections
- is_a Supportive intervention BCSO:0136 (release parent, M09).
- targets (BCSOR:039) BCSO:0020 Viability envelope: holds state inside it.
- precedes (BCSOR:044) BCSO:0135 Corrective intervention: the definitive treatment.
- has horizon (BCSOR:108) BCSO:0231 Decision horizon.
- has hazard (BCSOR:098) BCSO:0440 Support dependence: a bridge to nowhere.
- counteracts (BCSOR:126) BCSO:0081 Pathological process: it opposes the effect of the ongoing process without removing it; the definitive intervention is matched to the cause.

## 7. Domain profile bindings
Not warranted: "bridge to transplant" and "bridge to decision" appear in device indications rather than as terminology concepts, so the class binds only through a device profile.

## 8. Physiological exemplar
Haemorrhagic shock: damage-control surgery and resuscitation hold the patient viable until definitive repair, accepting an abbreviated first operation [S2, high]. Resuscitative endovascular balloon occlusion of the aorta (REBOA) was designed as a bridge to haemorrhage control; in the UK-REBOA trial, a strategy including REBOA did not reduce, and may have increased, mortality compared with standard care, so the bridge is not established [S4, moderate]. Septic shock: noradrenaline holds MAP 65 mmHg while antimicrobials act and the source is controlled, which the Surviving Sepsis Campaign asks to be done as soon as practical [S3, high].

## 9. Failure and pathophysiology
Bridges fail when the destination is never reached (support dependence, a "bridge to nowhere"), when holding the visible variable masks progression of the cause (A05), when the bridge's own harms accumulate (ischaemia distal to an aortic occlusion; vasopressor-induced ischaemia), and when the horizon is not set so continuation is never re-decided [S4, moderate] [authoring judgment].

## 10. Observables and measurement
The held variables (MAP, lactate, oxygenation), time on bridge, progress markers toward the destination (source control done, bleeding controlled, organ offered), and harms of the bridge [S3, high] [authoring judgment].

## 11. Temporal behaviour
Minutes to hours (REBOA, damage control), hours to days (vasopressors in septic shock), weeks to months (mechanical circulatory support to transplant). The longer the bridge, the more its harms weigh [authoring judgment].

## 12. Clinical reasoning use
Question: is this intervention holding the patient for something, what is it, and are we getting there? Ignoring the class lets temporizing support become open-ended and lets held vital signs be read as recovery; the why_needed draft (bridge-to-recovery, decision or transplant, and damage-control staging) holds [S1, high].

## 13. Intervention and pharmacological evidence
Damage-control laparotomy for exsanguinating penetrating abdominal injury [Evidence: observational] [S2, high]. Source control as soon as practical in sepsis, with vasopressor support to MAP 65 mmHg [Evidence: guideline] [S3, high]. REBOA in trauma haemorrhage did not improve mortality in a randomized trial [Evidence: RCT] [S4, moderate].

## 14. Non-biological realization
A hotfix that keeps a service running until the permanent fix ships, with a ticket and a deadline: if the deadline passes, the hotfix must be re-decided, not left in place. The release note names the temporary hotfix [S1, high]. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A holding control on a horizon: choose u(t) on [t_0, t_0 + H] such that x(t) ∈ V (viability envelope) for all t, while the cause c(t) persists; success is reaching the destination event D at time t_D ≤ t_0 + H with x(t_D) ∈ V. Cost J = ∫ harm(u) dt + λ·1[t_D > t_0 + H], so continuation beyond H must be re-decided [authoring judgment].

## 16. Parameters and ranges
- MAP held during vasopressor bridging in septic shock | MAP_target | 65 | mmHg | [S3, high]
- bridge horizon | H_bridge | destination-specific | h | [authoring judgment]

## 17. Computational realization
A `BridgingIntervention` with destination, horizon and abandonment criterion. RT11 (monitor) raises a reassessment at the horizon; RT05 (semantic validator) refuses a bridge without a destination; RT05 also refuses to evaluate P009 Recovered on variables held by an active bridge (A23). RT08 (planner) keeps the definitive intervention in the plan while the bridge runs. [authoring judgment]

## 18. Predicate roles
No predicate names this class, so none is bound. While a bridge holds a variable, P010 ApparentRecovery rather than P009 Recovered is the reading of that variable's normalization; P018 MechanismMatched applies to the definitive intervention, not the bridge.

## 19. Executable check
`validate_bridge(b)` refuses a bridge without destination, horizon and abandonment criterion; refuses to count held variables as recovery while the bridge is active; and refuses continuation past the horizon without a recorded re-decision.

## 20. Falsifier
If patients on a declared bridge reached the destination no more often than comparable patients without it, and the bridge carried harm, the bridging claim for that intervention would be false, as the UK-REBOA result suggests for REBOA in its trial population.

## 21. Competency questions
- What is this intervention bridging to, and by when?
- Is progress toward the destination being made?
- Are the held variables masking progression of the cause?

## 22. Axiom bindings
- A05 Action is not success: holding MAP is not resolving shock.
- A16 Intervention rationale: the bridge references its destination and expected time course.
- A19 Sequence semantics: bridge then definitive intervention is ordered structure.
- A23 Recovery burden test: recovery is not inferred while output is held by the bridge.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0413.
- S2: Rotondo MF, Schwab CW, McGonigal MD et al., 1993, "Damage control": an approach for improved survival in exsanguinating penetrating abdominal injury, Journal of Trauma 35(3):375 to 382.
- S3: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: Jansen JO, Hudson J, Cochran C et al., 2023, Emergency department resuscitative endovascular balloon occlusion of the aorta in trauma patients with exsanguinating hemorrhage: the UK-REBOA randomized clinical trial, JAMA 330(19):1862 to 1871; title wording to confirm.

## 24. Known gaps and limitations
Release finding: parent Supportive intervention BCSO:0136 does not cover structural bridges (damage-control surgery, REBOA), which are also Structural intervention BCSO:0425; bridging is a temporal role an intervention plays, and might better be a role or a quality ("bridging intent") than a subclass. Relation wished for: "bridges to" from a bridge to its destination (BCSOR:044 precedes is used, which loses the intent). The REBOA trial citation details were given from knowledge and are graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
