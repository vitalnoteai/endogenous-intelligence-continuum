---
id: BCSO:0325
label: Maintenance cost
module: M04
parent: BCSO:0052
constraints: A06, A42, A53
predicates: none
links:
  - BCSOR:113 BCSO:0020 | defined against: the demand is that of staying inside the viability envelope with no external work
  - BCSOR:077 BCSO:0240 | the quantity kind is power (energy per unit time) or resource per unit time
  - BCSOR:097 BCSO:0732 | maintenance and growth draw on one budget: what maintenance takes is unavailable for growth
  - BCSOR:102 BCSO:0099 | indicated by: basal metabolic rate measured under standard conditions is the clinical indicator
---
# BCSO:0325 Maintenance cost

## 1. Identity
ID BCSO:0325, label Maintenance cost, module M04 Resource, Capacity & Reserve, RC-3.0 parent BCSO:0052 Demand. Tier 2.
Definition (RC-3.0 additions): "The resource consumption required to sustain a system in its viable state in the absence of external work."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A quality: a required rate imposed on the system by its own upkeep. Parent Demand (BCSO:0052) fits: it is the baseline component of demand. The definition says "consumption", but what is meant is the required rate, not the realized consumption (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: basal metabolic rate in humans [S1, moderate]; the maintenance energy coefficient of bacteria in culture [S2, high]; idle power of a server.
- Consumption BCSO:0055: realized use; maintenance cost is the required floor.
- Demand BCSO:0052 (parent): includes work-driven demand above the floor.
- Load BCSO:0053: imposed external work; maintenance cost excludes it.
- Allocation trade-off BCSO:0322: maintenance competes with growth and reproduction for one budget.

## 4. Necessary conditions
- A system in a viable state.
- No external work (resting, post-absorptive, thermoneutral for BMR).
- A required rate: below it, the system drifts out of its viable state.

## 5. Required attributes
- `system_ref`, `conditions` (rest, fasting, temperature), `rate` with quantity kind and unit (A42), `measurement_method`, `scale` (A53), `time`.

## 6. Connections
- is_a BCSO:0052 Demand (RC-3.0 parent).
- defined against (BCSOR:113) BCSO:0020 Viability envelope: the state maintained.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: power.
- coupled to (BCSOR:097) BCSO:0732 Growth: shared budget [S2, high].
- indicated by (BCSOR:102) BCSO:0099 Indicator: basal metabolic rate.

## 7. Domain profile bindings
Not warranted: basal metabolic rate has laboratory codes, but the class is broader than that one measure and no profile binds it.

## 8. Physiological exemplar
Basal metabolic rate in an average 70 kg man is about 65 to 70 kcal per hour [S1, moderate], most of it used for ion pumping, protein turnover and the work of heart and breathing at rest. Fever raises metabolic rate and therefore maintenance cost; in shock, the maintenance cost of vital organs is what falling oxygen delivery fails to meet. [authoring judgment]

## 9. Failure and pathophysiology
When supply falls below maintenance cost, the system runs down reserves and then fails to maintain gradients and structure (ischaemic cell injury). Reasoning errors: setting a supply target from activity demand alone, forgetting the floor; or treating a hypometabolic state (hypothermia) as recovery. [authoring judgment]

## 10. Observables and measurement
Indirect calorimetry (oxygen consumption, carbon dioxide production) under basal conditions; units kcal/h, W or mL O2/min [S1, high]. Predictive equations are population estimates with individual error. [authoring judgment]

## 11. Temporal behaviour
Continuous; changes with temperature, thyroid state, age and illness over hours to months [S1, high].

## 12. Clinical reasoning use
Question: what is the minimum supply this system needs at rest? It sets nutrition and oxygen-delivery floors; ignoring it misreads a low but adequate supply or a low metabolic rate as health. [authoring judgment]

## 13. Intervention and pharmacological evidence
Targeted temperature management lowers metabolic rate and thus maintenance cost of the brain after cardiac arrest; the benefit of specific temperature targets remains debated [Evidence: mechanistic] [authoring judgment].

## 14. Non-biological realization
Idle power and compute overhead of keeping a model, service or replica alive (heartbeats, memory refresh, monitoring) with no requests served. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Pirt partition of substrate use: q = μ / Y_max + m, where q is specific consumption rate, μ growth rate, Y_max maximal yield and m the maintenance coefficient; maintenance cost is m (μ = 0) [S2, high]. Viability requires supply S(t) ≥ m over the horizon, or reserve drawdown ∫(m − S) dt ≤ R.

## 16. Parameters and ranges
- basal metabolic rate, average 70 kg man | BMR_70kg | 65 to 70 | kcal/h | [S1, moderate]
- maintenance coefficient | m | form: substrate or energy per unit biomass per unit time, organism-specific | g substrate per g biomass per h | [S2, high]

## 17. Computational realization
A `MaintenanceFloor` attached to a system profile: the minimum resource rate under declared conditions. RT11 (monitor) compares supply against floor plus active demand; RT08 (planner) never allocates below the floor without a declared reserve drawdown; RT04 (type and unit checker) enforces power units. [authoring judgment]

## 18. Predicate roles
No predicate names this class. It sets the floor term in P001 Viable (CriticalResourcesAboveFloor) and the demand baseline for P005 ReserveAdequate. [authoring judgment]

## 19. Executable check
`maintenance_floor(system, conditions)` refuses a value without stated conditions or unit, refuses a value measured during external work as maintenance cost, and refuses a supply plan below the floor with no declared reserve.

## 20. Falsifier
If a system stayed viable indefinitely with supply below its measured maintenance cost and no reserve drawdown, the measured value was not the maintenance cost.

## 21. Competency questions
- What resource rate must this system receive at rest to stay viable?
- How much of current demand is maintenance and how much is work?

## 22. Axiom bindings
- A06 Reserve contextuality: reserve is judged against demand including the maintenance floor.
- A42 Measurement determinacy: conditions, unit and method are required.
- A53 Scale binding: cell, organ and whole-body maintenance costs differ and do not sum without a model.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; energetics and metabolic rate (chapter and page to confirm).
- S2: Pirt SJ, 1965, The maintenance energy of bacteria in growing cultures, Proceedings of the Royal Society B 163(991):224 to 231.

## 24. Known gaps and limitations
Release finding: the definition says "resource consumption" but the parent is Demand (a required rate); realized consumption belongs to BCSO:0055. Read as "required consumption". The boundary of "external work" is profile-dependent (the heart's work is internal for the organism, external for the heart).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
