---
id: BCSO:0674
label: Metacognitive monitoring
module: M23
parent: BCSO:0015
constraints: A12, A39
predicates: none
links:
  - BCSOR:117 BCSO:0378 | has quality: monitoring is good to the degree its confidence is calibrated against outcomes
  - BCSOR:112 BCSO:0113 | tests: monitoring evaluates the system's own current hypothesis or answer
  - BCSOR:025 BCSO:0125 | monitoring contributes the confidence a clinician attaches to a diagnosis
  - BCSOR:014 BCSO:0031 | feeds back to: confidence and error signals return to the controller that decides to act, seek evidence or stop
  - BCSOR:105 BCSO:0177 | triggers: low confidence or a detected error triggers escalation or abstention
---
# BCSO:0674 Metacognitive monitoring

## 1. Identity
ID BCSO:0674, label Metacognitive monitoring, module M23 Cognition & Learning, parent BCSO:0015 System process. Tier 1, RC-3.0 draft addition.
Definition: "A process by which a system evaluates its own cognitive processing, producing confidence judgments and detecting errors or conflict."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process whose object is another process of the same system (second-order). Parent System process fits. Its outputs are confidence judgments and error or conflict signals. [authoring judgment]

## 3. Scope and distinctions
An instance needs a first-order cognitive process, a second-order evaluation of it by the same system, and an output (confidence, error detection, conflict signal). A clinician who pauses before discharging a trauma patient because "something does not fit" about a heart rate of 110 with normal pressure is one; a sepsis model that abstains when its predictive uncertainty is high is another.
- Diagnostic confidence BCSO:0125: the degree of support assigned to a diagnosis on a declared scale; one output of monitoring, not the process.
- Probabilistic calibration BCSO:0378: a quality of the monitoring (agreement of confidence with outcome frequency); monitoring can exist and be poorly calibrated.
- Human review BCSO:0175: evaluation by another agent; metacognition is self-evaluation. Test: is the evaluator the same system?
- Attention BCSO:0668: selects inputs; monitoring evaluates processing.
- Wanted Tier 2 neighbour: Executive control BCSO:0688, which uses monitoring outputs (field 24).

## 4. Necessary conditions
- A first-order process to evaluate. With nothing to evaluate there is no metacognition.
- Evaluation by the same system. External review is a different class.
- An output (confidence, error or conflict signal) available to guide further processing. An evaluation that changes nothing and is reported nowhere cannot be detected.

## 5. Required attributes
- `monitored_process_ref`, `system_ref`.
- `output_type` in {confidence, error_detection, conflict}; `confidence_scale` and value.
- `calibration_record` (past confidence against outcomes) and `time`.

## 6. Connections
- is_a BCSO:0015 System process.
- has quality (BCSOR:117) BCSO:0378 Probabilistic calibration: monitoring is judged by calibration.
- tests (BCSOR:112) BCSO:0113 Hypothesis: it evaluates the current answer.
- contributes to (BCSOR:025) BCSO:0125 Diagnostic confidence: confidence assigned to a diagnosis.
- feeds back to (BCSOR:014) BCSO:0031 Controller: confidence gates action.
- triggers (BCSOR:105) BCSO:0177 Escalation: low confidence or a detected error should escalate.

## 7. Domain profile bindings
Not warranted: metacognitive monitoring has no clinical terminology code; its disorders (anosognosia) are coded, the process is not.

## 8. Physiological exemplar
An error-related negativity in the EEG peaks within roughly 100 ms after an erroneous response, before external feedback, indicating rapid internal error detection [S1, moderate]; conflict between competing responses is monitored and recruits control, with anterior cingulate cortex implicated [S2, moderate]. Clinical exemplar: in a vignette study of 118 physicians, diagnostic accuracy fell from 55.3 percent on easier cases to 5.8 percent on difficult ones while mean confidence fell only from 7.2 to 6.4 on a 10-point scale, and low confidence did not prompt more requests for tests or second opinions [S3, moderate].

## 9. Failure and pathophysiology
Overconfidence is a recognized contributor to diagnostic error [S4, moderate]; physicians' self-assessment correlates poorly with external measures of competence, and least well among the least skilled [S5, moderate]. Anosognosia (unawareness of a deficit after brain injury) is a neurological failure of self-monitoring [authoring judgment]. In artificial systems: modern deep networks are often miscalibrated, typically overconfident [S6, moderate]. Reasoning failure: treating a confidence report as evidence of accuracy without a calibration record (A12).

## 10. Observables and measurement
Confidence ratings; type-2 sensitivity (how well confidence discriminates correct from incorrect answers), measured as meta-d′ and the ratio meta-d′/d′ [S7, high] [S8, high]; calibration curves, expected calibration error and Brier score; the error-related negativity [S1, moderate]. A clinician's calibration requires a log of confidence and later-verified diagnoses. [authoring judgment]

## 11. Temporal behaviour
Error detection is fast (within about 100 ms of the error) [S1, moderate]; confidence judgments form during and after the decision and can continue to update post-decision [S9, moderate]. Calibration of a clinician or model drifts with case mix and requires periodic re-measurement. [authoring judgment]

## 12. Clinical reasoning use
Question: how sure should I be, and is this the moment to stop, gather more evidence or ask for help? Ignoring it gives premature closure: confident wrong diagnoses with no trigger to escalate [S4, moderate] [S3, moderate]. A missed haemorrhage often follows high confidence in a benign explanation for tachycardia (pain, anxiety). [authoring judgment]

## 13. Intervention and pharmacological evidence
- Cognitive forcing strategies and deliberate "what else could this be?" checks are recommended to counter premature closure and overconfidence [Evidence: expert consensus] [S10, moderate].
- Because self-assessment is unreliable, external feedback and audit are recommended over self-assessment for identifying learning needs [Evidence: observational] [S5, moderate].
- Post-hoc temperature scaling improves calibration of neural network classifiers on held-out data [Evidence: observational] [S6, moderate].

## 14. Non-biological realization
Calibrated confidence outputs, self-verification steps, uncertainty-triggered abstention or deferral to a human in a deployed model; an early-warning system that reports its confidence and abstains outside its training distribution. Mapping kind: functional; TM0. Whether a model's confidence output is "metacognition" or a first-order output is contested: it is metacognitive only if computed by a process evaluating the first-order computation. [authoring judgment]

## 15. Mathematical representation
Type-1 sensitivity d′ = z(H) − z(FA). Type-2: confidence c_i for trial i with correctness o_i ∈ {0,1}; meta-d′ is the d′ that would produce the observed type-2 ROC under an ideal observer, and M = meta-d′/d′ (M = 1 metacognitively ideal) [S8, high]. Calibration: for bins b, ECE = Σ_b (n_b/N)·abs(acc_b − conf_b); Brier = (1/N)·Σ_i (p_i − o_i)². Conflict (connectionist account): E_conflict = Σ_{i≠j} a_i·a_j over competing response units [S2, moderate]. Decision gate: act if c ≥ τ_act, escalate or abstain if c < τ_act.

## 16. Parameters and ranges
- physician diagnostic accuracy, easier versus difficult vignettes | acc_easy, acc_hard | 55.3 and 5.8 | percent | [S3, moderate]
- physician confidence, easier versus difficult vignettes | conf_easy, conf_hard | 7.2 and 6.4 | points on 0 to 10 scale | [S3, moderate]
- error-related negativity peak latency after error | t_ERN | about 50 to 100 | ms | [S1, moderate]
- metacognitive efficiency of an ideal observer | M | 1 | dimensionless | [S8, high]

## 17. Computational realization
A `ConfidenceAssessment` attached to each consequential output: value, scale, method, calibration reference. RT05 (semantic validator) refuses a confidence value with no scale or calibration reference. RT09 (assurance kernel) uses calibrated confidence below threshold to require abstention or escalation (P016). RT11 (monitor) maintains running calibration for each agent or model and raises an event when calibration degrades. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P016 SafeAbstentionRequired fires when evidence or monitoring is insufficient; metacognitive confidence below threshold is the self-generated input that can make it fire. P006 EvidenceSufficient uses uncertainty policy, which consumes calibrated confidence.

## 19. Executable check
Given an instance, verify the monitored process, the output type and a calibration record. It refuses a confidence judgment with no scale, refuses to treat an uncalibrated confidence as satisfying an uncertainty policy, and returns UNKNOWN for calibration when fewer than a profile-set number of verified outcomes exist.

## 20. Falsifier
If confidence ratings showed no relation to accuracy (meta-d′ near zero) across tasks in healthy participants while behaviour still changed adaptively after errors, the record's claim that a self-evaluative process produces both confidence and error correction would be wrong.

## 21. Competency questions
- How confident is the system in this output, and how well has its confidence matched outcomes in the past?
- Did low confidence or a detected error lead to escalation or more evidence?
- Is this agent overconfident on this class of case?

## 22. Axiom bindings
- A12 Uncertainty explicitness: low confidence must be carried, not collapsed into a definite answer.
- A39 Model-error allowance: self-monitoring is one way a system represents its own model inadequacy.

## 23. Source register
- S1: Gehring WJ, Goss B, Coles MGH, Meyer DE and Donchin E, 1993, A neural system for error detection and compensation, Psychological Science 4(6):385 to 390.
- S2: Botvinick MM, Braver TS, Barch DM, Carter CS and Cohen JD, 2001, Conflict monitoring and cognitive control, Psychological Review 108(3):624 to 652.
- S3: Meyer AND, Payne VL, Meeks DW, Rao R and Singh H, 2013, Physicians' diagnostic accuracy, confidence, and resource requests: a vignette study, JAMA Internal Medicine 173(21):1952 to 1958.
- S4: Berner ES and Graber ML, 2008, Overconfidence as a cause of diagnostic error in medicine, American Journal of Medicine 121(5 Suppl):S2 to S23.
- S5: Davis DA et al., 2006, Accuracy of physician self-assessment compared with observed measures of competence: a systematic review, JAMA 296(9):1094 to 1102.
- S6: Guo C, Pleiss G, Sun Y and Weinberger KQ, 2017, On calibration of modern neural networks, Proceedings of the 34th International Conference on Machine Learning, PMLR 70:1321 to 1330.
- S7: Fleming SM and Lau HC, 2014, How to measure metacognition, Frontiers in Human Neuroscience 8:443.
- S8: Maniscalco B and Lau H, 2012, A signal detection theoretic approach for estimating metacognitive sensitivity from confidence ratings, Consciousness and Cognition 21(1):422 to 430.
- S9: Yeung N and Summerfield C, 2012, Metacognition in human decision-making: confidence and error monitoring, Philosophical Transactions of the Royal Society B 367(1594):1310 to 1321.
- S10: Croskerry P, 2003, The importance of cognitive errors in diagnosis and strategies to minimize them, Academic Medicine 78(8):775 to 780.

## 24. Known gaps and limitations
- Wanted link (Tier 2): BCSOR:014 BCSO:0688 Executive control (monitoring feeds control), Tier 2.
- The definition bundles confidence, error detection and conflict detection, which are dissociable in neuroscience; profiles may need to separate them.
- Anosognosia is cited from authoring judgment only; a clinical source should be added.
- Relation wished: "monitors / monitored by" (second-order process to first-order process); tests (BCSOR:112) is the nearest.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
