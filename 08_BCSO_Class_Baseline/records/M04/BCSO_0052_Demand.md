---
id: BCSO:0052
label: Demand
module: M04
parent: Quality
constraints: A01, A43
predicates: none
links:
  - BCSOR:025 BCSO:0053 | contributes to: demand imposed on a component becomes realized load
  - BCSOR:025 BCSO:0057 | contributes to: demand above available resource produces a deficit
  - BCSOR:027 BCSO:0062 | moderated by: stressors such as fever, pain and injury raise demand
---
# BCSO:0052 Demand

## 1. Identity
ID BCSO:0052, label Demand, module M04 Resource, Capacity & Reserve, RC-3.0 parent Quality.
RC-3.0 definition: "Required rate or quantity of work, resource, or function imposed on the system."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of the system's situation: a requirement, not an achieved rate. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
- Load BCSO:0053: the realized burden; demand is what is required. Test: is it what the tissues need, or what the heart is actually doing?
- Consumption BCSO:0055: the process of using a resource; when supply is inadequate, consumption falls below demand.
- Resource deficit BCSO:0057: demand minus available supply.
- Capacity BCSO:0048: the ceiling; demand can exceed it.

## 4. Necessary conditions
- A requiring function or process.
- A rate or quantity in a declared unit over a declared interval.

## 5. Required attributes
- `function_ref`, `resource_ref` or `work_kind`, `rate` with `unit` (A43), `interval`, `context_ref` (A01), `source` (metabolic, imposed, anticipated).

## 6. Connections
- is_a Quality (release parent, upper level).
- contributes to (BCSOR:025) BCSO:0053 Load: tissue oxygen demand sets the cardiac output the heart must deliver.
- contributes to (BCSOR:025) BCSO:0057 Resource deficit: when oxygen demand exceeds delivery, an oxygen deficit accrues.
- moderated by (BCSOR:027) BCSO:0062 Stressor: fever, shivering, sepsis and injury raise metabolic demand.
- Incoming: Allostatic adaptation BCSO:0040 responds to demand; Reserve capacity BCSO:0050 is moderated by it.

## 7. Domain profile bindings
Not warranted: Demand is domain-neutral; specific demands such as oxygen consumption have codes in a physiology profile, not this class.

## 8. Physiological exemplar
Resting whole-body oxygen demand is about 250 mL/min in an adult, about 3.5 mL/kg/min [S1, high]. Demand rises with fever, roughly 10 percent per degree Celsius, with shivering, and with the inflammatory response to injury [S1, moderate].

## 9. Failure and pathophysiology
Demand that rises while supply falls (shivering in a cold, bleeding patient) widens the deficit from both sides [S2, high]. The reasoning failure is equating measured oxygen consumption with demand: when delivery is supply-limited, consumption falls below demand and looks reassuringly low. [authoring judgment]

## 10. Observables and measurement
Oxygen consumption by indirect calorimetry or Fick (mL/min) approximates demand only when delivery is adequate; core temperature and shivering are proxies for raised demand [S1, high].

## 11. Temporal behaviour
Demand can change within minutes (shivering, agitation, seizures) or over days (hypermetabolism after injury). [authoring judgment]

## 12. Clinical reasoning use
"What does this patient need, as opposed to what they are getting?" Keeping a bleeding patient warm and treating pain lowers demand, which buys reserve. Ignoring demand treats supply as the only lever. [authoring judgment]

## 13. Intervention and pharmacological evidence
Active warming to prevent hypothermia is standard in trauma care, partly to avoid the oxygen cost of shivering and the coagulopathy of hypothermia [Evidence: guideline] [S2, high] [S3, moderate].

## 14. Non-biological realization
Electrical load demand on a grid, forecast and real-time [authoring judgment]. Mapping kind: identity/reuse; TM0.

## 15. Mathematical representation
D(t) ≥ 0 in units of the resource or work rate, over interval T; deficit when D(t) > S_avail(t). Demand can be decomposed into baseline plus increments: D = D_0 + Σ ΔD_k.

## 16. Parameters and ranges
- resting oxygen demand, adult | VO2_rest | about 3 to 4 | mL/kg/min | [S1, high]
- fever increment in metabolic rate | ΔD_T | about 10 | percent per °C | [S1, moderate]

## 17. Computational realization
A `Demand` value per function and resource in RT06 (event-sourced state store). RT04 (type and unit checker) refuses comparison with capacity or supply in incompatible units; RT05 (semantic validator) refuses to compute reserve or deficit without a declared demand. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes Demand as a named input; it enters P003 and P005 only through reserve, which is bound in BCSO:0050.

## 19. Executable check
`demand(function, resource, t)` refuses a demand without unit or interval, and refuses substituting measured consumption for demand when delivery is flagged supply-limited.

## 20. Falsifier
If raising the declared demand (for example by fever) does not increase the realized load or the deficit when supply is fixed, the demand estimate is not the requirement it claims to be.

## 21. Competency questions
- What oxygen delivery does this patient require now, and how is that changing?
- Is measured consumption equal to demand, or supply-limited?

## 22. Axiom bindings
- A01 Contextualized identity: demand is stated for a function and context.
- A43 Unit compatibility: demand is compared with supply and capacity only in compatible units.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, metabolism and temperature regulation chapters (chapter/page not verified); verified 2026-12-18.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, shock chapter (page not verified); verified 2026-12-18.
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.

## 24. Known gaps and limitations
Demand is often unobservable in the very conditions where it matters (supply limitation). The RC-2.2 core, carried into RC-3.0 has no relation from a demand to the function that imposes it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
