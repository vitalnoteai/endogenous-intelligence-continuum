---
id: BCSO:0057
label: Resource deficit
module: M04
parent: Quality
constraints: A03, A12
predicates: none
links:
  - BCSOR:028 BCSO:0095 | manifests as: an oxygen deficit manifests as rising lactate and base deficit
  - BCSOR:037 BCSO:0126 | has severity: a deficit is graded by severity
  - BCSOR:025 BCSO:0026 | contributes to: a sustained deficit contributes to functional loss
---
# BCSO:0057 Resource deficit

## 1. Identity
ID BCSO:0057, label Resource deficit, module M04 Resource, Capacity & Reserve, RC-3.0 parent Quality.
RC-3.0 definition: "Difference between required and available resource under a stated demand and time horizon."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relational quality: required minus available, under a stated demand and horizon. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
- Demand BCSO:0052: the requirement alone.
- Functional loss BCSO:0026: lost function; a deficit can be fully compensated with no functional loss yet.
- Recovery debt BCSO:0171: the accumulated obligation to repair; an oxygen deficit integrated over time becomes oxygen debt.
- Residual deficit BCSO:0161: what remains after recovery.
- Manifestation BCSO:0095: lactate is a manifestation, not the deficit (A03).

## 4. Necessary conditions
- A stated demand.
- A stated available resource.
- A time horizon.

## 5. Required attributes
- `resource_ref`, `demand_ref`, `available`, `value` with unit, `horizon`, `time`, `uncertainty` (A12).

## 6. Connections
- is_a Quality (release parent, upper level).
- manifests as (BCSOR:028) BCSO:0095 Manifestation: lactate above 2 mmol/L and a worsening base deficit.
- has severity (BCSOR:037) BCSO:0126 Severity: ATLS haemorrhage classes grade blood volume deficit.
- contributes to (BCSOR:025) BCSO:0026 Functional loss: sustained oxygen deficit contributes to organ dysfunction.
- Incoming: Demand BCSO:0052 and Consumption BCSO:0055 contribute to it.

## 7. Domain profile bindings
Not warranted: Resource deficit is neutral; specific deficits such as base deficit or blood volume deficit are coded in physiology domain profiles.

## 8. Physiological exemplar
Blood volume deficit graded by ATLS: class I up to 15 percent, class II 15 to 30, class III 31 to 40, class IV above 40 percent of blood volume [S1, high]. Oxygen deficit when delivery falls below the critical level, estimated at about 3.8 (septic) and 4.5 (nonseptic) mL/kg/min, around 4, in critically ill humans during withdrawal of life support, so that consumption becomes supply-dependent [S2, low]. In canine haemorrhagic shock models, accumulated oxygen debt correlates with lactate and base deficit and predicts mortality [S3, moderate].

## 9. Failure and pathophysiology
A deficit that persists or grows beyond compensatory capacity leads to decompensation and organ dysfunction [S1, high] [S3, moderate]. Reasoning failures: treating a normal lactate as zero deficit early in a bleed (lactate lags), and treating a missing lactate as normal (A12). [authoring judgment]

## 10. Observables and measurement
Lactate (mmol/L) and base deficit (mmol/L) from blood gas analysis as proxies for oxygen deficit; estimated blood loss (mL) for volume deficit, which is notoriously inaccurate [S1, high] [S4, moderate].

## 11. Temporal behaviour
A deficit rate integrates into debt over time; lactate and base deficit lag the onset of hypoperfusion by minutes and clear over hours after correction [authoring judgment].

## 12. Clinical reasoning use
"How much is missing, of what, over what horizon?" Base deficit grades help predict transfusion need in trauma. Ignoring the horizon confuses a small deficit that will grow with one that is stable. [authoring judgment]

## 13. Intervention and pharmacological evidence
Base deficit-based classes of hypovolaemic shock have been proposed to predict transfusion requirement better than vital signs alone [Evidence: observational] [S4, moderate].

## 14. Non-biological realization
Generation shortfall against forecast load, triggering load shedding [authoring judgment]. Mapping kind: identity/reuse; TM0.

## 15. Mathematical representation
Δ(t; H) = D(t; H) − S_avail(t; H), deficit when Δ > 0; accumulated debt B(t) = ∫ max(0, Δ(τ)) dτ.

## 16. Parameters and ranges
- ATLS class II blood loss | L_II | 15 to 30 | percent of blood volume | [S1, high]
- ATLS class III blood loss | L_III | 31 to 40 | percent of blood volume | [S1, high]
- base deficit class boundaries | BD | 2, 6 and 10 | mmol/L | [S4, moderate]
- lactate flag for hypoperfusion | Lac | above 2 | mmol/L | [S5, high]

## 17. Computational realization
A derived value computed by RT05 (semantic validator) from demand and available resource, carrying uncertainty; an UNKNOWN deficit stays UNKNOWN and is never coerced to zero (A12). RT11 (monitor) tracks it over time and integrates it into debt. [authoring judgment]

## 18. Predicate roles
No release predicate names Resource deficit. P002 Compensated uses DeficitPersists(Z_t), which reads a deficit, and P001 Viable uses CriticalResourcesAboveFloor [S6, high]. [authoring judgment]

## 19. Executable check
`deficit(demand, available, horizon)` refuses a deficit with no horizon or no demand, refuses an observed lactate substituted as the deficit itself, and refuses a missing input being treated as zero.

## 20. Falsifier
If correcting the declared deficit does not change its manifestations (lactate, base deficit) or the trajectory toward functional loss, the deficit was misidentified.

## 21. Competency questions
- Which resource is in deficit, by how much, and over what horizon?
- Is the deficit growing, stable or being repaid?

## 22. Axiom bindings
- A03 Observation-state separation: lactate and base deficit are observations, not the deficit.
- A12 Uncertainty explicitness: an unknown deficit is not collapsed into zero.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, shock chapter (page not verified); verified 2026-12-18.
- S2: Ronco JJ et al., 1993, Identification of the critical oxygen delivery for anaerobic metabolism in critically ill septic and nonseptic humans, JAMA 270(14):1724-1730, doi:10.1001/jama.1993.03510140084034; critical DO2 3.8 ± 1.5 (septic) and 4.5 ± 1.3 (nonseptic) mL/min/kg, critical extraction ratio 0.61 and 0.59, n = 18 during withdrawal of life support; verified 2026-12-18.
- S3: Dunham CM et al., 1991, Oxygen debt and metabolic acidemia as quantitative predictors of mortality and the severity of the ischemic insult in hemorrhagic shock, Critical Care Medicine 19(2):231-243, doi:10.1097/00003246-199102000-00020 (canine model); verified 2026-12-18.
- S4: Mutschler M et al., 2013, Renaissance of base deficit for the initial assessment of trauma patients: a base deficit-based classification for hypovolemic shock developed on data from 16,305 patients derived from the TraumaRegister DGU, Critical Care 17(2):R42.
- S5: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001 and P002.

## 24. Known gaps and limitations
P002 DeficitPersists uses "deficit" in the sense of dysfunction, not resource deficit; the RC-2.2 core, carried into RC-3.0 does not say whether they are the same. The ATLS class boundaries are teaching categories, not validated thresholds.
Source check 2026-12-18: S3 (Dunham 1991) is a canine model and its abstract does not address the time lag of lactate and base deficit; that claim is now authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
