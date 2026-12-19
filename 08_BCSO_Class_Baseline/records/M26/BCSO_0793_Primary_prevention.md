---
id: BCSO:0793
label: Primary prevention
module: M26
parent: BCSO:0134
constraints: A14, A21, A37, A49, A51
predicates: none
links:
  - BCSOR:039 BCSO:0779 | primary prevention targets susceptibility to the hazard (immunization, prophylaxis, hardening)
  - BCSOR:039 BCSO:0579 | primary prevention targets exposure to the hazard (avoidance, barriers, filtering)
  - BCSOR:039 BCSO:0790 | primary prevention is delivered to the population at risk, which is not yet affected
  - BCSOR:046 BCSO:0787 | the expected response is a lower incidence of the condition over a declared horizon
  - BCSOR:044 BCSO:0220 | precedes: primary prevention is applied before onset of the condition it prevents
  - BCSOR:048 BCSO:0270 | applied to people who would never have had the event, it can cause net harm in them
---
# BCSO:0793 Primary prevention

## 1. Identity
ID BCSO:0793, label Primary prevention, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0134 Preventive intervention. Tier 2.
Definition (RC-3.0 additions): "A preventive intervention applied before onset that reduces the incidence of a condition by lowering exposure or susceptibility."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process (an intervention) defined by its timing relative to onset and by its two routes of action, exposure and susceptibility. Parent Preventive intervention fits: every primary prevention reduces the probability of future dysfunction, and the subclass adds "before onset" and "by incidence". [authoring judgment]

## 3. Scope and distinctions
An instance names the condition prevented, the hazard, the route (exposure or susceptibility), the population delivered to, and the horizon. Examples: measles immunization; helmet and seat-belt use against traumatic haemorrhage; withholding or giving a prophylactic drug before any event.
- Secondary prevention BCSO:0798: acts after biological onset, in the preclinical phase. Test: is the condition already present (detectable) when the intervention is applied?
- Tertiary prevention BCSO:0803: acts on an established condition to limit complications.
- Quaternary prevention BCSO:0795: protects from excess intervention, including excess primary prevention.
- Recurrence-prevention BCSO:0164: acts after a first episode and recovery; primary prevention has no prior episode.
- Protective priming BCSO:0794: a subclass acting on susceptibility through controlled exposure.
- Primordial prevention BCSO:0809 (Tier 3): prevents the risk factor itself from emerging.
- Population-level intervention BCSO:0792: a unit of delivery, orthogonal to level; primary prevention can be individual (a prophylactic drug) or population-level (fluoridation, speed limits).

## 4. Necessary conditions
- The condition has not begun in the members it is applied to. If it has, the intervention is secondary or tertiary.
- It acts by lowering exposure or susceptibility. An intervention that only improves outcome after onset is not primary prevention.
- A named condition whose incidence it is meant to reduce.

## 5. Required attributes
- `condition_ref`, `hazard_ref`, `route` (exposure, susceptibility, both), `population_ref` (population at risk), `unit_of_delivery` (individual or population), `expected_incidence_reduction` (relative and absolute, with horizon), `known_harms[]`, `evidence_ref`, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0134 Preventive intervention (RC-3.0 parent).
- targets (BCSOR:039) BCSO:0779 Susceptibility: a vaccine lowers susceptibility to measles.
- targets (BCSOR:039) BCSO:0579 Exposure: a motorcycle helmet lowers the head's exposure to impact energy.
- targets (BCSOR:039) BCSO:0790 Population at risk: delivered to the not-yet-affected who are susceptible.
- expected to produce (BCSOR:046) BCSO:0787 Incidence: fewer new cases per person-time.
- precedes (BCSOR:044) BCSO:0220 Onset: timing is what separates it from secondary and tertiary prevention.
- has adverse effect (BCSOR:048) BCSO:0270 Harm: most recipients would never have had the event, so any harm is borne by people who could not benefit.

## 7. Domain profile bindings
Not warranted: primary prevention is a timing-defined level of prevention, and terminologies code the specific preventive procedure (a vaccination, a prophylactic drug), not the level.

## 8. Physiological exemplar
Daily low-dose aspirin as primary prevention in healthy adults aged 70 or older (ASPREE) did not reduce cardiovascular disease but increased major haemorrhage (hazard ratio about 1.38) [S3, high]. The exemplar shows both routes and the cost: aspirin lowers susceptibility to arterial thrombosis by inhibiting platelet thromboxane, and raises susceptibility to bleeding by the same mechanism. In the trauma exemplar, helmets and seat belts are primary prevention of traumatic haemorrhage by lowering exposure of tissue to injurious energy. [authoring judgment]

## 9. Failure and pathophysiology
Failure modes: the intervention does not lower exposure or susceptibility enough (low efficacy or poor uptake); it lowers one hazard while raising another (aspirin and bleeding) [S3, high]; or it is delivered to people at such low baseline risk that harms outweigh the absolute benefit. Reasoning failure: judging primary prevention by relative risk reduction alone, ignoring baseline incidence [S4, high]. [authoring judgment]

## 10. Observables and measurement
Effect is measured as incidence in the population at risk with and without the intervention (relative risk, absolute risk reduction, number needed to treat over a horizon), from trials or cohort studies; process measures are coverage and adherence [S4, high].

## 11. Temporal behaviour
Benefit accrues over years and is observed only as a population event rate; harms (bleeding, adverse reactions) may appear early. Protection can wane (immunity) or stop when the intervention stops (drug prophylaxis) [S1, moderate]. [authoring judgment]

## 12. Clinical reasoning use
Question: should this healthy person or population receive an intervention against a condition they do not have? Ignoring the class merges it with treatment, where the patient has the condition and accepts more harm for a larger expected benefit; primary prevention needs a lower harm threshold because most recipients gain nothing [S2, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
In ASPREE, aspirin 100 mg daily in adults 70 or older did not reduce cardiovascular events and increased major haemorrhage [Evidence: RCT] [S3, high]. Population strategies that shift the whole distribution of a risk factor can prevent more cases than strategies aimed only at high-risk individuals (the prevention paradox) [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
Hardening, input filtering and protective training of a model or service before any fault appears: removing an exposed port lowers exposure, patching a library lowers susceptibility. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For population at risk Π over horizon H: incidence I0 without and I1 with the intervention; relative risk RR = I1 / I0; absolute risk reduction ARR = I0 − I1; number needed to treat NNT = 1 / ARR. Net benefit = ARR × value(event avoided) − Σ P(harm_k) × value(harm_k) over H. The route is either exposure E → E' or susceptibility Sus → Sus'.

## 16. Parameters and ranges
- number needed to treat over horizon H | NNT_prev | 1 / (I0 − I1) | persons | [S4, high]
- ASPREE hazard ratio for major haemorrhage, aspirin versus placebo, adults 70 or older | HR_bleed_ASPREE | about 1.38 | ratio | [S3, high]

## 17. Computational realization
A `PrimaryPrevention` intervention object with condition, route, population and horizon. RT08 (planner) proposes it only where the condition is absent; RT05 (semantic validator) refuses it when the member already has the condition (then secondary or tertiary prevention applies); RT09 (assurance kernel) weighs harms against absolute benefit at the member's baseline risk (A21, A51). [authoring judgment]

## 18. Predicate roles
No predicate names Primary prevention. As an action it is evaluated by P007 ActionAdmissible, where a recipient's susceptibility to the intervention's own hazard (bleeding on aspirin) is a contraindication input, and by P018 MechanismMatched, which links the intervention to the exposure or susceptibility route it targets [S5, high]. [authoring judgment]

## 19. Executable check
`validate_primary_prevention(x)` refuses an instance applied to a member already recorded with the condition, refuses one with no route (exposure or susceptibility), and refuses an efficacy claim stated only as relative risk without baseline incidence and horizon.

## 20. Falsifier
If interventions classified as primary prevention reduced incidence no more than comparators that changed neither exposure nor susceptibility, the class's route requirement would be wrong.

## 21. Competency questions
- Is the condition absent in this member, so that the intervention is primary prevention?
- Does it act through exposure, susceptibility, or both?
- What is the absolute benefit at this member's baseline risk, and what harms does it add?

## 22. Axiom bindings
- A14 Causal-claim burden: incidence reduction is a causal claim with a stated model or trial basis.
- A21 Adverse response monitoring: benefit and harm are monitored together, since most recipients cannot benefit.
- A37 Multi-scale consistency: a population incidence reduction is not read as a guaranteed individual benefit.
- A49 Estimand declaration: the effect names population, contrast, outcome and horizon.
- A51 Decision objective explicitness: the recommendation states benefits, harms and who decides.

## 23. Source register
- S1: Leavell HR and Clark EG, 1965, Preventive Medicine for the Doctor in His Community: An Epidemiologic Approach, 3rd edition, McGraw-Hill (levels of prevention; page to confirm).
- S2: Rose G, 1985, Sick individuals and sick populations, International Journal of Epidemiology 14(1):32 to 38.
- S3: McNeil JJ et al. (ASPREE Investigator Group), 2018, Effect of aspirin on cardiovascular events and bleeding in the healthy elderly, New England Journal of Medicine 379(16):1509 to 1518.
- S4: Rothman KJ, Greenland S and Lash TL, 2008, Modern Epidemiology, 3rd edition, Lippincott Williams and Wilkins (measures of effect; page to confirm).
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P018.

## 24. Known gaps and limitations
Release finding: the definition says "reduces the incidence", which is a population outcome; for an individual recipient the effect is a lower probability of onset. A record cannot tell from the definition whether an individual prophylactic drug counts; the record reads it as yes, with incidence as the population measure. No link uses counteracts (BCSOR:126): primary prevention acts before any mechanism is diagnosed, so there is no maintained mechanism to oppose; a relation "lowers hazard of" (intervention to hazard, before exposure) would be cleaner than targets Exposure. Wanted link: BCSOR:044 BCSO:0809 Primordial prevention, Tier 3 (follows, as the more upstream level). The has adverse effect target Harm is an outcome assessment, not the realized adverse effect; the realized event class Adverse effect BCSO:0149 would be the stricter target.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
