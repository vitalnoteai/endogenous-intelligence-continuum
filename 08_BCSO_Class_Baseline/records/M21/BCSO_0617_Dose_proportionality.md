---
id: BCSO:0617
label: Dose proportionality
module: M21
parent: System quality
constraints: A31, A45, A56
predicates: none
links:
  - BCSOR:117 BCSO:0576 | quality of: proportionality inheres in an agent's disposition process within a system over a dose range
  - BCSOR:066 BCSO:0213 | the property holds only across the declared dose range
  - BCSOR:033 BCSO:0590 | a proportionality claim conflicts with capacity-limited kinetics over the same range
---
# BCSO:0617 Dose proportionality

## 1. Identity
ID BCSO:0617, label Dose proportionality, module M21 Pharmacokinetics & Exposure, parent System quality (RC-3.0 Tier 3 addition).
Definition: "Property that exposure metrics scale proportionally with dose across a declared range."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A quality of the system-agent pairing (its disposition) over a dose range. Parent System quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the property for one agent, metric, population and dose range: AUC proportional to dose for an agent over 10 to 100 mg in adults.
- Capacity-limited kinetics BCSO:0590: more-than-proportional rise; the contrary case.
- Target-mediated disposition BCSO:0627: also non-proportional, often less-than-proportional exposure at low doses.
- Kinetic order BCSO:0602: first-order elimination implies proportionality, but saturable absorption or binding can break it even when elimination is first order. [S1, high]
- Dose-response linearity: a pharmacodynamic property; exposure can be proportional while response is not.

## 4. Necessary conditions
- A declared dose range and exposure metric.
- Exposure normalized to dose constant across the range within declared limits.

## 5. Required attributes
- `agent_ref`, `metric`, `dose_range`, `population_ref`, `route`, `beta` (power-model slope) with CI, `criterion`.

## 6. Connections
- is_a System quality (parent).
- quality of (BCSOR:117) BCSO:0576 Agent disposition process.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the dose range.
- conflicts with (BCSOR:033) BCSO:0590 Capacity-limited kinetics.

## 7. Domain profile bindings
Not warranted: dose proportionality is a study conclusion without a clean code in clinical or PK parameter terminologies.

## 8. Physiological exemplar
Noradrenaline at clinical infusion rates is treated with a single clearance, which implies steady-state concentration proportional to infusion rate (C_ss = R/CL) [S3, high] [authoring judgment]. Phenytoin is the counterexample: levels rise more than proportionally in the therapeutic range [S1, high].

## 9. Failure and pathophysiology
Assuming proportionality outside the tested range leads to toxicity with saturable agents or under-exposure with saturable absorption. In shock, proportionality may hold while clearance itself changes, so the proportionality constant moves. [authoring judgment]

## 10. Observables and measurement
Power model ln(metric) = ln(a) + beta·ln(dose); proportionality is concluded if the 90 percent CI of beta lies within 1 + ln(0.80)/ln(r) to 1 + ln(1.25)/ln(r), with r the ratio of highest to lowest dose [S2, high].

## 11. Temporal behaviour
Assessed at single dose or at steady state; time-dependent kinetics (auto-induction) can break proportionality over repeated dosing. [authoring judgment]

## 12. Clinical reasoning use
Question: will doubling the dose double exposure? Simple dose arithmetic depends on it; ignoring its absence causes toxicity after modest increments [S1, high].

## 13. Intervention and pharmacological evidence
Proportional dose scaling within the label's tested range is standard practice; outside it, levels are monitored [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
Linear scaling of resource load with request size within a regime, failing once a cache or connection pool saturates. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Metric = a·Dose^beta; proportional if beta = 1. Acceptance interval for beta at limits (theta_L, theta_H) and dose ratio r: [1 + ln(theta_L)/ln(r), 1 + ln(theta_H)/ln(r)]. [S2, high]

## 16. Parameters and ranges
- power-model slope for proportional exposure | beta_DP | 1 | dimensionless | [S2, high]
- equivalence limits used for the slope criterion | theta_DP | 0.80 to 1.25 | ratio | [S2, high]
- dose-normalized exposure | AUC_per_dose | AUC/Dose | h/L | [S1, high]

## 17. Computational realization
A `ProportionalityClaim{agent, metric, range, beta, ci}`. RT07 permits linear dose scaling only inside the range; RT05 refuses linear scaling outside it or for agents tagged capacity-limited (A31, A56). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It conditions P007 ActionAdmissible for a dose increase computed by proportion. [authoring judgment]

## 19. Executable check
`scale_dose(target, current_dose, current_metric)` refuses when the new dose lies outside the declared range, refuses when the agent is tagged capacity-limited or target-mediated, and refuses when the slope CI is missing.

## 20. Falsifier
If steady-state exposure of an agent declared proportional over a range rose by clearly more than the dose ratio between the ends of that range, the claim would be wrong.

## 21. Competency questions
- Is this agent dose proportional over the range I plan to use?
- Is linear dose arithmetic valid for this patient's planned increase?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the dose range is declared.
- A45 Reference contextuality: metric, population and route are named.
- A56 Regime awareness: proportional and saturating regimes are distinguished.

## 23. Source register
- S1: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S2: Smith BP, Vandenhende FR, DeSante KA et al., 2000, Confidence interval criteria for assessment of dose proportionality, Pharmaceutical Research 17(10):1278 to 1283.
- S3: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.

## 24. Known gaps and limitations
Release finding: the definition fixes proportionality; less-than- and more-than-proportional behaviour have no named quality, only the capacity-limited and target-mediated classes that explain them. Relation wished for: "requires precondition" from Dose adjustment (BCSO:0401) to this quality cannot be added from here (BCSOR:041 has an intervention as domain). Whether noradrenaline remains proportional at high rates in shock is not settled by the cited sources.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
