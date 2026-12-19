---
id: BCSO:0134
label: Preventive intervention
module: M09
parent: Intervention
constraints: A14, A21, A51
predicates: none
links:
  - BCSOR:039 BCSO:0129 | targets: a preventive intervention aims at the probability or impact of a future event
  - BCSOR:052 BCSO:0163 | reduces recurrence risk: a recurrence is one future dysfunction prevention can be aimed at, through the subclass that now holds that scope
  - BCSOR:040 BCSO:0140 | justified by: the risk reduction claim needs an explicit rationale and evidence scope
  - BCSOR:046 BCSO:0147 | expected to produce: the expected response is a change in event rate, not in present state
  - BCSOR:098 BCSO:0288 | has hazard: prevention exposes people who would never have had the event to its harms
---
# BCSO:0134 Preventive intervention

## 1. Identity
ID BCSO:0134, label Preventive intervention, module M09 Intervention & Treatment Logic, RC-3.0 parent Intervention (BCSO:0133).
RC-3.0 definition: "An intervention intended primarily to reduce probability or impact of future dysfunction."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process, an intervention classified by its primary intent: change in a future event's probability or impact rather than in present state. Parent Intervention fits. [authoring judgment]

## 3. Scope and distinctions
An instance is an action whose declared target is a future dysfunction: active warming of a bleeding trauma patient to prevent hypothermia and its worsening of coagulopathy; pharmacological thromboprophylaxis once bleeding is controlled; tetanus prophylaxis for a contaminated wound.
- Corrective intervention BCSO:0135: acts on a dysfunction that is already present. Haemorrhage control is corrective; warming to prevent the lethal triad is preventive.
- Supportive intervention BCSO:0136: preserves present function. The test is the time index of the target: present function (supportive) or a future event (preventive).
- Recurrence-prevention BCSO:0164: the subclass aimed at a recurrence after recovery or remission. RC-3.0 C079 took "recurrence" out of this definition and left it to that subclass, so an instance whose declared target is a recurrence is classified there, not here.
- Risk BCSO:0129: the information the preventive intervention is aimed at changing.

## 4. Necessary conditions
- A declared future dysfunction, with a horizon. Remove it and there is nothing to prevent.
- A baseline risk or impact estimate against which reduction is judged.
- Primary intent is prevention; incidental preventive effects of a corrective action do not make it this class.

## 5. Required attributes
- `prevented_event_ref`, `horizon`, `baseline_risk` with uncertainty, `expected_risk_reduction` (absolute and relative) with evidence scope and population, `harm_profile`, `level` (primary, secondary, tertiary), plus the Intervention attributes.

## 6. Connections
- is_a BCSO:0133 Intervention (release parent).
- targets (BCSOR:039) BCSO:0129 Risk: risk of hypothermia-driven coagulopathy, of venous thromboembolism.
- reduces recurrence risk (BCSOR:052) BCSO:0163 Recurrence risk: for a patient with prior bleeding, interventions that lower rebleeding risk; since C079 that case is the subclass Recurrence-prevention BCSO:0164, and this class reaches the relation through it.
- justified by (BCSOR:040) BCSO:0140 Intervention rationale: the evidence that the action lowers the event rate in a comparable population.
- expected to produce (BCSOR:046) BCSO:0147 Expected response: fewer events over the horizon, which cannot be seen in a single patient.
- has hazard (BCSOR:098) BCSO:0288 Hazard: anticoagulant prophylaxis carries bleeding risk, which is why its timing after haemorrhage matters.

## 7. Domain profile bindings
Not warranted: preventive intent is coded on specific procedures and drugs in clinical profiles, and no single code matches the neutral intent class.

## 8. Physiological exemplar
In major trauma haemorrhage, hypothermia, acidosis and coagulopathy reinforce one another; guidelines recommend early measures to reduce heat loss and warm the hypothermic patient, to prevent worsening coagulopathy [S1, moderate] [S2, high]. Once bleeding is controlled, pharmacological thromboprophylaxis is recommended within 24 hours to prevent venous thromboembolism [S1, moderate].

## 9. Failure and pathophysiology
Preventive interventions fail by being given to people whose risk is too low for benefit to exceed harm, by being started too early (thromboprophylaxis before haemostasis) or too late. The reasoning failure is to judge a preventive action by the individual outcome: an event that does not occur in one patient does not show the intervention worked. [authoring judgment] At population level, many people must be exposed for each event prevented, so small individual harms add up (the prevention paradox) [S3, moderate].

## 10. Observables and measurement
Effect is observed as an event rate over a horizon in a population, not in a single patient. In the individual, only proxies are observable (core temperature in degrees Celsius for warming, anti-Xa level for heparin prophylaxis), and proxy improvement is not event prevention [S1, moderate] [authoring judgment].

## 11. Temporal behaviour
The benefit lies in the future and is probabilistic; harms may be immediate. The horizon over which risk reduction is claimed must be declared, and the effect may wane after the intervention stops. [authoring judgment]

## 12. Clinical reasoning use
Question: what future event is being prevented, how likely is it without the action, and does the expected reduction outweigh harm now? The error from ignoring the class is treating prevention like correction and expecting a visible response. [authoring judgment]

## 13. Intervention and pharmacological evidence
Early pharmacological thromboprophylaxis within 24 hours of bleeding control is recommended in trauma [Evidence: guideline] [S1, moderate]. Active warming to prevent hypothermia in bleeding trauma patients is recommended [Evidence: guideline] [S1, moderate] [S2, high].

## 14. Non-biological realization
Preventive maintenance in engineering (replacing a component on schedule before failure) or patching a known vulnerability before exploitation. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Effect is a change in a hazard function or event probability: ARR = P(E | no a, H) − P(E | a, H), RRR = ARR / P(E | no a, H), NNT = 1 / ARR, over horizon H. Net benefit = ARR × U(event avoided) − P(harm | a) × U(harm).

## 16. Parameters and ranges
- time to start thromboprophylaxis after bleeding control, trauma | t_VTE | within 24 | h | [S1, moderate]

## 17. Computational realization
A `PreventiveIntervention` with a linked risk estimate and horizon. RT08 (planner) compares expected risk reduction against harm under the profile's objective; RT09 (assurance kernel) refuses a recommendation without a stated baseline risk and evidence scope; RT11 (monitor) tracks events over the horizon and harm observables now. [authoring judgment]

## 18. Predicate roles
No release predicate names Preventive intervention. As an intervention it is the action argument of P007 ActionAdmissible and P018 MechanismMatched [S4, high]; recurrence-prevention feeds the surveillance horizon of P011 Recurrence [S4, high].

## 19. Executable check
`validate_preventive(a)` refuses an instance with no prevented event or horizon, refuses one with no baseline risk, and refuses a claim of benefit from a single patient's non-event.

## 20. Falsifier
If people given a declared preventive intervention had the prevented event at the same rate over the stated horizon as comparable people not given it, the preventive claim for that instance is false.

## 21. Competency questions
- Which future event is this intended to prevent, over what horizon?
- What is the baseline risk, and the expected absolute reduction?
- What harm does it carry now, and does net benefit hold for this patient?

## 22. Axiom bindings
- A14 Causal-claim burden: risk reduction is a causal claim and must name the model or evidence under which it holds.
- A21 Adverse response monitoring: harm is monitored now while benefit lies in the future.
- A51 Decision objective explicitness: recommending prevention needs declared benefits, harms and objective.

## 23. Source register
- S1: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61) and chapter 9 Thermal Injuries (pp. 168 to 185); specific page not verified; verified 2026-12-18.
- S3: Rose G, 1985, Sick individuals and sick populations, International Journal of Epidemiology 14(1):32 to 38.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007, P011, P018.

## 24. Known gaps and limitations
The definition mixes probability and impact; a profile must declare which is reduced, because they are evaluated differently. RC-3.0 C079 removed "recurrence" from this definition and left it to the subclass Recurrence-prevention BCSO:0164, so parent and child no longer differ only in whether a prior recovery is required. Primary, secondary and tertiary prevention are not represented in the RC-2.2 core, carried into RC-3.0.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
