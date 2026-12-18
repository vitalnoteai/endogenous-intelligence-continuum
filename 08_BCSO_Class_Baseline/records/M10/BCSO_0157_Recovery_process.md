---
id: BCSO:0157
label: Recovery process
module: M10
parent: Process
constraints: A07, A22, A23, A47
predicates: P010
links:
  - BCSOR:016 BCSO:0051 | draws on reserve: recovery draws on reserve set aside for repair
  - BCSOR:017 BCSO:0050 | replenishes: recovery restores reserve capacity consumed during the perturbation
  - BCSOR:050 BCSO:0165 | meets recovery criterion: the process is judged by progress toward a declared recovery criterion
  - BCSOR:018 BCSO:0167 | constrained by: recovery must be demonstrated within a declared recovery horizon
  - BCSOR:026 BCSO:0056 | mediated by: recovery works through replenishment processes
  - BCSOR:044 BCSO:0235 | precedes: a successful recovery process precedes a recovered state
---
# BCSO:0157 Recovery process

## 1. Identity
ID BCSO:0157, label Recovery process, module M10 Response, Recovery & Prevention, RC-3.0 parent Process.
RC-3.0 definition: "A process through which defined function, viable state, reserve, or acceptable burden is restored toward a declared recovery criterion."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process, directed toward a criterion. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance restores at least one of function, viable state, reserve or burden toward a declared criterion: after haemorrhage control, lactate clearance, plasma volume refill, erythropoiesis and repayment of oxygen debt.
- Recovered state BCSO:0235: the end state. A process can be under way without the state being reached (A47). Test: is it ongoing change or a state meeting all criteria?
- Compensation BCSO:0065: holds function while the deficit persists; recovery removes the deficit (A07). Test: is the deficit getting smaller?
- Rehabilitation BCSO:0159: a structured, planned process; recovery may be spontaneous. Rehabilitation can be part of recovery.
- Reconditioning BCSO:0160: restores reserve or capacity after inactivity or depletion; a narrower kind of recovery.
- Stabilized state BCSO:0156: deterioration has stopped; restoration need not have begun.

## 4. Necessary conditions
- A declared recovery criterion.
- A declared target among function, viable state, reserve or burden.
- Measured movement toward the criterion over time. Without movement it is not recovery, whatever the intent.

## 5. Required attributes
- `criterion_ref`, `targets[]` (function, viability, reserve, burden), `start` (A02), `horizon_ref` (A22), `reserve_drawn`, `progress` per target, `compensation_dependence`.

## 6. Connections
- is_a Process (release parent, upper level).
- draws on reserve (BCSOR:016) BCSO:0051 Recovery reserve: hepatic and renal lactate clearance, marrow capacity.
- replenishes (BCSOR:017) BCSO:0050 Reserve capacity: plasma volume, red cell mass, glycogen.
- meets recovery criterion (BCSOR:050) BCSO:0165 Recovery criterion.
- constrained by (BCSOR:018) BCSO:0167 Recovery horizon.
- mediated by (BCSOR:026) BCSO:0056 Replenishment.
- precedes (BCSOR:044) BCSO:0235 Recovered state.
- Incoming: Recovery reserve BCSO:0051 is realized in it; Rehabilitation BCSO:0159 can be part of it.

## 7. Domain profile bindings
Not warranted: Recovery process is domain-neutral; specific recovery markers such as lactate clearance are coded in domain profiles, not this class.

## 8. Physiological exemplar
After haemorrhage is controlled: transcapillary refill and renal salt and water retention restore plasma volume over one to three days; erythropoietin-driven erythropoiesis restores red cell mass over weeks; lactate is cleared, mainly by liver and kidney, over hours once perfusion is restored [S1, high]. A model built on data from animal haemorrhagic shock suggests that the amount of oxygen debt repaid in the first 2 hours of resuscitation, rather than restoration of volume per se, influences the likelihood of organ damage [S2, low].

## 9. Failure and pathophysiology
Recovery stalls when recovery reserve is exhausted (hepatic dysfunction slowing lactate clearance), when a complication adds new demand, or when compensation has burned the reserve recovery needs [authoring judgment]. The reasoning failure is apparent recovery: headline variables normalize (pressure, heart rate) while lactate, base deficit, reserve or burden criteria remain unmet [S3, high].

## 10. Observables and measurement
Progress markers per target: lactate clearance (percent per interval), base deficit (mmol/L), haemoglobin and reticulocytes over days, urine output (mL/kg/h), vasopressor dose falling to zero [S1, high] [S4, high].

## 11. Temporal behaviour
Multi-scale: hours (lactate), days (plasma volume, organ function), weeks (red cells, muscle). Its horizon must match the slowest target the criterion includes (A22) [S1, high].

## 12. Clinical reasoning use
Question: is the deficit actually being repaid, or only hidden? Ignoring the distinction from compensation leads to early step-down and missed oxygen debt [authoring judgment].

## 13. Intervention and pharmacological evidence
The European trauma guideline recommends serial lactate or base deficit measurement to monitor bleeding and shock, which is how the progress of recovery from hypoperfusion is tracked [Evidence: guideline] [S4, high].

## 14. Non-biological realization
After a data-centre power loss, rebuilding RAID arrays from parity, re-replicating storage and draining the request backlog, each tracked against a declared restore criterion [authoring judgment]. Mapping kind: control; TM0.

## 15. Mathematical representation
A trajectory x(t) on [t_0, t_0 + H] with distance to criterion d(t) = dist(x(t), C_rec); recovery process holds on an interval when d is decreasing beyond noise, ḋ(t) < −ε, for the targets declared, without rising compensatory effort. Oxygen debt repaid: ∫ (VO2(τ) − VO2_baseline) dτ over the recovery interval. [authoring judgment]

## 16. Parameters and ranges
- plasma volume restoration time after haemorrhage | T_pl | about 1 to 3 | days | [S1, high]
- red cell mass restoration time | T_rbc | about 3 to 6 | weeks | [S1, high]
- lactate level above which hypoperfusion concern persists | Lac | above 2 | mmol/L | [S3, high]

## 17. Computational realization
A `RecoveryProcess` record opened when a recovery criterion and horizon are declared. RT11 (monitor) tracks progress per target and holds the recovery obligation until criteria are met; RT05 (semantic validator) evaluates P010 at each step and refuses to treat headline normalization as Recovered [S5, high]. [authoring judgment]

## 18. Predicate roles
- P010 ApparentRecovery(Z_t, Profile): P010 names BCSO:0157 in its release source. While a recovery process is under way, a normalized headline function with unmet criteria makes P010 TRUE [S6, high].
- P009 Recovered is the predicate that closes the process; this class is an indirect input through progress toward criteria [S6, high].

## 19. Executable check
`recovery_process(criterion, horizon, trajectory)` refuses a process with no criterion or horizon, refuses to label as recovery a trajectory with no reduction in deficit (compensation only), and refuses to close the process on headline variables alone.

## 20. Falsifier
If, for patients in whom this record reports recovery under way, deficit markers (lactate, base deficit, reserve measures) are no more likely to improve over the horizon than in patients in whom it reports none, the process is not being detected.

## 21. Competency questions
- Which targets are being restored, and how fast relative to the horizon?
- Is the deficit falling, or is function held by compensation?
- Is this apparent recovery?

## 22. Axiom bindings
- A07 Compensation distinction: holding function is not recovery.
- A22 Recovery persistence: recovery references criteria and a horizon.
- A23 Recovery burden test: recovery is not inferred while output depends on unacceptable compensatory burden.
- A47 Recovery process/state distinction: the process is distinct from the recovered state and from the assertion that criteria are met.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Philadelphia: Elsevier; chapter/page not verified; verified 2026-12-18.
- S2: Barbee RW, Reynolds PS and Ward KR, 2010, Assessing shock resuscitation strategies by oxygen debt repayment, Shock 33(2):113 to 122, doi:10.1097/SHK.0b013e3181b8569d (review); verified 2026-12-18.
- S3: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8).
- S4: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23:98.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P009 and P010.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): P010 ApparentRecovery names this process in its source basis, but ApparentRecovery is a property of a state, not of the process; BCSO:0235 is the better anchor, and the process link reads as "during recovery". There is no relation saying a recovery process repays Recovery debt BCSO:0171. The lactate threshold is borrowed from Sepsis-3 as a flag only.
Source check 2026-12-18: S2 (Barbee 2010) is a model-based review; its claim was restated to what the abstract reports (debt repaid in the first 2 hours influences organ damage), graded low, and removed from the hepatic-reserve claim.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
