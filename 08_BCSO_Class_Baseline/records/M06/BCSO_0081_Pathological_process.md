---
id: BCSO:0081
label: Pathological process
module: M06
parent: Process
constraints: A10, A14
predicates: none
links:
  - BCSOR:025 BCSO:0080 | contributes to: the process produces and maintains a pathological state
  - BCSOR:026 BCSO:0116 | mediated by: the process runs through a named mechanism
  - BCSOR:023 BCSO:0050 | depletes: ongoing pathological processes consume reserve
  - BCSOR:073 BCSO:0224 | changes at rate: a pathological process has a rate, such as a bleeding rate
---
# BCSO:0081 Pathological process

## 1. Identity
ID BCSO:0081, label Pathological process, module M06 Dysfunction & Pathology, RC-3.0 parent Process.
RC-3.0 definition: "An occurring process that produces, maintains, or propagates dysfunction or damage."
Development record. RC-3.0 definition controls.

## 2. Ontological category
A process (an occurrent). Parent Process fits, and RC-3.0 puts the occurrence in the definition itself: the class is the process actually unfolding, not the pattern that explains it. It is defined by its effect, dysfunction or damage, not by its kind. [authoring judgment]

## 3. Scope and distinctions
An instance is a process that is unfolding, with a named effect it produces, maintains or propagates. Ongoing bleeding from a liver laceration; fibrinolysis consuming clot in trauma; ischaemia-reperfusion injury.
- Pathological state BCSO:0080: what holds at a time; the process is what happens over time.
- Failure mechanism BCSO:0082: the causal structure or pattern that explains how a failure mode or dysfunctional state is generated, which may be a standing arrangement and need not be a process at all. A pathological process is the occurrence; the mechanism is the explanation of how it works.
- Progression BCSO:0090: worsening of a dysfunctional process over time; a stable ongoing process is pathological without progressing.
- Cascade BCSO:0091: a pathological process that propagates through successive parts.
- Compensation BCSO:0065: also a process during dysfunction, but it preserves function; compensation that itself causes damage is Maladaptation BCSO:0075.

## 4. Necessary conditions
- An occurring process with a start and, if ended, an end.
- A named dysfunction or damage it produces, maintains or propagates.
- A stated causal link from process to effect under a declared model (A14).

## 5. Required attributes
- `process_type`, `effect_ref` (dysfunction or damage), `mechanism_ref`, `start_time`, `rate` with unit where measurable, `scale`, `evidence_refs`.

## 6. Connections
- is_a Process (release parent, BCSO:0014 in M02).
- contributes to (BCSOR:025) BCSO:0080 Pathological state: bleeding contributes to haemorrhagic shock together with other causes.
- mediated by (BCSOR:026) BCSO:0116 Mechanism: the named causal mechanism, such as vessel disruption or hyperfibrinolysis.
- depletes (BCSOR:023) BCSO:0050 Reserve capacity: each minute of bleeding draws down volume and oxygen-carrying reserve.
- changes at rate (BCSOR:073) BCSO:0224 Rate of change: bleeding rate in mL/min.
- Incoming: Etiologic factor BCSO:0083 contributes to it; Secondary dysfunction BCSO:0093 follows it.

## 7. Domain profile bindings
Not warranted: pathological processes are coded by specific type in clinical profiles, with no general code.

## 8. Physiological exemplar
Ongoing haemorrhage from a solid-organ injury is a pathological process: it depletes circulating volume and red cell mass, reducing oxygen delivery, until stopped by haemostasis or surgery [S1, high]. Acute traumatic coagulopathy is a second process that sustains bleeding: in 1,088 severely injured patients it was present on arrival in about 24 percent, tracked injury severity rather than the volume of intravenous fluid given, and was associated with higher mortality (46 versus 11 percent) [S2, moderate]. That hypoperfusion drives it comes from later work not in this register [authoring judgment].

## 9. Failure and pathophysiology
Processes that feed back on their own drivers accelerate: bleeding causes hypoperfusion, acidosis and hypothermia, which impair coagulation and increase bleeding [S3, moderate]. A reasoning failure is to treat the effect while the process continues, for example filling the circulation while bleeding is uncontrolled [S1, high].

## 10. Observables and measurement
Measured through its rate or products: drain output or transfusion requirement (mL/h, units/h), falling haemoglobin (g/dL), viscoelastic tests of clot formation and lysis [S1, high] [S4, high].

## 11. Temporal behaviour
Has a start, a rate that may change, and an end when the process is stopped. Bleeding acts in minutes; fibrotic or degenerative processes over years. [authoring judgment]

## 12. Clinical reasoning use
Question: what is still happening that produces the dysfunction, and is it still going on? Ignoring the class leads to treating a static picture when the deficit is growing [S1, high].

## 13. Intervention and pharmacological evidence
Stop the process: haemorrhage control by surgery or angioembolization [Evidence: guideline] [S4, high]. Tranexamic acid, started within 8 hours of injury, reduced all-cause death and death due to bleeding in the CRASH-2 trial, acting against the fibrinolytic process; guidelines restrict its use to within 3 hours of injury on the basis of later analyses [S4, high] [Evidence: RCT] [S5, high].

## 14. Non-biological realization
A runaway log write filling a disk: a process that produces damage (loss of write capacity) until stopped. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A process P with effect rate r_P(t) on a damage or deficit variable D: dD/dt = r_P(t) − repair(t). P is pathological on the interval where r_P(t) > 0 and D moves away from its reference.

## 16. Parameters and ranges
Not warranted: rates are specific to each process type and are declared in the profile for that process.

## 17. Computational realization
A `PathologicalProcess` object with start time, rate channel and effect reference. RT11 (monitor) integrates its rate to update the deficit; RT07 links it to the mechanism hypothesis it instantiates; RT05 refuses a causal effect link with no declared model (A14). [authoring judgment]

## 18. Predicate roles
No release predicate names Pathological process. An active process keeps DeficitPersists true in P002 Compensated and blocks P009 Recovered [S6, high]. [authoring judgment]

## 19. Executable check
A validator refuses a pathological process with no effect reference, refuses one with no start time, and refuses a "causes" link from the process to its effect without a declared causal model.

## 20. Falsifier
If stopping the declared process (for example confirmed haemostasis) leaves the dysfunction growing at the same rate, the process was not the producer of that dysfunction.

## 21. Competency questions
- Which process is producing or maintaining the dysfunction now?
- At what rate is it acting, and is it still active?
- Through which mechanism does it act?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the mechanism mediating the process is represented separately from its evidence.
- A14 Causal-claim burden: the link from process to effect needs a declared causal model.

## 23. Source register
- S1: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock chapter (chapter/page not verified); verified 2026-12-18.
- S2: Brohi K, Singh J, Heron M and Coats T, 2003, Acute traumatic coagulopathy, Journal of Trauma 54(6):1127 to 1130, doi:10.1097/01.TA.0000069184.82147.06, PMID 12813333; verified 2026-12-18.
- S3: Kashuk JL, Moore EE et al., 1982, Major abdominal vascular trauma: a unified approach, Journal of Trauma 22(8):672 to 679, doi:10.1097/00005373-198208000-00004, PMID 6980992; verified 2026-12-18.
- S4: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S5: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P002 and P009.

## 24. Known gaps and limitations
RC-3.0 C082 reworded this definition to "an occurring process" and Failure mechanism BCSO:0082 to the explanatory structure, so the occurrence-versus-explanation boundary is now stated in the release rather than left to this record. RC-3.0 also carries a Damage class (BCSO:0342, a Quality), so "damage" in the definition now resolves to a class; damage and dysfunction remain distinct, and under C059 damage need not impair function at all.
Source check 2026-12-18: S2 (Brohi 2003) shows acute traumatic coagulopathy tied to injury severity on arrival, not to hypoperfusion; the field 8 claim was rewritten to the abstract's findings and the hypoperfusion mechanism marked authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
