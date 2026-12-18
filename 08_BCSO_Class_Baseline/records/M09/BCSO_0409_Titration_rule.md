---
id: BCSO:0409
label: Titration rule
module: M09
parent: BCSO:0273
constraints: A04, A05, A34, A43
predicates: none
links:
  - BCSOR:103 BCSO:0141 | is about: the rule sets and changes the dose or intensity of one intervention
  - BCSOR:007 BCSO:0027 | has state variable: the rule reads one regulated variable (MAP, aPTT) as its input
  - BCSOR:008 BCSO:0019 | has target: the rule drives the regulated variable into a declared target range
  - BCSOR:018 BCSO:0152 | constrained by: every step stays within the therapeutic window (dose floor and ceiling)
  - BCSOR:018 BCSO:0578 | constrained by: the titration interval must allow the drug to approach a new steady state, set by its elimination half-life
---
# BCSO:0409 Titration rule

## 1. Identity
ID BCSO:0409, label Titration rule, module M09 Intervention & Treatment Logic, release parent BCSO:0273 Decision rule.
Release definition (RC-3.0 draft, Tier 1): "A decision rule specifying how intervention intensity is adjusted from observed response, with step size, interval, target and bounds."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a feedback law written as a decision rule. Parent Decision rule fits. [authoring judgment]

## 3. Scope and distinctions
An instance carries all four elements: noradrenaline titrated to a MAP of 65 mmHg (target), changed in profile-declared steps (step size), reassessed every few minutes with pressure checked every 2 to 3 minutes during initial titration (interval), within a floor of zero and a ceiling at which a second vasopressor is added, 0.25 to 0.5 micrograms/kg/min (bounds) [S2, high] [S3, moderate]. A weight-based heparin nomogram is another: 80 units/kg bolus, 18 units/kg/h, aPTT checked 6 hours after each change, with tabulated steps by aPTT band [S4, high].
- Dose or intensity BCSO:0141: the quantity the rule sets. Earlier records flagged that a target-driven dose ("resuscitate to MAP 65") fit awkwardly there; this class carries it.
- Dose adjustment BCSO:0401: changes the regimen because kinetic parameters changed. Titration changes intensity from observed response.
- Escalation criterion BCSO:0154: when to add or switch interventions; the rule's ceiling often hands over to it.
- Stopping rule BCSO:0153: when to end; titration to zero can meet it.
- Controller BCSO:0031: the functional entity that executes a rule; the rule is its specification.

## 4. Necessary conditions
- A target for an observed response variable.
- A step size or step law.
- An interval between steps.
- Bounds on intensity. A rule missing any of the four cannot be executed safely.

## 5. Required attributes
- `intervention_ref`, `response_variable` with unit and procedure, `target` (value or range), `step` (fixed, proportional, tabulated), `interval`, `dose_floor`, `dose_ceiling`, `deadband`, `handover` at ceiling (escalation criterion), `masked_signal_exclusions`.

## 6. Connections
- is_a Decision rule BCSO:0273 (release parent, M17).
- is about (BCSOR:103) BCSO:0141 Dose or intensity: noradrenaline infusion rate.
- has state variable (BCSOR:007) BCSO:0027 Regulated variable: MAP from an arterial line.
- has target (BCSOR:008) BCSO:0019 Target range: MAP 65 mmHg or above (initial).
- constrained by (BCSOR:018) BCSO:0152 Therapeutic window: dose ceiling before vasopressin is added.
- constrained by (BCSOR:018) BCSO:0578 Elimination half-life: about 2.4 minutes for noradrenaline, so a new steady state is approached in about 10 to 15 minutes; heparin's longer response time sets a 6-hour aPTT interval.
- Incoming: Dosing regimen BCSO:0402 has it as a part.

## 7. Domain profile bindings
Not warranted: titration rules are local protocol content without an external code; the variables they read carry LOINC codes in a profile.

## 8. Physiological exemplar
Noradrenaline in septic shock: initial MAP target 65 mmHg rather than higher targets; with half-life about 2.4 minutes the drug reaches near steady state within about 10 to 15 minutes of a rate change, which permits titration on a minutes scale [S2, high] [S3, moderate]. A higher MAP target of 80 to 85 mmHg did not lower 28-day mortality and increased atrial fibrillation [S5, high]. In patients aged 65 or over, permissive hypotension (MAP 60 to 65 mmHg) reduced vasopressor exposure without a significant difference in 90-day mortality [S6, high].

## 9. Failure and pathophysiology
Titration fails by oscillation (interval shorter than the response time), sluggishness (interval or step too small), drift to the ceiling without handover (escalation never triggered), titrating to a masked or wrong signal (heart rate under beta-blockade; heart rate falling in phase II haemorrhage read as improvement), and titrating to a target the patient does not need (higher MAP with more arrhythmia) [S5, high] [authoring judgment]. Reaching the target by titration does not show that perfusion is restored (A05).

## 10. Observables and measurement
Inputs: the response variable with its procedure (invasive arterial pressure preferred for vasopressors; aPTT or anti-Xa for heparin), its sampling time relative to the last step, and the current intensity from the pump [S2, high] [S4, high]. Output: step history, time in target range [authoring judgment].

## 11. Temporal behaviour
The interval is set by the slower of drug kinetics (about 4 to 5 half-lives to steady state) and the response variable's own dynamics [S7, high]. Minutes for noradrenaline; hours for heparin [S4, high]. A rule may change phase: frequent steps during initial titration, slower in maintenance, then weaning steps.

## 12. Clinical reasoning use
Question: how should the intensity change now, given the response since the last change, and when should we hand over to another intervention? Ignoring the class leaves target-driven dosing unspecified, so step size, interval and ceiling are improvised [authoring judgment].

## 13. Intervention and pharmacological evidence
Initial MAP target 65 mmHg for vasopressors in septic shock [Evidence: guideline] [S2, high]. Higher MAP target not beneficial in mortality [Evidence: RCT] [S5, high]. Weight-based heparin nomogram reached therapeutic aPTT faster than a standard-care nomogram [Evidence: RCT] [S4, high].

## 14. Non-biological realization
An autoscaling policy: add or remove instances in steps of two, every five minutes, to keep CPU utilization between 50 and 70 percent, between a floor of 3 and a ceiling of 40 instances, paging an operator at the ceiling. A learning-rate schedule with a target loss plateau is another. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A discrete feedback law: u_{k+1} = clip(u_k + s(e_k), u_min, u_max), e_k = y* − y(t_k), applied at t_{k+1} = t_k + T, with step law s (fixed step outside a deadband d: s = Δ·sign(e_k)·[|e_k| > d]; or proportional s = K e_k), and handover when u_k = u_max and e_k > d for N intervals. Stability requires T not shorter than the effective response time of y to u [S7, high] [authoring judgment].

## 16. Parameters and ranges
- initial MAP target, septic shock | y* | 65 | mmHg | [S2, high]
- noradrenaline dose at which adding vasopressin is suggested (practical ceiling before handover) | u_max | 0.25 to 0.5 | micrograms/kg/min | [S2, high]
- blood pressure check interval during initial noradrenaline titration | T_obs | 2 to 3 | min | [S3, moderate]
- weight-based heparin nomogram bolus | D_bolus,hep | 80 | units/kg | [S4, high]
- weight-based heparin nomogram initial infusion | r_0,hep | 18 | units/kg/h | [S4, high]
- aPTT check interval after a heparin rate change | T_hep | 6 | h | [S4, high]

## 17. Computational realization
A `TitrationRule` attached to a titrated regimen, executed as a supervised control loop. RT11 (monitor) samples the response variable and computes the proposed step; RT04 (type and unit checker) refuses unit-incompatible targets and steps (A43); RT09 (assurance kernel) clips to bounds and refuses steps outside the therapeutic window; at the ceiling RT08 (planner) is handed the escalation criterion. RT05 (semantic validator) refuses a rule whose response variable is masked by an active interaction. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names the titration rule; its outputs become dose actions checked by P007, and its handover at the ceiling feeds nonresponse checks rather than any predicate directly.

## 19. Executable check
`validate_titration_rule(r)` refuses a rule missing target, step, interval or bounds; refuses an interval shorter than the profile's minimum for the drug's half-life; refuses a ceiling with no handover; and refuses heart rate as the sole response variable for a haemodynamic titration.

## 20. Falsifier
If titration by this rule produced no more time in the target range than fixed dosing, or produced sustained oscillation in patients whose response time is within the declared bounds, the rule's step and interval would be wrong.

## 21. Competency questions
- What is the target, step, interval and ceiling for this titrated drug?
- Is the current step justified by the response since the last change?
- When does titration hand over to escalation?

## 22. Axiom bindings
- A04 Targeted regulation: the regulated variable references a target.
- A05 Action is not success: titrating to target does not show the underlying goal is met.
- A34 Semantic determinacy: the rule is deterministically executable.
- A43 Unit compatibility: targets, readings and steps use compatible units.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0409.
- S2: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Smith MD and Maani CV, Norepinephrine, StatPearls, NCBI Bookshelf NBK537259, Treasure Island (FL): StatPearls Publishing; update year to confirm.
- S4: Raschke RA, Reilly BM, Guidry JR, Fontana JR and Srinivas S, 1993, The weight-based heparin dosing nomogram compared with a "standard care" nomogram: a randomized controlled trial, Annals of Internal Medicine 119(9):874 to 881.
- S5: Asfar P, Meziani F, Hamel JF et al., 2014, High versus low blood-pressure target in patients with septic shock, New England Journal of Medicine 370(17):1583 to 1593.
- S6: Lamontagne F, Richards-Belle A, Thomas K et al., 2020, Effect of reduced exposure to vasopressors on 90-day mortality in older critically ill patients with vasodilatory hypotension: a randomized clinical trial, JAMA 323(10):938 to 949.
- S7: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapter on pharmacokinetics; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the why_needed draft [S1, high] is right that target-driven dosing did not fit BCSO:0141. The noradrenaline step size is protocol-specific and no sourced value is given; a profile must declare it. Elimination half-life BCSO:0578 sets the drug's own lag but the response variable may have a longer one (lactate); the record notes both. Wanted link: De-escalation BCSO:0415 and Weaning BCSO:0442 (Tier 2) as phases governed by the same rule (BCSOR:109 has phase, Tier 2). Relation wished for: "hands over to" from a rule's ceiling to an escalation criterion.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
