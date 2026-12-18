---
id: BCSO:0722
label: Supply–demand matching
module: M24
parent: BCSO:0039
constraints: A01, A02, A04, A37
predicates: none
links:
  - BCSOR:113 BCSO:0052 | reference for: matching is defined against the local unit's demand
  - BCSOR:008 BCSO:0019 | the matched ratio of delivery to demand has a target range
  - BCSOR:001 BCSO:0321 | has part: matching allocates a limited resource among competing local demands
  - BCSOR:013 BCSO:0032 | acts through: local effectors (arteriolar smooth muscle) change delivery
  - BCSOR:010 BCSO:0029 | sensed by: local metabolic and stretch sensors report the mismatch
  - BCSOR:021 BCSO:0057 | compensates for: redistribution offsets a global resource deficit at priority sites
  - BCSOR:111 BCSO:0343 | inhibited by: injury to the local vasculature defeats matching
---
# BCSO:0722 Supply–demand matching

## 1. Identity
ID BCSO:0722, label Supply–demand matching, module M24 Biological Organization & Function, parent BCSO:0039 Homeostatic regulation (RC-3.0 draft addition, Tier 1).
Definition: "Regulation that adjusts delivery of a resource to a local unit in proportion to that unit's current demand."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A regulatory process, defined by what it holds constant: the ratio of delivery to demand at a local unit, rather than delivery itself. Parent Homeostatic regulation BCSO:0039 fits. [authoring judgment]

## 3. Scope and distinctions
An instance has a local unit, a measurable demand, an adjustable delivery and a mechanism linking them: functional hyperaemia (exercising muscle, active brain regions), coronary flow rising with cardiac work, ventilation-perfusion matching by hypoxic pulmonary vasoconstriction, and glomerulotubular balance.
- Homeostatic regulation BCSO:0039 (parent): holds a variable near a target. Matching holds a ratio, so the target moves with demand.
- Autoregulation of pressure: holds flow constant against pressure change, which is a different control objective; organs do both, and confusing them leads to expecting constant flow when demand has risen [S1, high].
- Resource allocation BCSO:0321: distributes a limited supply among competitors by declared criteria; matching is the demand-proportional case, and the two conflict when total supply is short.
- Supply-demand mismatch: the failure state, not a separate in-scope class; it is represented as this process failing.
- Demand BCSO:0052 and Available capacity BCSO:0049: the quantities matched, not the matching.

## 4. Necessary conditions
- A local unit with its own demand, distinguishable from the system total.
- A delivery channel adjustable at that unit.
- A signal path from demand (or its metabolic consequences) to the delivery adjustment. Remove it and delivery is set globally, not matched.

## 5. Required attributes
- `unit_ref` and its `scale` (A37), `resource_ref`, `demand_measure` with unit, `delivery_measure` with unit.
- `matching_ratio` and its target range, `mechanism_ref`, `response_time`, `limits` (maximum achievable delivery), `time` (A02).

## 6. Connections
- is_a BCSO:0039 Homeostatic regulation (parent).
- defined against (BCSOR:113) BCSO:0052 Demand: the controlled quantity is delivery relative to demand.
- has target (BCSOR:008) BCSO:0019 Target range: the admissible range of the delivery-to-demand ratio, read clinically as an oxygen extraction ratio.
- has part (BCSOR:001) BCSO:0321 Resource allocation: matching at many units at once is an allocation of a limited total.
- acts through (BCSOR:013) BCSO:0032 Effector: arteriolar smooth muscle, precapillary sphincters, bronchial and pulmonary vascular tone.
- sensed by (BCSOR:010) BCSO:0029 Sensor: local metabolites, tissue oxygen tension, carbon dioxide and myogenic stretch sensing.
- compensates for (BCSOR:021) BCSO:0057 Resource deficit: in haemorrhage, redistribution keeps heart and brain matched while gut, skin and kidney are sacrificed.
- inhibited by (BCSOR:111) BCSO:0343 Injury: endothelial and microvascular injury defeats local matching even when global delivery is restored.

## 7. Domain profile bindings
Measurement of the matched quantities has established codes: LOINC analytes for arterial and central venous oxygen saturation and lactate, and SNOMED CT findings for shock and for ventilation-perfusion mismatch; the matching process itself has no code and is inferred from those measurements (A03) [S4, moderate].

## 8. Physiological exemplar
Whole-body oxygen delivery is DO2 = cardiac output × arterial oxygen content, about 1000 mL/min in a resting 70 kg adult, against a consumption of about 250 mL/min, so the resting extraction ratio is about 25 percent [S1, high]. Local matching keeps each bed's extraction near its own working point: coronary extraction is high at rest (about 60 to 70 percent), so the heart must match increased demand almost entirely by increasing flow, which is why coronary flow reserve, not extraction reserve, is what fails in ischaemia [S1, high]. In haemorrhage, global delivery falls and matching becomes selective: flow is preserved to heart and brain while splanchnic, renal, muscle and skin beds are constricted, which is what makes lactate rise and urine output fall before blood pressure does [S2, high] [S1, high].

## 9. Failure and pathophysiology
Three failure modes. Supply-limited: delivery falls below the point where extraction can compensate (the critical DO2), so consumption becomes delivery-dependent and lactate rises [S1, high] [S3, moderate]. Distributive: global delivery is adequate but local matching is lost, as in sepsis, where microcirculatory flow is heterogeneous and extraction falls despite a high cardiac output and a high central venous oxygen saturation [S3, high]. Demand-side: demand rises beyond any achievable delivery (fever, shivering, work of breathing), which is why reducing demand is a legitimate intervention [S1, moderate]. The reasoning error is treating a normal or high central venous oxygen saturation as proof of adequate tissue perfusion when matching has failed locally [S3, high].

## 10. Observables and measurement
No direct measurement. Proxies: lactate (mmol/L), central venous oxygen saturation (percent), venous-to-arterial carbon dioxide difference (mmHg or kPa), urine output (mL/kg/h), capillary refill time (s), and regional measures such as sublingual microcirculatory imaging in research [S3, high] [S2, high]. Each is a one-sided indicator: a raised lactate is sensitive to mismatch but not specific, since it also rises with adrenergic stimulation and with impaired clearance [S3, high].

## 11. Temporal behaviour
Local metabolic vasodilatation responds within seconds and is complete within tens of seconds; hypoxic pulmonary vasoconstriction develops over minutes; the redistribution pattern of haemorrhage establishes within minutes and persists for hours; the consequences of prolonged mismatch (lactate clearance, organ injury) resolve over hours to days [S1, high] [S2, high].

## 12. Clinical reasoning use
Question: at this unit, is delivery matched to demand, and if not, is the fault supply, distribution or demand? The error from ignoring the class is managing a global number (pressure, cardiac output) while the clinically relevant quantity is local matching: a patient can be normotensive with adequate cardiac output and still be in shock, which is why lactate and extraction are part of the assessment [S2, high] [S3, high].

## 13. Intervention and pharmacological evidence
Restoring supply: in haemorrhagic shock, control of bleeding and blood-product resuscitation restore delivery, and crystalloid alone dilutes oxygen-carrying capacity [Evidence: guideline] [S2, high]. Restoring perfusion pressure: noradrenaline titrated to a MAP of 65 mmHg is recommended in septic shock, with the caveat that pressure is a means to flow, not the endpoint [Evidence: guideline] [S5, high]. Reducing demand: controlling fever, shivering and work of breathing lowers consumption [Evidence: expert consensus] [S1, moderate]. Driving global delivery to supranormal targets did not improve outcomes and is not recommended [Evidence: RCT] [S6, high].

## 14. Non-biological realization
Demand-driven autoscaling and request routing: capacity is added to the units whose queue depth or latency indicates demand, rather than uniformly, and the controlled quantity is utilization rather than absolute capacity [authoring judgment]. Mapping kind: control; TM0. The counterpart is close for the control objective (hold a ratio, not a level) and for the failure modes (supply-limited, maldistributed, demand-driven); it breaks where biology has no central scheduler and matching is produced locally by metabolites.

## 15. Mathematical representation
Delivery DO2 = Q·C_a and consumption VO2 = Q·(C_a − C_v) = DO2·ER, with ER the extraction ratio. Matching holds ER near a unit-specific target by adjusting local conductance: Q_i = G_i(d_i)·ΔP, with G_i rising with local demand d_i. Below a critical delivery DO2_crit, ER is maximal and VO2 becomes delivery-dependent: VO2 = min(demand, DO2·ER_max), which is the biphasic relation whose lower limb defines supply-dependent shock [S1, high] [S3, moderate].

## 16. Parameters and ranges
- resting whole-body oxygen delivery, 70 kg adult | DO2 | about 1000 | mL/min | [S1, high]
- resting whole-body oxygen consumption | VO2 | about 250 | mL/min | [S1, high]
- resting whole-body oxygen extraction ratio | ER | about 0.25 | dimensionless | [S1, high]
- resting myocardial oxygen extraction ratio | ER_cardiac | about 0.6 to 0.7 | dimensionless | [S1, high]
- lactate threshold marking likely mismatch | L_lactate | above 2 | mmol/L | [S5, high]
- central venous oxygen saturation, normal range | ScvO2 | about 70 to 80 | percent | [S3, moderate]
- MAP target in septic shock | MAP_target | 65 | mmHg | [S5, high]

## 17. Computational realization
A `SupplyDemandMatching` controller per unit: `{unit, resource, demand_estimate, delivery_estimate, ratio, target_range, conductance, limits}`. RT04 refuses a ratio built from incompatible units and refuses comparing a global delivery with a local demand (A43, A37); RT05 refuses inferring adequate local matching from a global delivery figure alone, and refuses treating a normal central venous saturation as evidence of matching when a distributive mechanism is declared; RT11 monitors the proxy set (lactate, extraction, urine output, capillary refill) rather than a single channel, the same multi-channel rule the Compensation record established; RT08 (planner) chooses among supply, distribution and demand interventions according to which term the evidence localizes. [authoring judgment]

## 18. Predicate roles
No predicate names Supply–demand matching in its source basis. Delivery-dependent consumption at a priority unit is a viability-envelope violation under P001 Viable, and preserved global output with failed local matching is exactly the case P002 Compensated and P010 ApparentRecovery are designed to keep apart from health [S7, high]. [authoring judgment]

## 19. Executable check
`validate_matching(m)` returns matched, mismatched or unknown. It refuses to report matched from a global delivery value with no local evidence, refuses a ratio whose numerator and denominator have incompatible units, refuses to treat a high central venous oxygen saturation as matched when extraction is low and lactate is rising, and returns unknown rather than matched when the proxy set is incomplete (A12).

## 20. Falsifier
If raising delivery to a unit whose consumption was judged delivery-dependent produced no rise in consumption and no fall in lactate, while delivery was verified to have reached that unit, then consumption there was not supply-limited and the matching account of that episode is wrong.

## 21. Competency questions
- Is delivery matched to demand at this unit, and on what evidence?
- Is the mismatch supply-limited, distributive, or demand-driven?
- Does a normal global number exclude a local mismatch?

## 22. Axiom bindings
- A01 Contextualized identity: matching is asserted for a named unit inside a declared context, not for the organism in general.
- A02 State-time binding: delivery, demand and the ratio are time indexed.
- A04 Targeted regulation: the matched ratio references a target range, not merely an action.
- A37 Multi-scale consistency: a whole-body delivery figure is not projected to a local unit without an explicit distribution model.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; local control of blood flow, coronary circulation, circulatory shock and respiratory gas transport chapters; edition and page to confirm.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter; edition and page to confirm.
- S3: De Backer D, Ortiz JA and Salgado D, 2010, Coupling microcirculation to systemic hemodynamics, Current Opinion in Critical Care 16(3):250 to 254; and Vincent JL and De Backer D, 2013, Circulatory shock, New England Journal of Medicine 369(18):1726 to 1734.
- S4: Regenstrief Institute, LOINC, analyte entries for lactate and oxygen saturation, https://loinc.org.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S6: Gattinoni L et al., 1995, A trial of goal-oriented hemodynamic therapy in critically ill patients, New England Journal of Medicine 333(16):1025 to 1032.
- S7: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P001, P002 and P010.

## 24. Known gaps and limitations
The definition says "in proportion to demand", which is stronger than physiology supports: real matching is proportional only within a band and becomes priority-based when total supply is short, so the class as written does not cover the redistribution it most needs to describe in shock. Parent Homeostatic regulation BCSO:0039 fits the band regime but not the triage regime, where the process is closer to Resource allocation BCSO:0321. The label carries an en dash, which makes the file name and any identifier derived from the label sensitive to character handling. Wanted link: a relation expressing "holds a ratio of two quantities near a target" would let field 6 say what is regulated; BCSOR:008 has target points only at a range, and BCSOR:113 defined against carries the denominator, so the controlled object is expressed across two links rather than one.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
