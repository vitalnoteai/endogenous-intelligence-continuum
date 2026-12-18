---
id: BCSO:0670
label: Generalization
module: M23
parent: BCSO:0025
constraints: A29, A31, A39, A50
predicates: none
links:
  - BCSOR:117 BCSO:0672 | quality of: generalization is a performance quality of what learning produced, judged beyond the training conditions
  - BCSOR:112 BCSO:0814 | tested by: generalization is tested by validation on data or contexts not used in fitting
  - BCSOR:102 BCSO:0815 | indicated by: predictive performance on external data is the measured indicator of generalization
  - BCSOR:111 BCSO:0811 | inhibited by: a shift between development and deployment distributions defeats generalization
  - BCSOR:066 BCSO:0213 | generalization holds only inside declared validity limits (population, site, time, task)
  - BCSOR:067 BCSO:0212 | out-of-distribution failures are the counterexamples that bound a generalization claim
---
# BCSO:0670 Generalization

## 1. Identity
ID BCSO:0670, label Generalization, module M23 Cognition & Learning, parent BCSO:0025 Functional performance. Tier 1, RC-3.0 draft addition.
Definition: "Successful application of learned knowledge or skill to inputs, contexts or tasks that differ from those encountered during learning."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A quality of a learned system's performance, indexed to a pair (training conditions, test conditions). The parent Functional performance (a Quality) fits the measured aspect; the definition's wording "successful application" reads as an achievement or process (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance needs a learned system, a declared training distribution or context, a declared new distribution, context or task, and a performance measure on the new one. A clinician trained on adult trauma recognizing occult haemorrhage in an elderly patient on a beta-blocker, whose heart rate does not rise, is one; a sepsis model developed at one health system keeping its discrimination at another is another.
- Learning BCSO:0672: the process that produced the capacity; generalization is a property of its product, tested afterwards.
- Predictive performance BCSO:0815: how well predictions agree with outcomes on some data; generalization is that performance specifically on data differing from training. Test: was the evaluation data excluded from fitting and drawn from a different context?
- Robustness BCSO:0044: maintenance of function under perturbation of a running system; generalization concerns novel inputs to a learned mapping. They overlap for distribution shift.
- Transportability assumption BCSO:0264: the causal-inference counterpart; generalization claims about prediction need not be causal.
- Overgeneralization (fear generalization, a sepsis rule firing on every tachycardia) is failure of the class, not an instance (field 9).

## 4. Necessary conditions
- A learned capacity. Hard-coded behaviour does not generalize; it simply applies.
- Test conditions that differ from training. Same-distribution test performance is fit, not generalization.
- Performance that meets a declared criterion on the new conditions. Without success, it is a failure of generalization.

## 5. Required attributes
- `learner_ref`, `training_context` (population, site, period, task), `test_context`, and the declared difference between them.
- `metric` with value and uncertainty (for example AUROC with 95 percent CI, calibration slope), `criterion`.
- `time` of evaluation and the version of the learner (A35 via validation records).

## 6. Connections
- is_a BCSO:0025 Functional performance.
- quality of (BCSOR:117) BCSO:0672 Learning: what learning produced, judged off-training.
- tested by (BCSOR:112) BCSO:0814 Model validation: external or temporal validation tests the claim.
- indicated by (BCSOR:102) BCSO:0815 Predictive performance: the measured quantity.
- inhibited by (BCSOR:111) BCSO:0811 Dataset shift: covariate, label or concept shift defeats it.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the declared validity envelope.
- has counterexample (BCSOR:067) BCSO:0212 Counterexample: documented out-of-distribution failures.

## 7. Domain profile bindings
Not warranted: generalization is a domain-neutral performance quality with no clinical terminology code; reporting standards govern how it is shown, not what it is.

## 8. Physiological exemplar
Biological generalization follows graded similarity: across species and stimuli, the probability of generalizing a response decays roughly exponentially with distance in a psychological similarity space [S1, high]. Fear conditioning generalizes to similar cues, and overgeneralization is implicated in anxiety disorders [S2, moderate]. Clinical exemplar: a proprietary sepsis prediction model implemented in hundreds of hospitals showed an AUROC of 0.63 on external validation at one academic centre, missing about two thirds of sepsis cases while alerting on 18 percent of hospitalized patients, well below developer-reported performance [S3, moderate].

## 9. Failure and pathophysiology
Undergeneralization: a skill or model works only in its training context (exposure-therapy gains lost when the context changes, a phenomenon called renewal) [S9, moderate]. Overgeneralization: a learned response spreads to stimuli that do not warrant it (fear generalization) [S2, moderate]. Shortcut learning: a chest radiograph model partly detected the hospital of origin rather than pneumonia and its performance varied across sites [S4, moderate]. Reasoning failure: treating internal performance as evidence of deployment performance (A29). [authoring judgment]

## 10. Observables and measurement
Discrimination (AUROC), calibration (slope, intercept, calibration plot) and clinical utility on external data, reported per TRIPOD [S5, high] [S6, high]. In behaviour: generalization gradients across stimulus dimensions [S1, high]. In machine learning: the gap between training and test loss, which can be near zero on training data even for random labels, so capacity measures alone do not predict it [S7, moderate].

## 11. Temporal behaviour
Generalization decays as deployment conditions drift away from training conditions: case mix, practice patterns, coding and documentation change over months to years, so temporal validation is required as well as geographic [S8, moderate]. In people, generalization of a skill broadens with varied practice. [authoring judgment]

## 12. Clinical reasoning use
Question: does what was learned here apply to this patient, site or period? Ignoring it gives two errors: applying a rule or model outside its validity envelope (a shock index threshold derived in young trauma patients applied to a beta-blocked elderly patient), and dismissing transferable knowledge out of excessive caution [S8, moderate]. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Prediction models should be validated externally, with discrimination and calibration reported, before clinical use [Evidence: guideline] [S5, high].
- Clinicians should expect model performance to change under dataset shift and monitor it after deployment [Evidence: expert consensus] [S8, moderate].
- In exposure-based therapy, extinction learning is context-bound and returns of fear occur on context change, which motivates conducting exposure in multiple contexts [Evidence: mechanistic] [S9, moderate].

## 14. Non-biological realization
Out-of-distribution and transfer performance of trained models; a fine-tuned model's performance on a new hospital's records. Mapping kind: identity/reuse (the same performance quality measured in a computational learner); TM0, as no validation of this record's mapping is recorded. [authoring judgment]

## 15. Mathematical representation
Risk under distribution D: R_D(h) = E_{(x,y)∼D}[ℓ(h(x), y)]. Generalization gap: G = R_{D_test}(h) − R̂_{train}(h). Under shift, D_test ≠ D_train; generalization holds when R_{D_test}(h) ≤ R* (declared criterion). For a single fixed hypothesis and loss in [0,1], with probability at least 1 − δ, R_D(h) ≤ R̂_n(h) + sqrt(ln(2/δ)/(2n)) (Hoeffding), which assumes D_test = D_train and so says nothing about shift [authoring judgment]. Psychological generalization gradient: g(d) = exp(−k·d), d the distance in similarity space [S1, high].

## 16. Parameters and ranges
- external AUROC of a widely implemented sepsis model | AUC_ext | 0.63 | dimensionless | [S3, moderate]
- share of hospitalizations alerted by that model | p_alert | about 18 | percent | [S3, moderate]
- Hoeffding term for n = 1000, δ = 0.05, same distribution only | ε_H | about 0.043 | loss units | [authoring judgment]
- generalization decay constant in Shepard's law | k | fitted per stimulus space, greater than 0 | inverse distance units | [S1, high]

## 17. Computational realization
A `GeneralizationClaim`: learner version, training context, target context, metric with uncertainty, criterion, validation reference. RT03 (ontology and profile resolver) checks that the target context lies within the claim's declared boundary conditions. RT09 (assurance kernel) blocks consequence-bearing use of a model in a context with no external validation (A29). RT11 (monitor) watches deployed performance and raises a dataset-shift event when it falls below criterion. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P012 MappingEntitled requires validation and boundary conditions for a mapping's proposed use; a generalization claim is the evidence that a learned model's mapping holds in the new profile.

## 19. Executable check
Given an instance, verify that the test context is declared, differs from training, and that the evaluation data were not used in fitting. It refuses a generalization claim supported only by internal or cross-validated performance on the training population, refuses a claim lacking uncertainty on the metric, and returns UNKNOWN for a context outside declared boundary conditions.

## 20. Falsifier
If a model's external performance were routinely equal to its internal performance regardless of site, period and case mix, the record's emphasis on context-bound generalization and mandatory external validation would be unnecessary.

## 21. Competency questions
- In which contexts has this learned capacity been shown to perform, and is the current context among them?
- What is the measured performance on external data, with uncertainty?
- Is a deployed model's performance falling, and is dataset shift the explanation?

## 22. Axiom bindings
- A29 Target-domain validation: a model or skill must be validated in the target context before high-consequence reliance.
- A31 Boundary-condition obligation: a generalization claim states its validity limits.
- A39 Model-error allowance: out-of-distribution conditions must be representable.
- A50 Transportability burden: transport across populations needs declared assumptions.

## 23. Source register
- S1: Shepard RN, 1987, Toward a universal law of generalization for psychological science, Science 237(4820):1317 to 1323.
- S2: Dunsmoor JE and Paz R, 2015, Fear generalization and anxiety: behavioral and neural mechanisms, Biological Psychiatry 78(5):336 to 343.
- S3: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S4: Zech JR et al., 2018, Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs: a cross-sectional study, PLoS Medicine 15(11):e1002683.
- S5: Collins GS, Reitsma JB, Altman DG and Moons KGM, 2015, Transparent reporting of a multivariable prediction model for individual prognosis or diagnosis (TRIPOD): the TRIPOD statement, BMJ 350:g7594.
- S6: Steyerberg EW, 2019, Clinical Prediction Models: A Practical Approach to Development, Validation, and Updating, 2nd edition, Springer; chapters on validation (page to confirm).
- S7: Zhang C, Bengio S, Hardt M, Recht B and Vinyals O, 2017, Understanding deep learning requires rethinking generalization, International Conference on Learning Representations.
- S8: Finlayson SG et al., 2021, The clinician and dataset shift in artificial intelligence, New England Journal of Medicine 385(3):283 to 286.
- S9: Bouton ME, 2004, Context and behavioral processes in extinction, Learning and Memory 11(5):485 to 494.

## 24. Known gaps and limitations
- Release finding: the definition ("successful application") describes an achievement or process, while the parent Functional performance is a Quality. The record treats the class as the quality of performance on novel conditions; a process reading would need a different parent.
- Wanted link (Tier 2): BCSOR:111 BCSO:0696 Interference (new learning degrading old generalization), Tier 2.
- Shepard's law fits stimulus generalization; it is not a general law for transfer across tasks.
- Overgeneralization is a failure of this class with no class of its own.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
