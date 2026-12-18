---
id: BCSO:0383
label: Can't-miss hypothesis
module: M08
parent: BCSO:0113
constraints: A11, A12, A32, A51
predicates: none
links:
  - BCSOR:118 BCSO:0115 | member of: the maintained differential, kept there despite low probability
  - BCSOR:090 BCSO:0268 | has loss: the loss from missing it, which justifies retention
  - BCSOR:103 BCSO:0289 | is about: a serious, time-critical hazardous state
  - BCSOR:112 BCSO:0119 | tested by: a test chosen for high sensitivity to rule it out
  - BCSOR:018 BCSO:0130 | constrained by: a low testing threshold set by the asymmetric loss
---
# BCSO:0383 Can't-miss hypothesis

## 1. Identity
ID BCSO:0383, label Can't-miss hypothesis, module M08 Diagnostic Reasoning, release parent BCSO:0113 Hypothesis (RC-3.0 draft, Tier 2).
Definition: "A hypothesis retained in the differential because the loss from missing it is unacceptable, even when its probability is low."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a hypothesis with a declared retention role based on loss, not probability. The same proposition is can't-miss in one context (chest pain in the ED) and not in another (a screening clinic with no symptoms). Parent Hypothesis fits. [authoring judgment]

## 3. Scope and distinctions
Instances: in chest pain, acute coronary syndrome, aortic dissection, pulmonary embolism, tension pneumothorax, tamponade and oesophageal rupture; in a young tachycardic trauma patient attributed to intoxication or anxiety, occult intra-abdominal haemorrhage; in headache, subarachnoid haemorrhage.
- Hypothesis BCSO:0113: the parent; can't-miss adds a loss-based retention rule.
- Differential set BCSO:0115: the set it belongs to.
- Red flag BCSO:0379: a finding that raises a can't-miss hypothesis; the hypothesis can be held without any red flag present.
- Working (most likely) diagnosis: ranked by probability; can't-miss is ranked by expected loss.
- Mechanism hypothesis BCSO:0114: about the mechanism; a can't-miss hypothesis may be a mechanism hypothesis (ongoing bleeding) or a condition label.

## 4. Necessary conditions
- A hypothesis in a declared context.
- A declared loss from missing it that is large relative to the cost of testing (unacceptable under the profile's risk tolerance).
- Retention independent of its rank by probability. If it is retained only because it is likely, it is an ordinary hypothesis.

## 5. Required attributes
- `proposition`, `context` (presenting problem, setting), `prior_probability` (may be low), `loss_if_missed`, `exclusion_criteria` (what rules it out), `exclusion_test`, `status` (open, excluded, confirmed), `status_time` (A02), `profile_ref`.

## 6. Connections
- is_a BCSO:0113 Hypothesis (release parent).
- member of (BCSOR:118) BCSO:0115 Differential set.
- has loss (BCSOR:090) BCSO:0268 Loss.
- is about (BCSOR:103) BCSO:0289 Hazardous state.
- tested by (BCSOR:112) BCSO:0119 Diagnostic test.
- constrained by (BCSOR:018) BCSO:0130 Decision threshold.
- Wanted incoming: Red flag BCSO:0379 is evidence for this class (named in that record's field 24).

## 7. Domain profile bindings
Not warranted: can't-miss status is a context-dependent role of a hypothesis; the underlying conditions are coded, but no terminology codes the role.

## 8. Physiological exemplar
A 22-year-old falls from a bicycle, smells of alcohol and has heart rate 116 beats/min with systolic pressure 118 mmHg. Intoxication and pain explain the tachycardia, and that is the most likely story; occult splenic or hepatic haemorrhage is less likely but must be retained, because in young adults systolic pressure is maintained by compensation until large losses and the loss from missing it is death [S1, high] [authoring judgment]. The hypothesis is closed only by a sensitive test (CT abdomen in the stable patient, serial examination and repeat FAST) or by the passage of time with stable observations. [authoring judgment]

## 9. Failure and pathophysiology
Two failures. Premature closure drops the can't-miss hypothesis once a plausible explanation appears; in a review of 100 internal-medicine diagnostic errors, premature closure was the commonest cognitive contributor [S2, moderate]. Over-retention tests for every remote can't-miss condition in every patient, causing cascades and overdiagnosis. [authoring judgment]

## 10. Observables and measurement
Not observed itself; audited by whether each declared can't-miss hypothesis for the presenting problem was documented as excluded, confirmed or deliberately left open with a safety-netting plan. Missed can't-miss diagnoses are found by case review. [authoring judgment]

## 11. Temporal behaviour
A can't-miss hypothesis has a deadline: its loss grows with delay (haemorrhage, dissection). It can be excluded at a time and must be reopened by new evidence (falling haemoglobin, a new red flag). [authoring judgment]

## 12. Clinical reasoning use
Question: what must I rule out before I act on the most likely diagnosis? The decision-theoretic basis is the threshold model: the testing and treatment thresholds fall as the loss from a missed diagnosis rises relative to the harm of testing or treating [S3, high]. The error from ignoring the class is a missed time-critical diagnosis.

## 13. Intervention and pharmacological evidence
Some can't-miss hypotheses justify empirical treatment before confirmation when the treatment threshold is low, for example antimicrobials within one hour in suspected septic shock [Evidence: guideline] [S4, high]. Others justify only testing, because treatment is harmful if wrong (anticoagulation for suspected dissection would be catastrophic). [Evidence: expert consensus] [authoring judgment]

## 14. Non-biological realization
The worst-case failure hypothesis an incident agent must rule out before closing (data corruption, security breach behind a "flaky" error), retained despite low probability because the loss is unbounded. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Retain h in the differential iff P(h | E) · L_miss(h) ≥ C_test(h) or P(h | E) ≥ p_test(h), where the testing threshold p_test falls as L_miss rises. For a treat-or-not decision the treatment threshold is p* = H / (H + B), with H the harm of treating a non-case and B the net benefit of treating a case [S3, high]. Ranking for testing order is by expected loss P·L_miss, not by P. [authoring judgment]

## 16. Parameters and ranges
- treatment threshold | p_star | H / (H + B) | probability | [S3, high]
- septic shock antimicrobial deadline | t_abx_SS | 1 | h | [S4, high]

## 17. Computational realization
A `CantMiss` flag on hypothesis objects in the RT07 (reasoning engine) differential, set by the profile for each presenting problem. RT09 (assurance kernel) blocks closure of the differential while a can't-miss hypothesis is open and has no exclusion or safety-netting plan; RT08 (planner) orders tests worst-first by expected loss. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0383 in its source basis; the retention rule is enforced through differential preservation (A11) rather than a predicate.

## 19. Executable check
`check_cant_miss(differential, presenting_problem)` lists the profile's can't-miss hypotheses for the problem. It refuses closure of the encounter while any is open without an exclusion test result or a documented safety-netting plan, and refuses removal of one on the grounds of low probability alone.

## 20. Falsifier
If retaining low-probability, high-loss hypotheses until exclusion produced no reduction in missed serious diagnoses compared with probability-ranked closure, at equal or lower testing harm, the loss-based retention rule would be unjustified in that setting.

## 21. Competency questions
- Which can't-miss hypotheses apply to this presenting problem, and which are still open?
- What test or observation excludes each, and has it been done?
- Why was a can't-miss hypothesis left open, and under what safety-netting plan?

## 22. Axiom bindings
- A11 Differential preservation: a can't-miss hypothesis stays representable until excluded.
- A12 Uncertainty explicitness: "not considered" is not "excluded".
- A32 Safety priority: the asymmetric loss dominates efficiency.
- A51 Decision objective explicitness: the loss that justifies retention is declared.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons; shock and abdominal trauma chapters; edition and page to confirm.
- S2: Graber ML, Franklin N and Gordon R, 2005, Diagnostic error in internal medicine, Archives of Internal Medicine 165(13):1493 to 1499.
- S3: Pauker SG and Kassirer JP, 1980, The threshold approach to clinical decision making, New England Journal of Medicine 302(20):1109 to 1117.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: the definition grounds retention in loss but does not mention the cost or harm of testing; without it every remote serious condition is retained. The record adds the testing threshold. No relation expresses "retained because of" loss; has loss BCSOR:090 is used, though its declared domain is an outcome or decision option, not a hypothesis. The Tier 1 Red flag record wanted an evidence-for link to this class.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
