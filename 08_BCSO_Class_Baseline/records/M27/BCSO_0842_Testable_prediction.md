---
id: BCSO:0842
label: Testable prediction
module: M27
parent: Information content entity
constraints: A10, A30, A40, A41
predicates: P018
links:
  - BCSOR:101 BCSO:0113 | derived from: the hypothesis, together with declared auxiliary assumptions, from which the consequence follows
  - BCSOR:103 BCSO:0239 | is about: the observable property whose value or direction of change is predicted
  - BCSOR:108 BCSO:0232 | has horizon: the time window in which the predicted consequence should appear
  - BCSOR:066 BCSO:0213 | has boundary condition: the conditions and auxiliary assumptions under which non-occurrence counts against the hypothesis
  - BCSOR:032 BCSO:0104 | has uncertainty: the predicted value with an interval or threshold separating confirmation from refutation
  - BCSOR:112 BCSO:0821 | tested by: a falsification test compares it with independently obtained observations
---
# BCSO:0842 Testable prediction

## 1. Identity
ID BCSO:0842, label Testable prediction, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 2).
Definition: "An information content entity stating an observable consequence derived from a hypothesis such that its non-occurrence would count against the hypothesis."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a conditional statement about future or not-yet-seen observations, linked to the hypothesis it is derived from. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: "if this hypotensive patient is preload-responsive, passive leg raising will increase cardiac output by at least 10 percent within about a minute"; "if this tachycardia is baroreflex compensation for hypovolaemia, a fluid bolus will lower heart rate"; "if the model's claimed gain is real, accuracy on the sealed test set will exceed the baseline by at least two points".
- Hypothesis BCSO:0113: the proposition; the prediction is a consequence of it plus auxiliaries.
- Expected response BCSO:0147: the response expected from an intervention, used for monitoring; a testable prediction is stated to test a hypothesis, and is defined by what its failure would count against. One statement can be both.
- Prognosis BCSO:0128 and Prediction model BCSO:0376 outputs: forecasts for decision-making, not consequences derived to test a hypothesis.
- Research question BCSO:0838: asks; a prediction asserts what will be observed.
- Falsification test BCSO:0821 (Tier 2): the process that confronts the prediction with observations.

## 4. Necessary conditions
- Derivation from an identified hypothesis (remove it and it is a forecast).
- An observable consequence stated precisely enough to be checked.
- A declared outcome that would count against the hypothesis (remove this and the statement cannot fail, A40).

## 5. Required attributes
- `hypothesis_ref`, `auxiliary_assumptions[]`, `observable`, `predicted_value_or_direction`, `refutation_criterion` (threshold, interval), `horizon`, `conditions`, `committed_at` (timestamp before observation), `test_ref`, `outcome` (borne out, failed, inconclusive).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- derived from (BCSOR:101) BCSO:0113 Hypothesis.
- is about (BCSOR:103) BCSO:0239 Observable property.
- has horizon (BCSOR:108) BCSO:0232 Outcome horizon.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- tested by (BCSOR:112) BCSO:0821 Falsification test.

## 7. Domain profile bindings
Not warranted: testable predictions are case-specific statements, and no terminology code identifies a prediction as a class; their observables may carry codes.

## 8. Physiological exemplar
In a hypotensive patient with suspected hypovolaemia, the mechanism hypothesis "the heart is preload-responsive" predicts that passive leg raising, which shifts venous blood from the legs to the chest, will raise cardiac output by about 10 percent or more; a meta-analysis supports this threshold for distinguishing fluid responders when cardiac output is measured directly [S2, moderate]. If cardiac output does not rise, the prediction fails and the hypothesis loses support, so further fluid is not justified on that hypothesis. [authoring judgment]

## 9. Failure and pathophysiology
Predictions fail as tests when they are vague (no refutation criterion), stated after the data (accommodation rather than prediction), derived with unstated auxiliary assumptions (so failure can be blamed on an auxiliary), or tested with observations not independent of those used to form the hypothesis [S1, high] [S3, high]. In the leg-raising example, raised intra-abdominal pressure is an auxiliary condition under which the test is unreliable. [authoring judgment]

## 10. Observables and measurement
The predicted observable with its unit, procedure and refutation threshold; whether the prediction was time-stamped before the observation (preregistration) [S3, high]. For the leg-raising test: cardiac output or a direct surrogate measured before and during the manoeuvre [S2, moderate].

## 11. Temporal behaviour
Committed before observation; has a horizon (about one minute for the leg-raising response [S2, moderate], months for a trial outcome); expires when tested or when its horizon passes. [authoring judgment]

## 12. Clinical reasoning use
Question: what would I expect to see if my working hypothesis were true, and what would make me drop it? The error from ignoring the class is treating every new observation as compatible with the favoured diagnosis, so the hypothesis can never be refuted and anchoring persists [S1, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Passive leg raising with direct cardiac output measurement predicts fluid responsiveness with good accuracy in pooled studies, so a bedside test of the preload-responsiveness prediction can precede a fluid bolus [Evidence: observational] [S2, moderate].

## 14. Non-biological realization
A predicted test-set outcome committed before evaluation: a hash-stamped statement that the model will beat the baseline by a margin on sealed data, or that an ablation will remove a capability, with the criterion that would count as failure. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Prediction π = ⟨H, auxiliaries A, observable Y, predicted region R (value interval or sign), refutation region R̄, horizon h, commit time τ_c⟩ with (H ∧ A) ⊨ Y ∈ R. Test outcome at time τ_o > τ_c: if Y_obs ∈ R̄ then ¬(H ∧ A) [S1, high]; Bayesian reading: likelihood ratio P(Y_obs | H, A) / P(Y_obs | ¬H) updates belief in H. [authoring judgment]

## 16. Parameters and ranges
- leg-raising cardiac output rise threshold for predicted preload responsiveness | dCO_PLR_threshold | about 10 | percent | [S2, moderate]

## 17. Computational realization
A `Prediction` record attached to a hypothesis in the differential, hash-stamped at commit time. RT07 (reasoning engine) derives predictions from maintained hypotheses; RT11 (monitor) watches the observable over the horizon; RT05 (semantic validator) refuses a prediction with no refutation criterion or committed after its observation. A failed prediction lowers the hypothesis's support and, under P018, the mechanism match. [authoring judgment]

## 18. Predicate roles
- P018 MechanismMatched: whether an intervention matches a maintained mechanism hypothesis depends on that hypothesis surviving its tests; the testable prediction is the input that checks it (for example the leg-raising prediction for a hypovolaemia hypothesis before fluid). Bound by role. [authoring judgment]

## 19. Executable check
`validate_prediction(p)` requires a hypothesis reference, an observable with unit, a predicted region, a refutation criterion, a horizon and a commit timestamp. It refuses a prediction whose commit time is after the observation it predicts, refuses a prediction with no refutation region, and refuses a test outcome computed from observations used to generate the hypothesis.

## 20. Falsifier
If committing predictions with refutation criteria before observation produced no fewer false conclusions than interpreting observations after the fact, the epistemic role this record gives to testable predictions would be unsupported.

## 21. Competency questions
- What does this hypothesis predict, and what observation would count against it?
- Was the prediction committed before the observation?
- Has the prediction been tested, and what happened to the hypothesis?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the prediction is derived from a mechanism hypothesis and kept apart from the evidence that tests it.
- A30 Counterexample obligation: a failed prediction is recorded as a counterexample.
- A40 Falsifiability: the prediction states what would count against the hypothesis.
- A41 Observation act/result separation: the predicted value is kept separate from the observed result.

## 23. Source register
- S1: Popper KR, 1959, The Logic of Scientific Discovery, Hutchinson (English translation of Logik der Forschung, 1934); page to confirm.
- S2: Monnet X, Marik P, Teboul JL, 2016, Passive leg raising for predicting fluid responsiveness: a systematic review and meta-analysis, Intensive Care Medicine 42(12):1935 to 1947.
- S3: Nosek BA, Ebersole CR, DeHaven AC, Mellor DT, 2018, The preregistration revolution, Proceedings of the National Academy of Sciences 115(11):2600 to 2606.

## 24. Known gaps and limitations
Release finding: definition and parent fit. Auxiliary assumptions have no class; BCSOR:066 has boundary condition carries them. BCSOR:112 tests is defined with range "hypothesis, assumption, mapping, or question"; a prediction fits in spirit. Preregistration BCSO:0848 is Tier 3 (wanted link: BCSOR:060 recorded in BCSO:0848, Tier 3). P018 does not name this class; the role binding is an authoring judgment and should be reviewed with the P018 owner.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
