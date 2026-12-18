---
id: BCSO:0056
label: Replenishment
module: M04
parent: Process
constraints: A02, A06
predicates: none
links:
  - BCSOR:017 BCSO:0047 | replenishes: replenishment refills a depleted pool
  - BCSOR:017 BCSO:0050 | replenishes: replenishment restores reserve
  - BCSOR:071 BCSO:0227 | has latency: each replenishment route has a delay before it adds resource
  - BCSOR:015 BCSO:0046 | consumes: replenishment itself uses resources such as iron, protein and energy
  - BCSOR:018 BCSO:0048 | constrained by: replenishment rate is limited by the capacity of the producing process
---
# BCSO:0056 Replenishment

## 1. Identity
ID BCSO:0056, label Replenishment, module M04 Resource, Capacity & Reserve, RC-3.0 parent Process.
RC-3.0 definition: "Restoration or addition of a depleted resource or reserve."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process, endogenous (erythropoiesis, transcapillary refill, hepatic synthesis) or external (transfusion). Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
- Consumption BCSO:0055: the opposite flow.
- Reserve mobilization BCSO:0068: moving existing reserve into use; replenishment adds to what exists. Test: does the total increase, or only its location?
- Recovery process BCSO:0157: restoring state and function; replenishment restores a resource, which is one part of recovery.
- Compensation BCSO:0065: preserves function despite a deficit; transcapillary refill is both compensatory (restores volume during the bleed) and replenishing.

## 4. Necessary conditions
- A depleted resource or reserve.
- A process that adds to it over an interval.

## 5. Required attributes
- `target_pool_ref` or `reserve_ref`, `route` (endogenous or external), `rate` with unit, `latency`, `interval` (A02), `inputs_consumed[]`, `capacity_ref`.

## 6. Connections
- is_a Process (release parent, upper level).
- replenishes (BCSOR:017) BCSO:0047 Resource pool: transfusion refills the circulating red cell pool.
- replenishes (BCSOR:017) BCSO:0050 Reserve capacity: restoring volume restores cardiac output reserve.
- has latency (BCSOR:071) BCSO:0227 Latency: transfusion acts in minutes, transcapillary refill over hours, erythropoiesis over days.
- consumes (BCSOR:015) BCSO:0046 Resource: erythropoiesis needs iron, folate, vitamin B12 and energy.
- constrained by (BCSOR:018) BCSO:0048 Capacity: marrow production rate has a ceiling.

## 7. Domain profile bindings
Not warranted: Replenishment is a neutral process; transfusion procedures and blood products are coded in clinical domain profiles, not in this class.

## 8. Physiological exemplar
After haemorrhage, interstitial fluid moves into capillaries as hydrostatic pressure falls (transcapillary refill), and renal sodium and water retention under angiotensin II, aldosterone and vasopressin expand plasma volume, restoring it over one to three days; erythropoietin rises within hours and red cell mass returns over weeks [S1, high]. External replenishment by red cells, plasma and platelets acts within minutes [S2, high].

## 9. Failure and pathophysiology
Replenishment fails when its inputs are missing (iron deficiency limits erythropoiesis), when its capacity is impaired (renal failure lowers erythropoietin), or when the wrong resource is added (crystalloid adds volume while diluting haemoglobin and clotting factors) [S1, high] [S3, moderate].

## 10. Observables and measurement
Reticulocyte count (percent or per litre) for erythropoiesis; haemoglobin and fibrinogen after transfusion; fluid balance (mL) for volume [S1, high].

## 11. Temporal behaviour
Each route has a latency and a rate: minutes for transfusion, hours for refill, days for reticulocyte response, weeks for full red cell mass [S1, high].

## 12. Clinical reasoning use
"How fast will this come back, and from where?" Endogenous replenishment is too slow to matter during active bleeding, so external replenishment must bridge the gap. Ignoring latency leads to waiting for a haemoglobin recovery that will take weeks. [authoring judgment]

## 13. Intervention and pharmacological evidence
In critically ill patients, a restrictive red cell transfusion threshold of 7 g/dL was at least as effective as a liberal threshold of 10 g/dL in the TRICC trial, so replenishing to a higher target did not improve outcome [Evidence: RCT] [S4, high]. In bleeding trauma patients, a 1:1:1 plasma:platelet:red cell ratio did not reduce 24-hour or 30-day mortality versus 1:1:2 in PROPPR but achieved haemostasis more often [Evidence: RCT] [S5, high].

## 14. Non-biological realization
Refuelling, inventory restocking, or battery recharging [authoring judgment]. Mapping kind: identity/reuse; TM0.

## 15. Mathematical representation
An inflow s(t) ≥ 0 to stock R with delay τ and ceiling s_max: dR/dt = s(t − τ) − c(t), 0 ≤ s ≤ s_max.

## 16. Parameters and ranges
- plasma volume restoration after haemorrhage | T_pl | about 1 to 3 | days | [S1, high]
- red cell mass restoration | T_rbc | about 3 to 6 | weeks | [S1, high]
- restrictive transfusion threshold, critically ill | Hb_trig | 7 | g/dL | [S4, high]

## 17. Computational realization
A `Flow` record with direction inflow, latency and ceiling, appended to RT06 (event-sourced state store). RT08 (planner) uses latency to decide whether endogenous replenishment can meet the horizon or external replenishment is needed; RT05 (semantic validator) refuses replenishment with no target pool. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Replenishment; it is read only through the replenishment constraint inside P005, which is bound on BCSO:0050 and BCSO:0051.

## 19. Executable check
`replenish(pool, route, rate, latency)` refuses a replenishment with no target pool, no latency, a rate above the declared capacity, or a route that adds a different resource from the one depleted.

## 20. Falsifier
If the declared replenishment route is active and the target pool does not rise after its declared latency (with consumption and loss unchanged), the route or its rate is wrong.

## 21. Competency questions
- Which replenishment routes are active, and when will each start to matter?
- Is the resource being added the one that was depleted?

## 22. Axiom bindings
- A02 State-time binding: replenishment is stated over an interval.
- A06 Reserve contextuality: whether reserve is adequate depends on replenishment within the horizon.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, haemorrhage, renal and red cell chapters (chapter/page not verified); verified 2026-12-18.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, shock chapter (page not verified); verified 2026-12-18.
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S4: Hébert PC et al., 1999, A multicenter, randomized, controlled clinical trial of transfusion requirements in critical care, New England Journal of Medicine 340(6).
- S5: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5).

## 24. Known gaps and limitations
TRICC excluded actively bleeding patients, so its threshold does not transfer to haemorrhage without a transport argument. The overlap between compensation and replenishment (transcapillary refill) has no release relation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
