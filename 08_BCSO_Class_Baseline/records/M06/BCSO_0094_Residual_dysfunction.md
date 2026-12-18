---
id: BCSO:0094
label: Residual dysfunction
module: M06
parent: Dysfunction
constraints: A22, A23, A46, A47
predicates: P010
links:
  - BCSOR:044 BCSO:0156 | follows: residual dysfunction is what remains after stabilization
  - BCSOR:064 BCSO:0161 | maps to: residual deficit is the quality that measures a residual dysfunction
  - BCSOR:070 BCSO:0222 | persists for: residual dysfunction declares how long it has persisted after stabilization
---
# BCSO:0094 Residual dysfunction

## 1. Identity
ID BCSO:0094, label Residual dysfunction, module M06 Dysfunction & Pathology, RC-3.0 parent Dysfunction.
RC-3.0 definition: "Persistent dysfunction state remaining after the primary process has stabilized or partially recovered, as distinct from the magnitude of loss that remains."
Development record. RC-3.0 definition controls.

## 2. Ontological category
A dysfunction (a system state) defined by its timing: present after the primary process has stabilized or partly recovered. Parent Dysfunction BCSO:0078 fits. RC-3.0 states that the class is the persisting state and not the magnitude of what remains, which is Residual deficit BCSO:0161, a quality. [authoring judgment]

## 3. Scope and distinctions
An instance names the dysfunction, the primary process, the time stabilization or partial recovery was declared, and evidence the dysfunction persists after it. Reduced kidney function months after shock-associated acute kidney injury; cognitive or physical impairment after critical illness.
- Residual deficit BCSO:0161: the magnitude of loss or limitation that persists, whether or not it amounts to a dysfunction. This class is the persisting dysfunction state; RC-3.0 separates the two so that a measurable loss without a failing process is a residual deficit alone.
- Secondary dysfunction BCSO:0093: defined by causal position; a residual dysfunction may be primary or secondary.
- Chronic failure BCSO:0089: persistence over a domain interval; a residual dysfunction becomes chronic when it outlasts that interval.
- Recovered state BCSO:0235: requires an acceptable residual deficit (the ResidualDeficitAcceptable conjunct of P009, which reads BCSO:0161), so a persisting dysfunction state of this kind blocks it whenever the deficit it leaves is unacceptable.
- Apparent recovery (P010): headline function normal while residual dysfunction remains.

## 4. Necessary conditions
- A primary process declared stabilized or partly recovered at a stated time.
- A dysfunction against a declared reference present after that time.
- Persistence across a declared observation window.

## 5. Required attributes
- `dysfunction_ref`, `primary_ref`, `stabilization_time`, `observation_window`, `reference_ref` (pre-morbid baseline where known), `acceptability` against recovery criteria.

## 6. Connections
- is_a Dysfunction (release parent, BCSO:0078 in this module).
- follows (BCSOR:044) BCSO:0156 Stabilized state: the dysfunction is observed after haemodynamics and bleeding are stabilized.
- maps to (BCSOR:064) BCSO:0161 Residual deficit: the pointer from this state to the magnitude that measures it. No mapping kind is claimed: under RC-3.0 the two are expressly distinct, so equivalence no longer holds, and no kind in Mapping_kinds_v3.0.csv covers state to measured quantity (see field 24).
- persists for (BCSOR:070) BCSO:0222 Duration: for example reduced eGFR still present at 3 months.
- Incoming: Maintaining factor BCSO:0086 contributes to it.

## 7. Domain profile bindings
Not warranted: residual dysfunctions are coded by their specific impairment, not by their residual status.

## 8. Physiological exemplar
After haemorrhagic shock is controlled and haemodynamics stabilize, kidney function may not return to baseline: acute kidney injury is associated with a raised later risk of chronic kidney disease [S1, moderate]. Survivors of critical illness often have persisting physical, cognitive or mental-health impairment, termed post-intensive care syndrome [S2, moderate].

## 9. Failure and pathophysiology
Residual dysfunction lowers reserve for later stressors and can progress [S1, moderate]. Reasoning failure: declaring recovery when the headline function (blood pressure, consciousness) is normal while residual dysfunction persists, which is apparent recovery [S3, high].

## 10. Observables and measurement
Function compared with the pre-morbid baseline after stabilization: creatinine and eGFR (mL/min/1.73 m²) for kidney, functional and cognitive scales after critical illness, exercise capacity [S1, moderate] [S2, moderate].

## 11. Temporal behaviour
Begins at stabilization by definition; may resolve slowly, plateau, or progress into chronic failure. [authoring judgment]

## 12. Clinical reasoning use
Question: what has not returned to baseline after the acute problem settled, and does it need follow-up? Ignoring it discharges patients with unrecognized kidney or functional impairment [S1, moderate] [S2, moderate].

## 13. Intervention and pharmacological evidence
Follow-up of kidney function after acute kidney injury is recommended, with evaluation about 3 months after the episode for resolution or new or worsening chronic kidney disease [Evidence: guideline] [S5, high].

## 14. Non-biological realization
After an outage is resolved, a service runs with one replica still unrebuilt and reduced throughput: residual dysfunction after stabilization. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Residual(d) ≡ Dysfunction(d, t) for t ∈ [t_stab, t_stab + W], where t_stab is the declared stabilization time of the primary process and W the observation window; magnitude r = d(x(t), R_baseline).

## 16. Parameters and ranges
- KDIGO interval separating acute kidney disease from chronic kidney disease | T_CKD | more than 3 | months | [S4, high]

## 17. Computational realization
A `ResidualDysfunction` assertion created by RT11 when a dysfunction persists past the declared stabilization time of its primary process. It is the state behind the residual-deficit criterion, which P009 Recovered evaluates through Residual deficit BCSO:0161, and it keeps P010 ApparentRecovery true while the deficit it leaves is unacceptable; RT11 opens a follow-up obligation (P008). [authoring judgment]

## 18. Predicate roles
P010 ApparentRecovery reads this class. Its definition holds where the visible manifestation or headline function has normalized while Recovered is FALSE or UNKNOWN because residual-deficit, reserve, burden, sustainability, obligation, safety or robustness criteria remain unmet or unresolved; this class contributes the persisting dysfunction state that leaves the residual-deficit criterion unmet, so an assertion of it is one of the grounds on which P010 holds rather than P009. The residual-deficit conjunct of P009 Recovered reads Residual deficit BCSO:0161, the magnitude, not this state. [authoring judgment]

## 19. Executable check
A validator refuses a residual label with no declared stabilization time, refuses one measured against no baseline, and refuses a recovered status while an unacceptable residual dysfunction is active.

## 20. Falsifier
If function measured after stabilization matches the pre-morbid baseline within tolerance across the observation window, the residual dysfunction claim is wrong.

## 21. Competency questions
- What dysfunction remains after the primary process stabilized?
- Is it acceptable under the declared recovery criteria?
- Is it resolving, stable or progressing?

## 22. Axiom bindings
- A22 Recovery persistence: recovery needs criteria and a horizon, which residual dysfunction is judged against.
- A23 Recovery burden test: recovery is not inferred while residual dysfunction requires ongoing compensation.
- A46 Outcome realization distinction: meeting one outcome criterion (haemodynamic stability) does not imply global recovery.
- A47 Recovery process/state distinction: stabilization and recovery process are distinct from a recovered state.

## 23. Source register
- S1: Coca SG, Singanamala S and Parikh CR, 2012, Chronic kidney disease after acute kidney injury: a systematic review and meta-analysis, Kidney International 81(5).
- S2: Needham DM et al., 2012, Improving long-term outcomes after discharge from intensive care unit: report from a stakeholders' conference, Critical Care Medicine 40(2).
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P009 and P010.
- S4: KDIGO CKD Work Group, 2013, KDIGO 2012 clinical practice guideline for the evaluation and management of chronic kidney disease, Kidney International Supplements 3(1).
- S5: KDIGO Acute Kidney Injury Work Group, 2012, KDIGO clinical practice guideline for acute kidney injury, Kidney International Supplements 2(1), recommendation 2.3.4 (not graded); verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 fixed both halves of the RC-2.2 finding recorded here: C011 added this class to the source basis of P010 ApparentRecovery, which is now bound in field 18, and C009 added Residual deficit BCSO:0161 to the source basis of P009 Recovered, so the recovery predicates now name the classes they rely on. C068 states the relation the RC-2.2 core, carried into RC-3.0 left open: this class is the persisting dysfunction state and BCSO:0161 is the magnitude of loss. One gap the change does not close: no kind in Mapping_kinds_v3.0.csv covers a mapping from a state to the quantity that measures it, so the maps to link in field 6 declares none; has quality (BCSOR:117) would be more direct, but its declared domain is an entity, process or information content entity and does not list a state. [authoring judgment]

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
