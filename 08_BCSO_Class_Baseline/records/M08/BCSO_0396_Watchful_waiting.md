---
id: BCSO:0396
label: Watchful waiting
module: M08
parent: BCSO:0274
constraints: A11, A12, A32, A36, A51
predicates: none
links:
  - BCSOR:092 BCSO:0272 | has risk tolerance: the declared level of risk under which deferral is acceptable
  - BCSOR:044 BCSO:0456 | precedes: the scheduled reassessment that ends or renews the wait
  - BCSOR:118 BCSO:0154 | has member: the tripwires (escalation criteria) that end the wait early
  - BCSOR:042 BCSO:0379 | contraindicated by: a red flag, which blocks deferral
  - BCSOR:018 BCSO:0130 | constrained by: valid only while the estimated probability stays below the test or treatment threshold
  - BCSOR:088 BCSO:0266 | has objective: avoiding overtesting and overtreatment without increasing harm from delay
---
# BCSO:0396 Watchful waiting

## 1. Identity
ID BCSO:0396, label Watchful waiting, module M08 Diagnostic Reasoning, release parent BCSO:0274 Decision policy (RC-3.0 draft, Tier 2).
Definition: "A decision policy that defers intervention or further testing under acceptable risk while scheduling reassessment, using the passage of time as diagnostic evidence."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a sequential decision policy (defer, observe, reassess, act on tripwire). Parent Decision policy fits. [authoring judgment]

## 3. Scope and distinctions
Instances: non-operative management of blunt splenic injury in a haemodynamically stable patient with serial examination and haemoglobin; observation without antibiotics for selected children with acute otitis media for 48 to 72 hours; active monitoring of low-risk prostate cancer.
- Decision policy BCSO:0274: the parent; watchful waiting is deferral with scheduled reassessment.
- Safety-netting plan BCSO:0394: the communicated contingency; watchful waiting is the policy it supports.
- Reassessment (BCSO:0456, Tier 1): the scheduled step within the policy.
- Neglect or loss to follow-up: deferral without scheduled reassessment is not watchful waiting.
- Supportive intervention BCSO:0136: may run during the wait (analgesia); watchful waiting defers the definitive intervention or test, not all care.

## 4. Necessary conditions
- A decision to defer an intervention or further test.
- An acceptable risk of deferral, declared.
- Scheduled reassessment with tripwires, using change over time as evidence. Without scheduled reassessment it is not this class.

## 5. Required attributes
- `deferred_action`, `rationale`, `risk_estimate` and `risk_tolerance`, `reassessment_schedule`, `tripwires[]` (for example haemodynamic instability, haemoglobin fall, fever after 48 hours), `horizon`, `responsible_role`, `exit_criteria` (resolution, act, continue), `started_at` (A02), `consent` or shared decision record.

## 6. Connections
- is_a BCSO:0274 Decision policy (release parent).
- has risk tolerance (BCSOR:092) BCSO:0272 Risk tolerance.
- precedes (BCSOR:044) BCSO:0456 Reassessment.
- has member (BCSOR:118) BCSO:0154 Escalation criterion: tripwires.
- contraindicated by (BCSOR:042) BCSO:0379 Red flag.
- constrained by (BCSOR:018) BCSO:0130 Decision threshold.
- has objective (BCSOR:088) BCSO:0266 Objective.
- Incoming: Overdiagnosis BCSO:0392 is mitigated by it.

## 7. Domain profile bindings
Not warranted: watchful waiting is coded inconsistently across terminologies (as a procedure or a plan status), and no clean single code matches the class across domains.

## 8. Physiological exemplar
A haemodynamically stable patient with a blunt splenic injury on CT is admitted for non-operative management: serial abdominal examination, serial haemoglobin and vital signs, with angiography or operation if he becomes unstable or shows ongoing bleeding. EAST guidance recommends non-operative management for haemodynamically stable patients without peritonitis, in a setting able to monitor and operate if needed [S1, high]. Time is the test: stable observations and haemoglobin over 24 to 48 hours lower the probability of continued bleeding. [authoring judgment] For acute otitis media, the AAP guideline allows observation with close follow-up in selected children, with antibiotics if no improvement in 48 to 72 hours [S2, high].

## 9. Failure and pathophysiology
Failure modes are missed tripwires (no one reassesses, or a falling heart rate in phase II decompensation is read as improvement), deferral when a red flag is present, and loss to follow-up. In non-operative splenic management, failure (need for later intervention) is more likely with higher injury grade, so the policy must be stratified [S1, high]. Compensated haemorrhage can look stable until it is not. [authoring judgment]

## 10. Observables and measurement
The tripwire variables (heart rate, blood pressure, haemoglobin in g/L, symptoms), adherence to the reassessment schedule, rate of conversion to intervention, harm during the wait, and outcomes compared with immediate intervention [S1, high] [S3, high].

## 11. Temporal behaviour
Defined by its reassessment interval and horizon: hours in trauma, days in otitis media, months to years in prostate cancer. The evidence value of time rests on the natural history: a self-limiting or indolent course reveals itself over the interval. [authoring judgment]

## 12. Clinical reasoning use
Question: is it safe and useful to wait and watch, and what would make me act? It avoids tests and treatments with harms greater than benefits and lets the natural history discriminate. The error from ignoring it is overtesting and overtreatment; the error from misusing it is delay in a time-critical condition. [authoring judgment]

## 13. Intervention and pharmacological evidence
In ProtecT, active monitoring of localized prostate cancer gave 10-year prostate-cancer mortality similar to surgery or radiotherapy, with more disease progression and metastasis in the monitoring arm [Evidence: RCT] [S3, high]. Non-operative management of stable blunt splenic injury is guideline practice [Evidence: guideline] [S1, high]. Observation of selected children with acute otitis media is a guideline option [Evidence: guideline] [S2, high]. Beta-blockade during the wait blunts the heart-rate tripwire [Evidence: mechanistic] [authoring judgment].

## 14. Non-biological realization
Monitored deferral: hold off on a risky remediation of a suspected but uncertain fault, watch metrics with tripwires (error budget burn rate), and act if a threshold is crossed or at the review time. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Policy π_WW: at each reassessment time t_k, observe x(t_k); if any tripwire c_j(x) fires, act; else if P(h | x(t_0..t_k)) < p_test and t_k < H, continue; else exit. The passage of time updates P(h | no tripwire by t) = P(h) S_h(t) / [P(h) S_h(t) + (1 − P(h)) S_¬h(t)], where S(t) is the probability of remaining tripwire-free to t under each hypothesis. [authoring judgment]

## 16. Parameters and ranges
- otitis media observation window before antibiotics | t_obs_AOM | 48 to 72 | h | [S2, high]
- tripwire survival function under hypothesis h | S_h | condition-specific | probability | [authoring judgment]

## 17. Computational realization
A `WatchfulWaiting` policy object in RT08 (planner) that schedules reassessments and holds tripwires; RT11 (monitor) evaluates tripwires on each new observation and at each scheduled time and raises an obligation to act; RT09 (assurance kernel) refuses starting the policy while a red flag is active and refuses expiry of a reassessment without an owner. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0396 in its source basis; the policy's tripwires reach predicates as escalation criteria and reassessment triggers.

## 19. Executable check
`validate_watchful_waiting(w)` requires deferred action, risk tolerance, reassessment schedule, tripwires and responsible role. It refuses the policy when a red flag is present, refuses it without a scheduled reassessment, and refuses reading a falling heart rate in a bleeding patient as a reassuring tripwire value.

## 20. Falsifier
If, in a condition where watchful waiting is used, deferral with scheduled reassessment produced more harm than immediate intervention without reducing tests or treatments, the policy would be unjustified for that condition; if observation over the interval changed no posterior probabilities, time would not be acting as diagnostic evidence.

## 21. Competency questions
- What action is deferred, under what risk tolerance, until when?
- Which tripwires end the wait, and has any fired?
- Is any red flag present that forbids waiting?

## 22. Axiom bindings
- A11 Differential preservation: the deferred hypothesis stays open and watched.
- A12 Uncertainty explicitness: waiting is a declared response to uncertainty, not a default.
- A32 Safety priority: tripwires and red flags override deferral.
- A36 Reversibility awareness: waiting is preferred when the deferred action is hard to reverse (splenectomy, prostatectomy).
- A51 Decision objective explicitness: the objective and accepted risk are stated.

## 23. Source register
- S1: Stassen NA et al., 2012, Selective nonoperative management of blunt splenic injury: an Eastern Association for the Surgery of Trauma practice management guideline, Journal of Trauma and Acute Care Surgery 73(5 Suppl 4):S294 to S300.
- S2: Lieberthal AS et al., 2013, The diagnosis and management of acute otitis media, American Academy of Pediatrics clinical practice guideline, Pediatrics 131(3):e964 to e999.
- S3: Hamdy FC et al., 2016, 10-year outcomes after monitoring, surgery, or radiotherapy for localized prostate cancer, New England Journal of Medicine 375(15):1415 to 1424.

## 24. Known gaps and limitations
Release finding: the definition covers both diagnostic waiting (test of time) and therapeutic deferral (active monitoring of cancer), which have different evidence bases and horizons; the record keeps both and asks for the deferred action to be declared. Contraindicated by BCSOR:042 to Red flag BCSO:0379 reads the policy as a decision; the frozen domain allows it. Relation wished: "uses as evidence" for time itself.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
