---
id: BCSO:0050
label: Reserve capacity
module: M04
parent: Quality
constraints: A06, A08, A53, A55
predicates: P003, P005
links:
  - BCSOR:018 BCSO:0049 | constrained by: reserve is bounded by available capacity
  - BCSOR:027 BCSO:0052 | moderated by: rising demand shrinks reserve
  - BCSOR:005 BCSO:0068 | realized in: reserve is realized when it is mobilized
  - BCSOR:071 BCSO:0227 | has latency: each reserve has a time to mobilize
---
# BCSO:0050 Reserve capacity

## 1. Identity
ID BCSO:0050, label Reserve capacity, module M04 Resource, Capacity & Reserve, RC-3.0 parent Quality.
RC-3.0 definition: "Accessible capability beyond current demand that can be mobilized within the relevant time horizon without violating stated constraints."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A dispositional quality: capability that exists now and is realized only when mobilized. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a named reserve against a demand class and horizon: cardiac output reserve for a further bleed over the next hour, oxygen extraction reserve, the venous volume reserve.
- Available capacity BCSO:0049: accessible capability; reserve subtracts current demand.
- Slack BCSO:0059: uncommitted margin that absorbs variability passively; reserve must be actively mobilized within a horizon. Test: does using it require a control action?
- Safety margin BCSO:0060: distance to an unsafe boundary in state space; reserve is capability, margin is distance.
- Recovery reserve BCSO:0051: the subclass available for recovery and repair.
- Compensatory capacity BCSO:0067: the capability of compensatory mechanisms specifically.
- Network reserve BCSO:0283: reserve whose use depends on routing among pools.

## 4. Necessary conditions
- A current demand. Without it, "beyond demand" is undefined.
- A demand class and horizon (A06). Reserve against a slow bleed differs from reserve against a sudden one.
- Accessibility within the horizon without violating stated constraints.

## 5. Required attributes
- `function_ref`, `demand_class`, `horizon`, `magnitude` with unit, `mobilization_time`, `constraints[]`, `replenishment` (for P005), `scale` (A53), `access_route` (A55), `time`.

## 6. Connections
- is_a Quality (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0049 Available capacity: reserve cannot exceed what is accessible.
- moderated by (BCSOR:027) BCSO:0052 Demand: fever, pain and shivering raise oxygen demand and shrink reserve at equal capacity.
- realized in (BCSOR:005) BCSO:0068 Reserve mobilization: venoconstriction and tachycardia realize the reserve.
- has latency (BCSOR:071) BCSO:0227 Latency: baroreflex reserve mobilizes in seconds; hormonal and transcapillary reserves over minutes to hours.
- Incoming: Effector BCSO:0032 draws on reserve (BCSOR:016); Control effort BCSO:0042 depletes it (BCSOR:023); Homeostatic regulation BCSO:0039 consumes it; Viability envelope BCSO:0020 is moderated by it; Replenishment BCSO:0056 replenishes it.

## 7. Domain profile bindings
Not warranted: Reserve capacity is a neutral quality with no clean external code; specific estimates such as a compensatory reserve measurement belong in a domain profile.

## 8. Physiological exemplar
Cardiac output reserve in a healthy young adult is about 300 to 400 percent above resting output [S1, high]. Oxygen extraction reserve: resting extraction is about 25 percent, and whole-body extraction can rise to about 60 percent (critical extraction ratio 0.59 to 0.61) before consumption becomes supply-dependent, with maximal extraction about 0.75 to 0.80 [S1, high] [S2, low]. In haemorrhage, the compensatory reserve concept describes the remaining capacity to compensate for central volume loss until haemodynamic decompensation [S3, moderate]; the record normalizes it from 1 (full) to 0 (decompensation) [authoring judgment].

## 9. Failure and pathophysiology
Reserve is depleted by sustained compensation and by ongoing loss; as it approaches zero, small further losses produce abrupt falls in pressure, which is why blood pressure is a late marker of haemorrhage [S3, moderate] [S4, high]. A patient with low reserve and normal pressure is in strained compensation. [authoring judgment]

## 10. Observables and measurement
Rarely measured directly. Proxies: heart rate and shock index response, mixed or central venous oxygen saturation (falling saturation means extraction reserve is being used), lactate, and in research the compensatory reserve measurement computed from arterial waveform features [S3, moderate] [S5, high].

## 11. Temporal behaviour
Reserve falls during ongoing loss over minutes, and is replenished over hours (volume) to weeks (red cells). Different reserves mobilize on different latencies, so reserve against a sudden loss is smaller than against a slow one [S1, high] [authoring judgment].

## 12. Clinical reasoning use
"How much more can this patient take before decompensating?" is the reserve question, and it is the question blood pressure alone cannot answer (A08). Ignoring reserve produces false reassurance in young trauma patients who maintain pressure until late. [authoring judgment]

## 13. Intervention and pharmacological evidence
Early haemorrhage control and blood-product resuscitation preserve and restore reserve [Evidence: guideline] [S4, high]. Vasopressors used to hold pressure in hypovolaemia consume vasoconstrictor reserve without restoring volume, and major-haemorrhage guidance reserves them for when fluid alone is insufficient [Evidence: guideline] [S6, moderate].

## 14. Non-biological realization
Spinning and non-spinning reserve in power-system operation, each with a deployment time [authoring judgment]. Mapping kind: control; TM0.

## 15. Mathematical representation
R(t; D, H) = max{0, C_avail(t; H) − D(t)} for demand class D and horizon H, subject to constraints; a reserve vector across functions rather than one scalar. P005 states that no universal scalar reserve equation is implied [S7, high].

## 16. Parameters and ranges
- cardiac reserve, young adult | CR | about 300 to 400 | percent above rest | [S1, high]
- resting whole-body oxygen extraction ratio | O2ER | about 0.2 to 0.3 | dimensionless | [S1, high]
- oxygen extraction near critical delivery | O2ER_crit | about 0.6 | dimensionless | [S2, low]
- compensatory reserve scale | CRM | 1 (full) to 0 (decompensation) | dimensionless | [authoring judgment]

## 17. Computational realization
A `Reserve` record `{function_ref, demand_class, horizon, magnitude, mobilization_time, replenishment, access_route, scale}` computed from capacity, available capacity and demand. RT05 (semantic validator) evaluates P005 and the ReserveBelowFloor term of P003; RT11 (monitor) watches the trend; RT09 (assurance kernel) refuses actions whose expected demand exceeds reserve. [authoring judgment]

## 18. Predicate roles
- P003 StrainedCompensation(Z_t, Profile): input; its ReserveBelowFloor(Z_t) term reads this class, and P003 names BCSO:0050 in its release source [S7, high].
- P005 ReserveAdequate(Z_t, H, Profile): input; it tests reserve magnitude, accessibility, mobilization time, replenishment and horizon, and names BCSO:0050 in its release source [S7, high].
- P009 Recovered reads P005, so reserve is an indirect input there [S7, high].

## 19. Executable check
`reserve(function, demand_class, horizon)` refuses a reserve with no demand class, no horizon, no mobilization time, or no access route when the profile is networked; it refuses a magnitude larger than available capacity minus demand.

## 20. Falsifier
If patients with lower estimated reserve at equal output do not decompensate after smaller further losses than patients with higher reserve, the estimate is not measuring reserve.

## 21. Competency questions
- How much further loss can this patient tolerate within the next hour without decompensating?
- Which reserves are being used, and how fast are they mobilized?
- Is the reserve adequate (P005) for the declared horizon?

## 22. Axiom bindings
- A06 Reserve contextuality: reserve is defined against function, demand class, accessibility, constraints and horizon.
- A08 Health beyond output: reserve is material to any claim of circulatory adequacy.
- A53 Scale binding: organ reserve and whole-body reserve differ.
- A55 Network reserve semantics: accessibility and mobilization time constrain use.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, cardiac output and oxygen transport chapters (chapter/page not verified); verified 2026-12-18.
- S2: Ronco JJ et al., 1993, Identification of the critical oxygen delivery for anaerobic metabolism in critically ill septic and nonseptic humans, JAMA 270(14):1724-1730, doi:10.1001/jama.1993.03510140084034; critical DO2 3.8 ± 1.5 (septic) and 4.5 ± 1.3 (nonseptic) mL/min/kg, critical extraction ratio 0.61 and 0.59, n = 18 during withdrawal of life support; verified 2026-12-18.
- S3: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11:1531-1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, shock chapter (page not verified); verified 2026-12-18.
- S5: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S6: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S7: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P003, P005 and P009.

## 24. Known gaps and limitations
No validated whole-body reserve measure exists in routine care; compensatory reserve measurement is a research tool. The RC-2.2 core, carried into RC-3.0 has draws on reserve (BCSOR:016) and depletes (BCSOR:023) but no relation from reserve to the demand class it is defined against; moderated by is used as the nearest fit.
Source check 2026-12-18: S2 (Ronco 1993) gives a critical extraction ratio of 0.59 to 0.61, so the O2ER_crit value was corrected from 0.6-0.7 to about 0.6; S3 (Convertino 2021) abstract gives no numeric reserve scale, so the 1-to-0 normalization is now authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
