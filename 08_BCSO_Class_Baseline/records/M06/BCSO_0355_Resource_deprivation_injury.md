---
id: BCSO:0355
label: Resource-deprivation injury
module: M06
parent: BCSO:0343
constraints: A03, A06, A36, A53
predicates: none
links:
  - BCSOR:044 BCSO:0057 | follows: injury follows a resource deficit, such as oxygen delivery below demand in shock
  - BCSOR:027 BCSO:0050 | the time to injury is moderated by reserve capacity (stored ATP, glycogen, oxygen content)
  - BCSOR:027 BCSO:0052 | the time to injury is moderated by demand; high metabolic demand shortens tolerance
  - BCSOR:024 BCSO:0342 | resource-deprivation injury causes damage, such as myocyte necrosis or acute tubular necrosis
  - BCSOR:102 BCSO:0191 | indicated by: lactate rises when oxygen delivery falls below the critical level for aerobic metabolism
  - BCSOR:044 BCSO:0344 | precedes: deprivation injury precedes restoration injury when supply is restored after a prolonged deficit
  - BCSOR:025 BCSO:0353 | deprivation injury in several organs contributes to multiple subsystem dysfunction
  - BCSOR:126 BCSO:0135 | counteracted by: a corrective intervention that restores delivery (reperfusion, transfusion, glucose)
---
# BCSO:0355 Resource-deprivation injury

## 1. Identity
ID BCSO:0355, label Resource-deprivation injury, module M06 Dysfunction & Pathology, release parent BCSO:0343 Injury, tier 2.
Release definition (RC-3.0 draft): "Injury caused by delivery of a required resource falling below demand for longer than reserve permits."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process: injury whose stressor is a supply shortfall. Parent Injury BCSO:0343 fits: the shortfall, once reserve is used, exceeds the component's tolerance and produces damage. [authoring judgment]

## 3. Scope and distinctions
An instance names the resource, the component, delivery and demand over time, the reserve, and the damage produced. Ischaemia, hypoxaemic injury and neuroglycopenic injury are instances.
- Resource deficit BCSO:0057: the shortfall itself, reversible by replenishment. Test: has damage occurred? A deficit corrected within reserve leaves no damage.
- Toxic injury BCSO:0356: damage from an agent's interaction. Test: carbon monoxide or cyanide injure by blocking oxygen use, which is toxic injury even though the cellular result resembles hypoxia.
- Restoration injury BCSO:0344: damage caused by the restoring. Test: did the damage occur during the deficit or at its correction?
- Resource hijacking BCSO:0354: one cause of deprivation; deprivation is the injury mechanism.

## 4. Necessary conditions
- A required resource with declared demand.
- Delivery below demand.
- Duration beyond what reserve covers.
- Damage attributable to the shortfall.

## 5. Required attributes
- `resource_ref`, `component_ref`, `delivery` and `demand` time series with units, `reserve_estimate`, `duration`, `damage_ref[]`, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0343 Injury (release parent).
- follows (BCSOR:044) BCSO:0057 Resource deficit.
- moderated by (BCSOR:027) BCSO:0050 Reserve capacity and BCSO:0052 Demand.
- causes (BCSOR:024) BCSO:0342 Damage.
- indicated by (BCSOR:102) BCSO:0191 Biomarker: lactate, troponin.
- precedes (BCSOR:044) BCSO:0344 Restoration injury.
- contributes to (BCSOR:025) BCSO:0353 Multiple subsystem dysfunction.
- counteracted by (BCSOR:126) BCSO:0135 Corrective intervention.

## 7. Domain profile bindings
Not warranted: the class generalizes ischaemia, hypoxia and hypoglycaemia; each has its own codes, which belong in clinical profiles, and none matches the general class.

## 8. Physiological exemplar
In haemorrhagic shock, oxygen delivery (cardiac output times arterial oxygen content) falls; tissues first raise oxygen extraction, then below a critical delivery switch to anaerobic metabolism and lactate rises [S3, moderate]. One study estimated critical oxygen delivery in critically ill patients at about 4 mL/kg/min [S3, low]. Hypoxia and ischaemia are the most common causes of cell injury; ischaemia injures faster than hypoxia alone because substrate delivery and waste removal also stop [S1, high]. Severe myocardial ischaemia becomes irreversible after about 20 to 40 minutes [S2, high]. Hypoglycaemia below 3.0 mmol/L is clinically significant (level 2) and can cause neuroglycopenic injury if prolonged [S4, high].

## 9. Failure and pathophysiology
When ATP falls, ion pumps fail, cells swell and calcium accumulates; prolonged depletion leads to mitochondrial and membrane damage and necrosis [S1, high]. The reasoning failure is to judge adequacy by global values (normal MAP, normal SpO2) while regional delivery is below demand, or to read normal lactate clearance as no injury (A03) [authoring judgment].

## 10. Observables and measurement
Lactate (mmol/L), with values above 2 mmol/L used in the septic shock definition [S6, high]; central venous oxygen saturation; organ-specific injury markers (troponin, creatinine). Lactate also rises with adrenergic stimulation and reduced clearance, so it is not specific to deprivation [S5, moderate].

## 11. Temporal behaviour
Tolerance depends on the tissue's reserve and demand: minutes for neurons and myocardium, hours for skeletal muscle [S1, high]. Damage then evolves as in Injury BCSO:0343 and may be followed by restoration injury when supply returns [authoring judgment].

## 12. Clinical reasoning use
Question: is delivery of this resource below demand, for how long, and is damage starting? It sets urgency of restoring delivery and reducing demand. Ignoring duration and reserve leads to accepting a "moderate" deficit that has lasted long enough to injure. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Sepsis-induced hypoperfusion: guideline suggests guiding resuscitation to decrease serum lactate in patients with raised lactate, and using capillary refill time as an adjunct [Evidence: guideline] [S5, moderate].
- Restoring delivery (reperfusion, transfusion, glucose) is the corrective intervention; restoration rate may need limits (Restoration injury BCSO:0344) [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
Compute, memory, power or data starvation: a process starved of memory beyond its buffers corrupts state or crashes; a data pipeline starved of input beyond its cache emits stale outputs [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Reserve B(t) with dB/dt = q(t) − L(t), delivery q and demand L. Injury begins when B reaches a floor B_min and q < L persists; damage then accrues as dD/dt = k · max(0, L − q) for B ≤ B_min. Time to injury after delivery falls to q_low is approximately τ = (B_0 − B_min) / (L − q_low), so high demand or small reserve shortens it [authoring judgment]. For oxygen: DO2 = CO × CaO2, and aerobic metabolism is supply-dependent below DO2_crit [S3, moderate].

## 16. Parameters and ranges
- critical oxygen delivery, critically ill adults, single study | DO2_crit | about 4 | mL/kg/min | [S3, low]
- lactate threshold in septic shock definition | lactate_thr | 2 | mmol/L | [S6, high]
- clinically significant hypoglycaemia | glucose_L2 | below 3.0 | mmol/L | [S4, high]
- duration of severe myocardial ischaemia before irreversible damage | t_irrev | about 20 to 40 | min | [S2, high]

## 17. Computational realization
A `DeprivationInjuryRisk` assessment per resource and component: delivery, demand, reserve estimate, elapsed time and injury markers. RT11 (monitor) integrates deficit over time rather than alarming on instantaneous values; RT08 (planner) proposes both raising delivery and lowering demand; RT05 (semantic validator) refuses "no injury" from a single normal global value while regional indicators are abnormal. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Resource-deprivation injury in its source basis; it affects P005 ReserveAdequate and P001 Viable through the reserve and resource floors it consumes.

## 19. Executable check
`check_deprivation(a)` refuses an assessment with no declared demand (delivery alone cannot show deprivation), refuses one with no duration, and refuses to attribute injury to deprivation when a toxic mechanism (carbon monoxide, cyanide) is present and not excluded.

## 20. Falsifier
If damage of the same extent occurred in a component whose delivery of the resource met demand throughout, the injury was not resource deprivation.

## 21. Competency questions
- Is delivery below demand, and for how long relative to reserve?
- Is damage occurring, and in which components?
- Should treatment raise delivery, lower demand, or both?

## 22. Axiom bindings
- A03 Observation-state separation: lactate and SpO2 are indicators of delivery, not delivery.
- A06 Reserve contextuality: tolerance depends on the reserve available to that tissue and demand class.
- A36 Reversibility awareness: deprivation injury passes from reversible to irreversible with time.
- A53 Scale binding: regional deprivation can occur while global delivery appears adequate.

## 23. Source register
- S1: Kumar V, Abbas AK and Aster JC, 2020, Robbins and Cotran Pathologic Basis of Disease, 10th edition, Elsevier; chapter on cell injury; edition and page to confirm.
- S2: Jennings RB and Reimer KA, 1991, The cell biology of acute myocardial ischemia, Annual Review of Medicine 42:225 to 246.
- S3: Ronco JJ, Fenwick JC, Tweeddale MG et al., 1993, Identification of the critical oxygen delivery for anaerobic metabolism in critically ill septic and nonseptic humans, JAMA 270(14):1724 to 1730; values to confirm.
- S4: International Hypoglycaemia Study Group, 2017, Glucose concentrations of less than 3.0 mmol/L (54 mg/dL) should be reported in clinical trials, Diabetes Care 40(1):155 to 157.
- S5: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S6: Singer M, Deutschman CS, Seymour CW et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810.

## 24. Known gaps and limitations
Release finding: "required resource" could be read to include signals and information, which the translation note uses; the biological class is about substrates (oxygen, glucose). Critical oxygen delivery varies widely between patients and the S3 value is from one cohort; it should not be used as a threshold. Wanted relation: "draws on reserve until exhausted" with a duration; BCSOR:016 draws on reserve runs from a process to a reserve but does not express exhaustion. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
