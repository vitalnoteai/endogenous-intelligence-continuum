---
id: BCSO:0590
label: Capacity-limited kinetics
module: M21
parent: BCSO:0602
constraints: A31, A39, A43
predicates: none
links:
  - BCSOR:103 BCSO:0597 | is about: the classification describes elimination whose rate approaches a maximum as concentration rises
  - BCSOR:103 BCSO:0072 | is about: the kinetics arise from saturation of an elimination or transport pathway
  - BCSOR:103 BCSO:0577 | is about: clearance becomes concentration-dependent, so a single clearance value is invalid
  - BCSOR:066 BCSO:0213 | linear (first-order) approximations hold only well below Km; this is the declared validity limit
  - BCSOR:098 BCSO:0288 | capacity-limited kinetics carries the hazard of disproportionate exposure rise after small dose increases
---
# BCSO:0590 Capacity-limited kinetics

## 1. Identity
ID BCSO:0590, label Capacity-limited kinetics, module M21 Pharmacokinetics & Exposure, parent BCSO:0602 Kinetic order (RC-3.0 Tier 2 addition).
Definition: "Kinetics in which elimination or transport rate approaches a maximum as concentration rises (Michaelis-Menten), making clearance concentration-dependent."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
Read under its parent, an information content entity: a classification of an agent's elimination or transport kinetics as saturable (mixed order, approaching zero order at high concentration). The definition's wording ("kinetics in which ...") reads as a regime of a process; this record follows the parent. [authoring judgment]

## 3. Scope and distinctions
An instance is the declaration that one agent's elimination (or one transport step) in one population follows Michaelis-Menten kinetics over the concentrations of interest: phenytoin in adults at therapeutic levels.
- Kinetic order BCSO:0602 (parent): first or zero order; capacity-limited kinetics moves from first toward zero order as concentration rises.
- Clearance BCSO:0577: assumes linearity; under capacity limitation it is a function of concentration.
- Saturation BCSO:0072: the system state of a limited pathway; this class is the kinetic description of that state for agent disposition.
- Target-mediated disposition BCSO:0627 (Tier 3): nonlinearity from target binding, a child of this class.
- Flow-limited clearance: depends on organ blood flow, not enzyme capacity.

## 4. Necessary conditions
- A pathway with a finite maximum rate (Vmax).
- Concentrations in a range where C is not negligible relative to Km.
- Exposure that rises more than proportionally with dose rate in that range.

## 5. Required attributes
- `agent_ref`, `pathway`, `Vmax` (amount per time), `Km` (concentration), `concentration_range`, `population_ref`, `regime`, `assay_basis` (total or unbound).

## 6. Connections
- is_a BCSO:0602 Kinetic order (parent).
- is about (BCSOR:103) BCSO:0597 Elimination, (BCSOR:103) BCSO:0072 Saturation and (BCSOR:103) BCSO:0577 Clearance.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the concentration range where a linear model fails.
- has hazard (BCSOR:098) BCSO:0288 Hazard.

## 7. Domain profile bindings
Not warranted: capacity-limited kinetics is a model classification with no clean code in clinical or PK terminologies.

## 8. Physiological exemplar
Phenytoin: elimination is saturable at therapeutic concentrations, so small dose increases can produce large rises in serum level; the usual total serum target is 10 to 20 mg/L [S1, high] [S2, high]. Ethanol elimination approaches zero order at intoxicating concentrations [S2, high]. Noradrenaline neuronal uptake is a saturable transport step, but at clinical infusion rates its plasma kinetics are treated as linear (one clearance value) in the label [S3, high] [authoring judgment].

## 9. Failure and pathophysiology
A dose increase planned with linear arithmetic produces toxicity (phenytoin nystagmus, ataxia); half-life lengthens as concentration rises, so washout takes longer than predicted [S1, high] [S2, high]. Reduced Vmax (enzyme inhibition, liver disease) moves the saturation threshold down. The reasoning failure is scaling a dose proportionally for a saturable drug. [authoring judgment]

## 10. Observables and measurement
Steady-state levels at two or more dose rates fitted to Vmax and Km; concentration-dependent apparent half-life; dose-normalized AUC rising with dose [S2, high].

## 11. Temporal behaviour
Time to steady state lengthens as the dose rate approaches Vmax and becomes very long near saturation; decline after stopping is roughly linear (zero order) at high concentration and exponential at low concentration [S2, high].

## 12. Clinical reasoning use
Question: will doubling the dose double the exposure? Ignoring capacity limitation leads to toxicity after modest increments and to misleading half-life estimates. [authoring judgment] Phenytoin dose changes are made in small steps with level monitoring [S1, high].

## 13. Intervention and pharmacological evidence
Small dose increments and therapeutic drug monitoring for phenytoin are label recommendations [Evidence: guideline] [S1, high]. Model-based Vmax and Km estimation from two steady-state levels is standard PK practice [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
A processing pool with a throughput ceiling: a garbage collector or moderation queue that clears items in proportion to load until it saturates, after which backlog grows nonlinearly with arrival rate. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
dC/dt = R/V − Vmax·C/(V·(Km + C)). Concentration-dependent clearance CL(C) = Vmax/(Km + C). Steady state under dose rate R below Vmax: Css = Km·R/(Vmax − R); no steady state when R ≥ Vmax. Limits: first order with CL = Vmax/Km when C is much less than Km; zero order at rate Vmax when C is much greater than Km. [S2, high]

## 16. Parameters and ranges
- maximum elimination rate | Vmax | agent- and patient-specific | mg/day | [S2, high]
- concentration at half-maximal elimination rate | Km | agent- and patient-specific | mg/L | [S2, high]
- concentration-dependent clearance | CL_C | Vmax/(Km + C) | L/day | [S2, high]
- phenytoin usual total serum target range | C_target_phenytoin | 10 to 20 | mg/L | [S1, high]

## 17. Computational realization
A `KineticOrder(kind=capacity_limited)` tag on an agent's elimination model with Vmax, Km and the valid range. RT07 (reasoning engine) switches to the nonlinear equation and refuses linear dose scaling; RT05 (semantic validator) refuses a single clearance or half-life for the agent in the nonlinear range (A31) and flags parameters from a different population (A39); RT04 (type and unit checker) enforces matching units of Vmax and R (A43). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It qualifies the exposure predictions used by P017 ReassessmentRequired and the safety checks of P007 ActionAdmissible for dose increases. [authoring judgment]

## 19. Executable check
`nonlinear_css(R, Vmax, Km)` refuses R at or above Vmax (no steady state), refuses linear dose scaling for an agent tagged capacity-limited, and refuses Km and C in different units.

## 20. Falsifier
If steady-state phenytoin levels in the same patients rose in direct proportion to dose rate across the therapeutic range, the capacity-limited classification of that exemplar would be wrong.

## 21. Competency questions
- Is this agent's elimination saturable at the concentrations reached?
- What level will a given dose increase produce, given Vmax and Km?
- How long will washout take from a toxic level?

## 22. Axiom bindings
- A31 Boundary-condition obligation: linear clearance has a declared validity limit, the concentration range well below Km.
- A39 Model-error allowance: Vmax and Km vary between patients and fall with inhibition or liver disease.
- A43 Unit compatibility: Vmax and dose rate, Km and concentration, must share units.

## 23. Source register
- S1: Pfizer (Parke-Davis), DILANTIN (phenytoin) US prescribing information, dosage and clinical pharmacology sections (revision to confirm).
- S2: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S3: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.

## 24. Known gaps and limitations
Release finding: the definition reads as a process regime ("kinetics in which ...") while the parent Kinetic order is an information content entity (a classification); the record follows the parent, but the class name and definition should say "classification of kinetics as ...". Under the parent's own definition (first or zero order), capacity-limited kinetics is neither: it is mixed order, so Kinetic order needs a third value. Whether noradrenaline kinetics become nonlinear at high infusion rates in shock is not settled by the sources cited here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
