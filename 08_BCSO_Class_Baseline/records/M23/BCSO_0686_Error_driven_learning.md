---
id: BCSO:0686
label: Error-driven learning
module: M23
parent: BCSO:0672
constraints: A35, A39
predicates: none
links:
  - BCSOR:026 BCSO:0677 | mediated by: each update is driven by the signed discrepancy between output and the supplied target
  - BCSOR:001 BCSO:0669 | has part: credit assignment, distributing the error to the parameters responsible (for example backpropagation), is part of error-driven learning
  - BCSOR:059 BCSO:0702 | governed by: the update follows a declared plasticity rule (delta rule, gradient descent, climbing-fibre-gated long-term depression)
  - BCSOR:003 BCSO:0038 | error-driven learning participates in adaptive control: cerebellar motor adaptation recalibrates a controller from movement errors
  - BCSOR:025 BCSO:0833 | fitting per-instance targets on finite, noisy data contributes to overfitting when not regularized or validated
  - BCSOR:064 BCSO:0830 | maps to: supervised training on labelled data is the model-development counterpart (heuristic)
---
# BCSO:0686 Error-driven learning

## 1. Identity
ID BCSO:0686, label Error-driven learning, module M23 Cognition & Learning, parent BCSO:0672 Learning. Tier 2, RC-3.0 draft addition.
Definition: "Learning that adjusts parameters to reduce the discrepancy between produced output and a target or teaching signal supplied for each instance."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, a subclass of Learning, in which the change is driven by an instance-level error signal relative to a supplied target. Parent Learning fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a learner producing an output, a target or teaching signal for each instance, an error computed from the two, and a parameter change that reduces future error. Cerebellar adaptation to prism glasses (target: hit the visual target; error: the miss) and a sepsis model trained by gradient descent on labelled cases are instances.
- Reinforcement learning BCSO:0678: the signal is evaluative (reward), not a target output. Test: does the teacher say what the output should have been, or only how good it was?
- Unsupervised learning BCSO:0712: no teaching signal; structure is extracted from inputs.
- Associative learning BCSO:0680: acquisition of predictive relations; Rescorla-Wagner treats it as error-driven with the outcome as target, so the classes overlap for that model.
- Prediction error BCSO:0677: the signal; error-driven learning is the process that uses it.
- Control error BCSO:0041: deviation of a regulated variable from target in a control loop; it is corrected by action now, while error-driven learning changes parameters for the future.

## 4. Necessary conditions
- A target or teaching signal for each instance. Without one it is reinforcement or unsupervised learning.
- An error computed from output and target.
- A parameter change in the direction that reduces that error. Error without update is monitoring, not learning.

## 5. Required attributes
- `learner_ref`, `parameters` with versions before and after (A35).
- `target_source` (label, sensory outcome, teacher), `error_function` or loss, `update_rule` and learning rate.
- `training_set` and `validation_set` references; `performance_out_of_sample` (A39).

## 6. Connections
- is_a BCSO:0672 Learning.
- mediated by (BCSOR:026) BCSO:0677 Prediction error: the teaching signal.
- has part (BCSOR:001) BCSO:0669 Credit assignment: which parameters change.
- governed by (BCSOR:059) BCSO:0702 Plasticity rule: the update rule.
- participates in (BCSOR:003) BCSO:0038 Adaptive control: recalibration of a controller.
- contributes to (BCSOR:025) BCSO:0833 Overfitting: on finite data.
- maps to (BCSOR:064) BCSO:0830 Model development: supervised training.

## 7. Domain profile bindings
Not warranted: error-driven learning is a domain-neutral learning process with no clinical terminology or laboratory code.

## 8. Physiological exemplar
Marr and Albus proposed that climbing-fibre input to Purkinje cells carries an error signal that modifies parallel-fibre synapses, making the cerebellum a supervised learner [S1, high] [S2, high]; conjunctive climbing-fibre and parallel-fibre activity produces long-term depression of parallel-fibre synapses [S3, high]. People throwing darts through laterally displacing prisms first miss, then adapt over trials, and show an after-effect when the prisms are removed; patients with cerebellar damage adapt poorly or not at all [S4, high]. Reaching in a novel force field shows the same error-driven adaptation and after-effects [S5, high].

## 9. Failure and pathophysiology
Failure to adapt: cerebellar disease (impaired prism and force-field adaptation) [S4, high]. Learning from wrong targets: in memory-impaired patients, errors made during learning are themselves learned and are hard to remove, the rationale for errorless learning [S6, moderate]. In artificial systems: label noise and spurious targets, and overfitting to the training set [S7, high]. Reasoning failure: a model whose training targets were proxies (billing codes for sepsis) learns the proxy, not the condition (A39). [authoring judgment]

## 10. Observables and measurement
Error per trial and learning curves; after-effects when the perturbation is removed (evidence of recalibration rather than strategy) [S4, high]; in models, training and held-out loss, with the gap as an overfitting indicator [S7, high].

## 11. Temporal behaviour
Motor adaptation occurs over tens of trials, with a fast and a slow component; after-effects decay with practice without the perturbation [S5, moderate]. Gradient training proceeds over epochs; online learners update every instance. [authoring judgment]

## 12. Clinical reasoning use
Question: did this learner receive a correct target for each instance, and did its errors fall on new cases? It guides rehabilitation design (prism adaptation, errorless learning in amnesia) and appraisal of supervised clinical models (what was the label, and was the error measured out of sample?). Ignoring it trusts a model's training fit or a patient's practice performance as evidence of lasting improvement. [S6, moderate] [S7, high]

## 13. Intervention and pharmacological evidence
- Errorless learning, which prevents errors during training, improved learning compared with errorful learning in people with amnesia in a small within-subject experimental comparison, not a clinical trial [Evidence: observational] [S6, moderate].
- Prism adaptation, a brief error-driven visuomotor recalibration, reduced spatial neglect on some measures in an early study [Evidence: observational] [S8, moderate].

## 14. Non-biological realization
Supervised learning by gradient descent on labelled targets, including backpropagation of error through layers [S9, high] and the adaptive linear element trained by the least-mean-squares (delta) rule [S10, high]. Mapping kind: functional; TM0. Whether the brain implements backpropagation is contested; cerebellar learning is closer to a local delta rule. [authoring judgment]

## 15. Mathematical representation
Loss over instances L(θ) = Σ_n ℓ(f_θ(x_n), t_n); update θ ← θ − η·∇_θ ℓ(f_θ(x_n), t_n). Delta (LMS) rule for a linear unit: Δw = η·(t − y)·x [S10, high]. Backpropagation computes ∇_θ by the chain rule through layers [S9, high]. Adaptation state model: x_{k+1} = A·x_k + B·e_k with retention A and error sensitivity B (single-rate). [authoring judgment]

## 16. Parameters and ranges
- learning rate of gradient-based supervised training | η | typically 1e-5 to 1e-1 | parameter units per gradient unit | [authoring judgment]
- trial-to-trial error sensitivity and retention in a single-rate adaptation model | B, A | 0 to 1 | dimensionless | [authoring judgment]

## 17. Computational realization
A `SupervisedUpdate` event: learner, parameter version before and after, target source, loss, rule, rate, training and validation metrics. RT06 (event-sourced state store) records each update batch as a version (A35). RT09 (assurance kernel) gates deployment of a supervised model on held-out performance and target validity (A39). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P014 VersionClosed must resolve the parameter version of a supervised model used in a decision.

## 19. Executable check
Given an instance, verify per-instance targets, an error function, an update rule and parameter versions. It refuses an error-driven learning claim when the signal is only a scalar reward (reinforcement learning), refuses a deployment claim with training error but no held-out error, and returns UNKNOWN when the target source is undeclared.

## 20. Falsifier
If patients with cerebellar lesions adapted to prisms and force fields as fast and with after-effects as large as controls across studies, the claim that cerebellar error-driven learning underlies motor adaptation would be wrong; if climbing-fibre activity did not covary with movement error, the Marr-Albus exemplar would be wrong.

## 21. Competency questions
- What target was supplied for each instance, and how was the error computed?
- Did error fall on cases not used in training?
- Which parameter version resulted from the update?

## 22. Axiom bindings
- A35 Version provenance: supervised updates create parameter versions that must be identifiable.
- A39 Model-error allowance: training error says nothing about out-of-distribution error; the record requires held-out performance.

## 23. Source register
- S1: Marr D, 1969, A theory of cerebellar cortex, Journal of Physiology 202(2):437 to 470.
- S2: Albus JS, 1971, A theory of cerebellar function, Mathematical Biosciences 10(1-2):25 to 61.
- S3: Ito M, 2001, Cerebellar long-term depression: characterization, signal transduction, and functional roles, Physiological Reviews 81(3):1143 to 1195.
- S4: Martin TA, Keating JG, Goodkin HP, Bastian AJ and Thach WT, 1996, Throwing while looking through prisms. I. Focal olivocerebellar lesions impair adaptation, Brain 119(4):1183 to 1198.
- S5: Shadmehr R and Mussa-Ivaldi FA, 1994, Adaptive representation of dynamics during learning of a motor task, Journal of Neuroscience 14(5):3208 to 3224.
- S6: Baddeley A and Wilson BA, 1994, When implicit learning fails: amnesia and the problem of error elimination, Neuropsychologia 32(1):53 to 68.
- S7: Hastie T, Tibshirani R and Friedman J, 2009, The Elements of Statistical Learning, 2nd edition, Springer; chapter on model assessment and selection (page to confirm).
- S8: Rossetti Y et al., 1998, Prism adaptation to a rightward optical deviation rehabilitates left hemispatial neglect, Nature 395(6698):166 to 169.
- S9: Rumelhart DE, Hinton GE and Williams RJ, 1986, Learning representations by back-propagating errors, Nature 323(6088):533 to 536.
- S10: Widrow B and Hoff ME, 1960, Adaptive switching circuits, IRE WESCON Convention Record, part 4, pages 96 to 104.

## 24. Known gaps and limitations
- The definition requires a target "supplied for each instance"; in motor adaptation the target is the intended movement goal, generated by the learner itself rather than supplied by a teacher. The record treats a sensory outcome compared with an intended goal as a supplied target; profiles may need to say so.
- The BCSOR:001 has-part link to Credit assignment treats a process as part of a process, stretching the relation's Entity domain (the same stretch noted in the Credit assignment record).
- The governed-by link (BCSOR:059) to Plasticity rule uses a governance relation for a mechanistic rule; a relation "follows rule / rule of" would fit better.
- The errorless learning evidence (S6) is from a small study; graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
