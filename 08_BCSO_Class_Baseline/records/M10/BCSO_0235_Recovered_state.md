---
id: BCSO:0235
label: Recovered state
module: M10
parent: System state
constraints: A07, A08, A22, A23, A47
predicates: P009, P010
links:
  - BCSOR:050 BCSO:0165 | meets recovery criterion: the state satisfies the declared recovery criteria
  - BCSOR:070 BCSO:0167 | persists for: the state holds throughout the declared recovery horizon
  - BCSOR:018 BCSO:0161 | constrained by: residual deficits must lie within declared limits
  - BCSOR:018 BCSO:0069 | constrained by: adaptive burden must be acceptable, not merely output preserved
  - BCSOR:018 BCSO:0050 | constrained by: reserve must be adequate for the declared demand and horizon
  - BCSOR:044 BCSO:0157 | follows: the recovered state follows a recovery process
---
# BCSO:0235 Recovered state

## 1. Identity
ID BCSO:0235, label Recovered state, module M10 Response, Recovery & Prevention, RC-3.0 parent System state.
RC-3.0 definition: "A state satisfying declared recovery criteria, reserve adequacy, acceptable burden, residual-deficit limits and persistence requirements, while viable throughout, with compensation within a sustainable band, critical obligations resolved, and safety and robustness criteria met."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A system state over an interval, defined by a conjunction of conditions. Parent System state fits. [authoring judgment]

## 3. Scope and distinctions
An instance is an interval in which every declared condition holds: after haemorrhagic shock, 24 hours with lactate below 2 mmol/L, no vasopressor and no transfusion, viability throughout, adequate reserve for normal activity, compensation within the sustainable band, no unacceptable compensatory burden, residual anaemia and kidney function within declared limits, no critical obligation outstanding, and the declared safety and robustness criteria met.
- Recovery process BCSO:0157: the process that leads here (A47).
- Stabilized state BCSO:0156: deterioration ceased; may still depend on support or compensation.
- Remission BCSO:0158: manifestations reduced; no reserve or burden conditions.
- Apparent recovery (P010): headline function normal, one or more of the declared conditions unmet or unknown.
- Operating point BCSO:0021: any current state; recovered state is a qualified one.

## 4. Necessary conditions
- Declared recovery criteria met.
- Reserve adequate for a declared demand and horizon.
- Burden acceptable (output not held by unacceptable compensatory effort, A23).
- Residual deficits within declared limits.
- Viability holding throughout, and compensation within the declared sustainable band (A07).
- Critical obligations resolved, and the declared safety and robustness criteria met.
- All of these held throughout the recovery horizon (A22).
Remove any one and the state is at most apparent recovery.

## 5. Required attributes
- `criterion_ref`, `horizon_ref`, `reserve_assessment`, `burden_assessment`, `residual_deficits[]` with limits, `obligations_status`, `safety_status`, `robustness_status`, `interval` (A02), `assessor`, `profile_ref`.

## 6. Connections
- is_a System state BCSO:0016 (release parent, M02).
- meets recovery criterion (BCSOR:050) BCSO:0165 Recovery criterion.
- persists for (BCSOR:070) BCSO:0167 Recovery horizon.
- constrained by (BCSOR:018) BCSO:0161 Residual deficit.
- constrained by (BCSOR:018) BCSO:0069 Adaptive burden.
- constrained by (BCSOR:018) BCSO:0050 Reserve capacity.
- follows (BCSOR:044) BCSO:0157 Recovery process.
- Incoming: Recurrence BCSO:0162 and Reinjury or repeat failure BCSO:0169 recur after it.

## 7. Domain profile bindings
Not warranted: there is no external code for a recovered state in this multi-condition sense; each profile defines its own criteria and limits.

## 8. Physiological exemplar
Recovery from haemorrhagic shock requires more than normal pressure: perfusion markers (lactate, base deficit) must normalize [S1, high], plasma volume recovers over one to three days and red cell mass over weeks [S2, high], and kidney function may leave a residual deficit [S3, high]. A profile might accept a recovered state for acute circulatory recovery at 24 to 72 hours with residual anaemia within a declared limit, and a separate recovered state for full functional recovery weeks later [authoring judgment].

## 9. Failure and pathophysiology
The main reasoning failure is apparent recovery: declaring recovery on headline output while reserve, burden or residual criteria are unmet (A07, A08). A specific case from the hemorrhage test: a falling heart rate is not evidence of recovery; at the phase II switch near 30 percent blood loss heart rate falls while pressure collapses [S4, moderate]. A recovered-state claim built on a falling effort proxy without the other conditions would be false.

## 10. Observables and measurement
Assessed from every declared component: criterion variables (lactate in mmol/L, MAP in mmHg, urine output in mL/kg/h), reserve measures, burden indicators (vasopressor dose, heart rate and its variability read with pressure), residual-deficit measures, obligation status and the declared safety and robustness checks, all across the horizon [S1, high] [S3, high].

## 11. Temporal behaviour
Asserted only at the end of the horizon, for the whole interval; it can be lost later by recurrence or repeat failure, which does not falsify the earlier assessment but tests its robustness [authoring judgment].

## 12. Clinical reasoning use
Question: is this patient actually recovered, or only looking it? It is the gate for discharge, step-down and return to load. Ignoring its conditions is how apparent recovery reaches the ward [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: the recovered state is an end state judged by criteria, and the interventions that lead to it are recorded in their own records.

## 14. Non-biological realization
An incident is closed only when service-level objectives have held for 48 hours, redundancy is restored, no manual workarounds remain, and accepted degradations are documented [authoring judgment]. Mapping kind: control; TM0.

## 15. Mathematical representation
Recovered([t, t+H]) = ∀τ ∈ [t, t+H]: Viable(Z_τ) ∧ CritMet(Z_τ) ∧ ReserveAdequate(Z_τ, H) ∧ BurdenAcceptable(Z_τ) ∧ ResidualDeficit(Z_τ) ≤ RD_max ∧ CompensationWithinSustainableBand(Z_τ) ∧ ObligationsResolved(Z_τ) ∧ Safety(Z_τ) ∧ Robustness(Z_τ); three-valued, so any UNKNOWN conjunct gives UNKNOWN, not TRUE [S5, high].

## 16. Parameters and ranges
- lactate flag of persistent hypoperfusion | Lac | above 2 | mmol/L | [S6, high]
- plasma volume restoration time after haemorrhage | T_pl | about 1 to 3 | days | [S2, high]
- phase II sympathoinhibition, where heart rate can fall as pressure falls | L_phaseII | about 30 | percent of blood volume | [S4, moderate]

## 17. Computational realization
A `RecoveredState` assertion produced only by RT05 (semantic validator) evaluating P009 over the state history in RT06 (event-sourced state store) at the end of the horizon. RT05 sets P010 when headline function is normal and P009 is FALSE or UNKNOWN; RT11 (monitor) keeps recovery obligations open until P009 is TRUE and ObligationsResolved holds; RT09 (assurance kernel) gates discharge or step-down actions on it [S7, high] [S5, high]. [authoring judgment]

## 18. Predicate roles
- P009 Recovered(Z_[t:t+H], Profile): output. This class is the state P009 certifies, and P009 names BCSO:0235 in its release source [S5, high].
- P010 ApparentRecovery(Z_t, Profile): the complement case; P010 names BCSO:0235 and is TRUE when headline function is normal but this state is not established [S5, high].

## 19. Executable check
`recovered_state(history, criterion, horizon, profile)` refuses TRUE if the horizon has not elapsed, if any of the declared conditions is unmet or unknown, or if output was held by compensation above the sustainable band; it refuses to count a falling heart rate as evidence of recovery without pressure and perfusion criteria met.

## 20. Falsifier
If patients certified as recovered by this record's rule were readmitted, deteriorated or had repeat failure as often within the next horizon as patients certified only on headline output, the extra conditions do not add protection and the class is mis-specified.

## 21. Competency questions
- Are all the declared conditions met throughout the horizon?
- Which unmet or unknown condition makes this apparent recovery?
- Is output held by compensation rather than restored?

## 22. Axiom bindings
- A07 Compensation distinction: compensation does not entail recovery.
- A08 Health beyond output: output alone does not establish the state.
- A22 Recovery persistence: criteria and horizon are explicit.
- A23 Recovery burden test: output held by unacceptable burden is not recovery.
- A47 Recovery process/state distinction: the state is distinct from the process and from the assertion that criteria are met.

## 23. Source register
- S1: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23:98.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Philadelphia: Elsevier; chapter/page not verified; verified 2026-12-18.
- S3: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group, 2012, KDIGO Clinical Practice Guideline for Acute Kidney Injury, Kidney International Supplements 2(1):1 to 138.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P009 and P010.
- S6: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8).
- S7: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).

## 24. Known gaps and limitations
RC-3.0 C010 extended the definition to the conjuncts P009 tests - viability throughout, compensation within a sustainable band, obligations resolved, safety and robustness - so the class and the predicate now list the same conditions and a state can no longer satisfy the class while failing the predicate; the record no longer has to read the predicate for computation and the definition for meaning. BCSO:0235 sits in M10 by module but is numbered among the M02 additions (0233, 0234). There is no relation for "not yet" or "apparent" states, so apparent recovery has no class of its own.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
