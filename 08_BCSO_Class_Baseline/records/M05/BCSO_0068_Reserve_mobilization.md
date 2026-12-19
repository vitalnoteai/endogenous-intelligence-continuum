---
id: BCSO:0068
label: Reserve mobilization
module: M05
parent: Process
constraints: A06, A55
predicates: P005
links:
  - BCSOR:016 BCSO:0050 | draws on reserve: mobilization recruits reserve capacity
  - BCSOR:003 BCSO:0065 | participates in: mobilization is one part of compensation
  - BCSOR:071 BCSO:0227 | has latency: each reserve takes time to mobilize
  - BCSOR:023 BCSO:0051 | depletes: reserve spent on acute demand is not available for recovery
---
# BCSO:0068 Reserve mobilization

## 1. Identity
ID BCSO:0068, label Reserve mobilization, module M05 Stress, Adaptation & Compensation, RC-3.0 parent Process.
RC-3.0 definition: "Recruitment of reserve capacity to meet increased demand, disturbance, or recovery needs."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process that moves capability from reserve into use. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
- Reserve capacity BCSO:0050: the quality (what is available); mobilization is the process of using it.
- Consumption BCSO:0055: use of a resource. Mobilization makes reserve available; consumption then uses it up.
- Compensation BCSO:0065: preserves a function despite a deficit; often uses mobilization, but mobilization also serves exercise demand or recovery with no deficit.
- Replenishment BCSO:0056: refills reserve afterwards.

## 4. Necessary conditions
- An identified reserve that is accessible (A55).
- A demand, disturbance or recovery need that triggers recruitment.
- A path and time to bring the reserve into use.

## 5. Required attributes
- `reserve_ref`, `trigger_ref`, `amount` with unit, `latency`, `route` (A55), `time`.

## 6. Connections
- is_a Process (release parent, upper level).
- draws on reserve (BCSOR:016) BCSO:0050 Reserve capacity: venous reservoir, chronotropic and inotropic reserve, interstitial fluid.
- participates in (BCSOR:003) BCSO:0065 Compensation: in haemorrhage, mobilization is part of holding MAP.
- has latency (BCSOR:071) BCSO:0227 Latency: venoconstriction in seconds, transcapillary refill over hours.
- depletes (BCSOR:023) BCSO:0051 Recovery reserve: what is spent during the bleed is not available for repair afterwards.

## 7. Domain profile bindings
Not warranted: mobilization of physiological reserve is a process concept with no clean external terminology code.

## 8. Physiological exemplar
In haemorrhage: sympathetic venoconstriction shifts blood from capacitance veins, especially the splanchnic bed, into the central circulation [S1, moderate]; heart rate and contractility rise into chronotropic and inotropic reserve; falling capillary pressure draws interstitial fluid into the plasma (transcapillary refill) over hours [S2, high].

## 9. Failure and pathophysiology
Failure modes: reserve not accessible (venous reservoir already emptied, interstitial fluid depleted by dehydration), mobilization too slow for the rate of loss, or mobilization blocked by drugs (beta blockers on chronotropic reserve, vasodilators on venous reserve) [S2, high]. Mobilization also dilutes haemoglobin, so refill restores volume but lowers oxygen content. [authoring judgment]

## 10. Observables and measurement
Indirect: haemoglobin falls over hours as refill dilutes the blood (g/L); heart rate rise (beats/min); in research, splanchnic volume change by imaging or tracer [S1, moderate] [S2, high].

## 11. Temporal behaviour
Staged by reserve: venous and chronotropic in seconds, catecholamine and hormonal in minutes, transcapillary refill over hours, renal retention and erythropoiesis over days [S2, high].

## 12. Clinical reasoning use
Question: which reserves are still mobilizable, and how fast? A normal first haemoglobin after acute bleeding reflects that refill has not yet occurred, not that little blood was lost [S3, high].

## 13. Intervention and pharmacological evidence
Volume replacement substitutes for mobilizable reserve; vasopressors mobilize venous reserve and raise tone but do not replace lost volume in haemorrhage [Evidence: guideline] [S3, high].

## 14. Non-biological realization
Dispatching standby generators and demand response during a grid contingency. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Mobilized amount M(t) = ∫ m(τ) dτ with rate m(τ) ≤ m_max and lag τ_mob, drawing from reserve R: dR/dt = −m(t) + replenishment(t), R ≥ 0. [authoring judgment]

## 16. Parameters and ranges
- share of blood volume in systemic veins | V_venous | about 64 | percent of blood volume | [S2, high]
- latency of reflex venoconstriction | τ_veno | seconds | s | [S1, moderate]
- time scale of transcapillary refill | τ_refill | hours | h | [S2, high]

## 17. Computational realization
A `Mobilization` event against a reserve record, with amount, rate and latency. It feeds the mobilization-time term of P005 ReserveAdequate [S4, high]. RT04 decrements available reserve; RT05 compares mobilization latency with the decision horizon. [authoring judgment]

## 18. Predicate roles
- P005 ReserveAdequate(Z_t, H, Profile): this class supplies the mobilization-time and accessibility terms; P005 names BCSO:0068 in its release source [S4, high]. A reserve that cannot be mobilized within H does not count as adequate.

## 19. Executable check
`mobilize(reserve, amount, t)` checks accessibility, route and latency against the horizon. It refuses mobilization from a reserve with no declared latency or route (A55), and refuses to count reserve whose latency exceeds the horizon.

## 20. Falsifier
If blocking a named route (for example splanchnic venoconstriction in an animal model) did not reduce tolerance to a standard haemorrhage, that reserve was not being mobilized.

## 21. Competency questions
- Which reserves can still be mobilized within the horizon?
- How much has already been drawn, and what is left for recovery?

## 22. Axiom bindings
- A06 Reserve contextuality: mobilization is defined against demand, accessibility and horizon.
- A55 Network reserve semantics: route and time to mobilize constrain which reserve counts.

## 23. Source register
- S1: Rothe CF, 1983, Reflex control of veins and vascular capacitance, Physiological Reviews 63(4).
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; circulatory shock and capillary fluid exchange (chapter/page not verified); verified 2026-12-18.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P005.

## 24. Known gaps and limitations
The size of the mobilizable venous reserve in humans is uncertain and varies with posture and tone; no reliable bedside measure exists.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
