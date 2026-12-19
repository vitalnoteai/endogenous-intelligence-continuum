---
id: BCSO:0051
label: Recovery reserve
module: M04
parent: Reserve capacity
constraints: A06, A22, A23
predicates: P005
links:
  - BCSOR:005 BCSO:0157 | realized in: recovery reserve is realized in the recovery process
  - BCSOR:018 BCSO:0167 | constrained by: it counts only if it can be used within the recovery horizon
  - BCSOR:027 BCSO:0069 | moderated by: accumulated adaptive burden sets how much recovery reserve is needed and left
---
# BCSO:0051 Recovery reserve

## 1. Identity
ID BCSO:0051, label Recovery reserve, module M04 Resource, Capacity & Reserve, RC-3.0 parent Reserve capacity.
RC-3.0 definition: "Reserve specifically available to absorb recovery demands, restore state, or repair accumulated burden after perturbation, drawn from the same accessible reserve that compensatory response consumes."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A dispositional quality, a subclass of Reserve capacity BCSO:0050 whose demand class is recovery rather than the ongoing perturbation. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the capability, after the bleeding has stopped, to repay oxygen debt, clear lactate, refill plasma volume, regenerate red cells and repair injured tissue.
- Reserve capacity BCSO:0050: reserve against any declared demand; recovery reserve is reserve against post-perturbation repair demand. Test: is the demand class recovery or ongoing stress?
- Recovery process BCSO:0157: the process; this class is the capability that process draws on.
- Recovery debt BCSO:0171: the accumulated obligation to repair; recovery reserve is what pays it.
- Compensatory capacity BCSO:0067: capability to hold function during the perturbation. RC-3.0 states that both are drawn from the same accessible reserve, so compensation during the perturbation consumes what recovery will need and the same capability may not be counted twice; how it is apportioned is a profile declaration.

## 4. Necessary conditions
- A perturbation that has occurred or is declared.
- A recovery demand (debt to repay, state to restore, burden to repair).
- Capability accessible within a recovery horizon.
- Drawn from the accessible reserve that compensatory response also consumes, so the share claimed for recovery is declared rather than assumed.

## 5. Required attributes
- Everything required of BCSO:0050, plus `recovery_demand_ref`, `recovery_horizon` (A22), `burden_ref` (A23), `replenishment` (P005).

## 6. Connections
- is_a Reserve capacity BCSO:0050 (release parent, in this module).
- realized in (BCSOR:005) BCSO:0157 Recovery process: lactate clearance, plasma refill and erythropoiesis realize recovery reserve.
- constrained by (BCSOR:018) BCSO:0167 Recovery horizon: marrow capacity to rebuild red cell mass over weeks does not help repay oxygen debt in hours.
- moderated by (BCSOR:027) BCSO:0069 Adaptive burden: prolonged compensation leaves more to repair and less with which to repair it.

## 7. Domain profile bindings
Not warranted: Recovery reserve is a neutral construct with no external clinical code; markers such as lactate clearance are coded in domain profiles.

## 8. Physiological exemplar
After haemorrhage is controlled and volume restored, the body must repay the oxygen debt accumulated during hypoperfusion, clear lactate (mainly hepatic and renal), restore plasma volume over one to three days and red cell mass over weeks [S1, high] [S2, moderate]. In animal haemorrhage models the size of the accumulated oxygen debt predicts survival, so the capacity to repay it is a recovery reserve [S3, moderate] [S4, low].

## 9. Failure and pathophysiology
When recovery reserve is too small for the debt, haemodynamics normalize after resuscitation but organ dysfunction follows, which is apparent rather than true recovery [S3, moderate]. Prolonged compensation can consume the same hepatic and renal capacity that later clears lactate. [authoring judgment]

## 10. Observables and measurement
Lactate clearance over hours (mmol/L per hour or percent per interval), base deficit correction, reticulocyte response over days [S1, high] [S2, moderate].

## 11. Temporal behaviour
Recovery demand peaks after the perturbation ends; reserve is drawn on over hours (oxygen debt, lactate) to weeks (red cells, tissue repair) [S1, high].

## 12. Clinical reasoning use
"Can this patient pay back what the bleed cost?" Normal pressure after resuscitation does not answer it; persistent lactate elevation suggests recovery reserve is insufficient. Ignoring it leads to early step-down of care. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no intervention is evaluated against recovery reserve as such; interventions act on its components (perfusion, red cell mass, organ support) and are recorded there.

## 14. Non-biological realization
Maintenance crew capacity and spare parts available after a grid outage to restore damaged lines while also serving normal load [authoring judgment]. Mapping kind: control; TM0.

## 15. Mathematical representation
R_rec(t; H_rec) = capability to reduce debt B(t) to an acceptable level within H_rec: R_rec ≥ B(t_end)/H_rec in the simplest rate form, with B(t) the accumulated burden or oxygen debt ∫ (VO2_baseline − VO2(τ)) dτ over hypoperfusion.

## 16. Parameters and ranges
- plasma volume restoration time after haemorrhage | T_pl | about 1 to 3 | days | [S1, high]
- red cell mass restoration time | T_rbc | about 3 to 6 | weeks | [S1, high]
- lactate threshold for persistent hypoperfusion concern | Lac | above 2 | mmol/L | [S5, high]

## 17. Computational realization
A `Reserve` record with `demand_class = recovery`, read by RT05 (semantic validator) when evaluating P005 over a recovery horizon and P009 Recovered; RT11 (monitor) tracks lactate clearance as the trend. RT05 refuses a Recovered verdict while recovery reserve is UNKNOWN. [authoring judgment]

## 18. Predicate roles
- P005 ReserveAdequate(Z_t, H, Profile): input when H is a recovery horizon; P005 names BCSO:0051 in its release source [S6, high].
- P009 Recovered requires ReserveAdequate, and P010 ApparentRecovery holds when it is false or unknown, so this class is an indirect input to both [S6, high].

## 19. Executable check
`recovery_reserve(perturbation, debt, horizon)` refuses a value with no declared perturbation, no recovery horizon, or no reference to the debt or burden it must repay, and refuses a value that counts capability already committed to compensatory capacity BCSO:0067 with no declared apportionment of the shared reserve.

## 20. Falsifier
If patients with low estimated recovery reserve (for example poor lactate clearance) after equal debt recover as often and as quickly as those with high reserve, the estimate is not measuring recovery reserve.

## 21. Competency questions
- After haemostasis, is there enough capability to repay the oxygen debt within the recovery horizon?
- Is normal blood pressure here recovery or apparent recovery?

## 22. Axiom bindings
- A06 Reserve contextuality: recovery reserve is defined against a recovery demand class and horizon.
- A22 Recovery persistence: recovery claims need a horizon, which bounds when this reserve counts.
- A23 Recovery burden test: recovery is not inferred if burden remains beyond what this reserve can repair.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, haemorrhage and red cell chapters (chapter/page not verified); verified 2026-12-18.
- S2: Dunham CM et al., 1991, Oxygen debt and metabolic acidemia as quantitative predictors of mortality and the severity of the ischemic insult in hemorrhagic shock, Critical Care Medicine 19(2):231-243, doi:10.1097/00003246-199102000-00020 (canine model); verified 2026-12-18.
- S3: Barbee RW, Reynolds PS and Ward KR, 2010, Assessing shock resuscitation strategies by oxygen debt repayment, Shock 33(2):113-122, doi:10.1097/SHK.0b013e3181b8569d; verified 2026-12-18.
- S4: Crowell JW and Smith EE, 1964, Oxygen deficit and irreversible hemorrhagic shock, American Journal of Physiology 206(2):313-316, doi:10.1152/ajplegacy.1964.206.2.313 (dogs; LD50 at an oxygen deficit of about 120 mL/kg); verified 2026-12-18.
- S5: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P005, P009 and P010.

## 24. Known gaps and limitations
The lactate threshold is borrowed from the septic shock definition and is used here only as a flag. RC-3.0 C066 put the shared source in the definition: recovery reserve is drawn from the same accessible reserve that compensatory response consumes, so the overlap is stated in the release rather than left to this record, and how the reserve is apportioned between the two remains a profile declaration. There is still no relation saying that one draws the other down.
Source check 2026-12-18: S4 (Crowell and Smith 1964) corrected title is "Oxygen deficit and irreversible hemorrhagic shock" (no "in dogs"), issue 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
