---
id: BCSO:0161
label: Residual deficit
module: M10
parent: Quality
constraints: A02, A22, A46
predicates: P009
links:
  - BCSOR:044 BCSO:0157 | follows: a residual deficit is what remains after a recovery process
  - BCSOR:037 BCSO:0126 | has severity: each residual deficit is graded for severity
  - BCSOR:028 BCSO:0095 | manifests as: the deficit shows as persistent signs, test results or functional limits
  - BCSOR:025 BCSO:0163 | contributes to: a residual deficit can raise the risk of recurrence
---
# BCSO:0161 Residual deficit

## 1. Identity
ID BCSO:0161, label Residual deficit, module M10 Response, Recovery & Prevention, RC-3.0 parent Quality.
RC-3.0 definition: "The magnitude of loss or limitation persisting after a recovery process, whether or not that loss constitutes a dysfunction."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of the system at a time after recovery: the magnitude of a loss or limitation that persists, whether or not that loss amounts to a dysfunction. Parent Quality fits, the class being the graded magnitude rather than the failing process. [authoring judgment]

## 3. Scope and distinctions
An instance is a measured loss that persists after a recovery process has run its course or reached its horizon: after haemorrhagic shock complicated by acute kidney injury, an eGFR that settles at 50 mL/min/1.73 m² from a previous 90.
- Residual dysfunction BCSO:0094: a dysfunction state that persists; residual deficit is the loss or limitation, which may not be a dysfunction (a missing spleen after splenectomy, functioning without it). Test: is a process failing, or is there just less of something?
- Recovery debt BCSO:0171: restoration work or vulnerability still owed after apparent normalization, often invisible in headline function. A residual deficit is a visible, persistent loss. Test: is the loss measurable in function now, or only as hidden vulnerability?
- Functional loss BCSO:0026: any loss of function; residual deficit is the part remaining after recovery.
- Resource deficit BCSO:0057: a shortfall of resource during a perturbation; residual deficit is after recovery.

## 4. Necessary conditions
- A recovery process that has run or reached its horizon.
- A measured loss or limitation relative to a declared reference (pre-injury baseline or reference interval).
- Persistence: present across repeat measurement, not a single low value.

## 5. Required attributes
- `recovery_process_ref`, `domain` (function, structure, reserve), `measure` with unit, `reference` (baseline or interval, A45), `magnitude`, `assessed_at` (A02), `persistence_evidence`, `acceptable_limit` from the profile.

## 6. Connections
- is_a Quality (release parent, upper level).
- follows (BCSOR:044) BCSO:0157 Recovery process.
- has severity (BCSOR:037) BCSO:0126 Severity: chronic kidney disease stage, functional score.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: reduced eGFR, reduced walking distance.
- contributes to (BCSOR:025) BCSO:0163 Recurrence risk: reduced reserve after an incomplete recovery raises the chance of repeat failure.
- Incoming: Recovered state BCSO:0235 is constrained by residual-deficit limits; Reinjury or repeat failure BCSO:0169 is moderated by it.

## 7. Domain profile bindings
In a renal profile, persistent kidney impairment is classified by KDIGO stages of acute kidney disease and chronic kidney disease [S1, high]. The binding belongs to that profile. [authoring judgment]

## 8. Physiological exemplar
Haemorrhagic shock is a recognised cause of acute kidney injury through renal hypoperfusion; some patients do not return to baseline kidney function, leaving a reduced eGFR that persists beyond 90 days and is classed as chronic kidney disease [S1, high] [S2, moderate]. Residual anaemia at discharge is a shorter-lived residual deficit that usually resolves over weeks [S3, high].

## 9. Failure and pathophysiology
Residual deficits arise from irreversible tissue loss (nephron loss, ischaemic muscle injury), incomplete regeneration, or maladaptive repair such as fibrosis [S2, moderate]. The reasoning failure is to call the recovery complete because the acute process ended, without measuring against the pre-injury baseline [authoring judgment].

## 10. Observables and measurement
eGFR (mL/min/1.73 m²) and serum creatinine (µmol/L) at defined intervals, haemoglobin (g/dL), functional scores, strength, cognitive testing; each against a declared baseline or reference interval [S1, high].

## 11. Temporal behaviour
Defined only after recovery has plateaued or reached its horizon; KDIGO uses 90 days to separate acute kidney disease from chronic kidney disease [S1, high]. A residual deficit can still shrink slowly, so it carries an assessment time.

## 12. Clinical reasoning use
Question: what has not come back, and does it matter for future risk and care? Ignoring residual deficits leads to dosing errors (renally cleared drugs), missed follow-up and an over-optimistic recovered-state claim [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: interventions act on the specific organ or function that carries the residual deficit and are recorded in those condition-specific intervention records.

## 14. Non-biological realization
After a flood, a data centre returns to service with one cooling unit permanently lost, so peak capacity is 85 percent of its previous level [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
RD(t) = max(0, y_ref − y(t)) for a declared measure y, evaluated for t ≥ t_plateau or t ≥ t_0 + H_rec, and asserted when RD exceeds measurement noise on repeat measurement; acceptability is RD ≤ RD_max from the profile. [authoring judgment]

## 16. Parameters and ranges
- interval separating acute kidney disease from chronic kidney disease | T_CKD | 90 | days | [S1, high]
- eGFR threshold defining reduced kidney function in CKD | eGFR_CKD | below 60 | mL/min/1.73 m² | [S1, high]

## 17. Computational realization
A `ResidualDeficit` quality created by RT05 (semantic validator) when a recovery process closes with a measure still below reference. RT05 reads it when evaluating P009's ResidualDeficitAcceptable term; RT11 (monitor) schedules follow-up and adjusts downstream constraints (for example renal dosing) [S4, high]. [authoring judgment]

## 18. Predicate roles
- P009 Recovered(Z_[t:t+H], Profile): input. Residual deficit supplies the magnitude that the ResidualDeficitAcceptable conjunct of P009 tests against the profile's acceptable limit; because the class is the magnitude and not a dysfunction claim, a persisting loss that no failing process explains still counts against Recovered once it exceeds that limit. P009 names this class in its source basis, added by RC-3.0 C009 [S5, high].
- An unacceptable residual deficit also makes P010 ApparentRecovery possible, whose definition lists unmet residual-deficit criteria; P010 does not name this class in its source basis [S5, high]. [authoring judgment]

## 19. Executable check
`residual_deficit(measure, reference, recovery_ref, time)` refuses a record with no reference baseline or interval, no recovery-process reference, or a single measurement offered as persistence.

## 20. Falsifier
If deficits recorded under this definition disappeared on repeat measurement as often as they persisted, they were noise or ongoing recovery, not residual deficits.

## 21. Competency questions
- What loss remains after recovery, against which baseline?
- Is it within the profile's acceptable limit for a recovered state?
- Does it change future risk or treatment?

## 22. Axiom bindings
- A02 State-time binding: a residual deficit is assessed at a time after recovery.
- A22 Recovery persistence: its assessment depends on the recovery horizon.
- A46 Outcome realization distinction: meeting some recovery criteria while a deficit remains does not imply global recovery.

## 23. Source register
- S1: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group, 2012, KDIGO Clinical Practice Guideline for Acute Kidney Injury, Kidney International Supplements 2(1):1 to 138.
- S2: Chawla LS, Eggers PW, Star RA and Kimmel PL, 2014, Acute kidney injury and chronic kidney disease as interconnected syndromes, New England Journal of Medicine 371(1):58 to 66.
- S3: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Philadelphia: Elsevier; chapter/page not verified; verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S5: BCSO-UBSRL RC-3.0 release, UBSRL_predicates_v3.0.csv, P009 and P010.

## 24. Known gaps and limitations
RC-3.0 C068 redefined Residual deficit as the magnitude of what persists, whether or not it is a dysfunction, so the boundary against Residual dysfunction BCSO:0094 (M06) is stated in the release rather than left to the authoring judgment in field 3; the release still gives no relation between the two classes. The 90-day CKD threshold is renal-specific; other domains need their own plateau rules. The eGFR threshold of 60 for more than three months is given in the AKI guideline's comparison of AKI, AKD and CKD; table number and page not verified.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
