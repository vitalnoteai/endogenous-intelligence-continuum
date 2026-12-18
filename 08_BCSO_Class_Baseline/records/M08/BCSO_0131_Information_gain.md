---
id: BCSO:0131
label: Information gain
module: M08
parent: Quality
constraints: A12, A34, A39
predicates: none
links:
  - BCSOR:018 BCSO:0115 | constrained by: gain is computed over the maintained differential, so causes outside it contribute nothing
  - BCSOR:018 BCSO:0121 | constrained by: expected gain depends on the declared likelihoods of the test's results
  - BCSOR:079 BCSO:0242 | has unit: bits or nats for entropy-based gain
---
# BCSO:0131 Information gain

## 1. Identity
ID BCSO:0131, label Information gain, module M08 Diagnostic Reasoning, RC-3.0 parent Quality.
RC-3.0 definition: "Expected or realized reduction in uncertainty over a decision-relevant partition produced by evidence or testing, independent of any improvement in decision quality."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a test or evidence item relative to a belief state: how much uncertainty over a decision-relevant partition of the hypotheses it removes, expected beforehand or realized afterwards. It says nothing about whether the decision is improved. Parent Quality fits, with the bearer being a test or evidence item in context. [authoring judgment]

## 3. Scope and distinctions
An instance is a gain value for a named test or result, relative to a named differential, prior and decision: "expected information gain of FAST in this hypotensive patient: about 0.43 bits on the bleeding-versus-not question".
- Value of information BCSO:0275: the expected improvement in decision utility from information. Information gain measures uncertainty reduction only; a test can reduce uncertainty a lot and change no decision, which is high gain and zero value. Test: does the quantity count how much the belief state sharpened, or how much better off the decision is? The partition is called decision-relevant because it is the one whose cells lead to different actions, not because the measure credits any improvement in the action taken.
- Posterior belief BCSO:0123: the belief after evidence. Realized gain is the difference in uncertainty between prior and posterior.
- Diagnostic test BCSO:0119: the bearer of expected gain.
- Likelihood BCSO:0121: an input to computing expected gain.

## 4. Necessary conditions
- A belief state over a defined set of hypotheses.
- A test or evidence item.
- A declared uncertainty measure, taken over a declared partition of the hypotheses whose cells lead to different actions. Remove the measure or the partition and "gain" is undefined.
- No utility or benefit term. A quantity that weighs outcomes by their value is a Value of information BCSO:0275, not a gain.

## 5. Required attributes
- `bearer_ref` (test or evidence item), `kind` (expected | realized), `prior_ref`, `differential_ref`, `likelihood_refs[]`, `measure` (entropy | expected misclassification | other declared), `decision_partition` (which distinctions matter for the decision), `value`, `unit`, `time`.

## 6. Connections
- is_a Quality (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0115 Differential set.
- constrained by (BCSOR:018) BCSO:0121 Likelihood.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: bits (log base 2) or nats (natural log).

## 7. Domain profile bindings
Not warranted: information gain is a computed decision-analytic quantity with no clinical terminology code or record-standard element.

## 8. Physiological exemplar
For a hypotensive blunt-trauma patient with prior P(intra-abdominal bleeding) = 0.4, the binary entropy is about 0.97 bits. FAST (pooled sensitivity 0.74, specificity 0.96 for any thoracoabdominal injury) is positive with probability about 0.32; posterior entropy is about 0.38 bits after a positive result and about 0.62 bits after a negative one, so expected gain is roughly 0.97 − (0.32 × 0.38 + 0.68 × 0.62) ≈ 0.43 bits [S1, moderate] [S2, high]. A haemoglobin drawn 20 minutes after injury has expected gain near zero for the same question, because early haemoglobin hardly differs between bleeding and non-bleeding patients [S3, high]. [authoring judgment]

## 9. Failure and pathophysiology
Gain is overestimated when likelihoods come from a different spectrum, when results are dependent on earlier evidence already counted, or when the true cause is outside the differential (gain over the wrong set) [S2, high]. Choosing tests by gain alone, without decision relevance or harm, leads to informative but useless or risky testing, for example CT in an unstable patient. [authoring judgment]

## 10. Observables and measurement
Expected gain is computed before testing from prior and likelihoods; realized gain is computed after, as prior entropy minus posterior entropy [S4, high]. Unit: bits or nats.

## 11. Temporal behaviour
Expected gain depends on the current belief state, so it changes as evidence accumulates: once a positive FAST has raised P(bleeding) to about 0.9, the expected gain of further abdominal tests on that question falls. [authoring judgment] Gain that arrives after the decision horizon has no decision value. [authoring judgment]

## 12. Clinical reasoning use
Question: which available test would most reduce the uncertainty that matters for the next decision? The error from ignoring the class is ordering low-yield tests (early haemoglobin to detect bleeding) while delaying high-yield ones (FAST, chest film, response to blood) [S3, high].

## 13. Intervention and pharmacological evidence
Not warranted: information gain is a property of evidence and tests; no therapeutic intervention acts on it, and diagnostic interventions are covered elsewhere.

## 14. Non-biological realization
Choosing the next diagnostic query in automated troubleshooting of a network by maximizing expected entropy reduction over candidate faults, as in decision-tree splitting criteria in machine learning. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Entropy H(D) = −Σ_h p(h) log p(h) over the differential [S4, high]. Expected information gain of test T: IG(T) = H(D) − Σ_r P(r) H(D | r) = I(D; T), the mutual information between hypotheses and test result [S5, high]. Decision-relevant gain restricts D to the partition of hypotheses that lead to different actions. [authoring judgment]

## 16. Parameters and ranges
- binary entropy maximum | H_max_binary | 1 | bit | [S4, high]
- expected gain range for a binary question | IG | 0 to 1 | bit | [S4, high]
- worked example, expected gain of FAST from prior 0.4 | IG_FAST | about 0.43 | bit | [S1, moderate]

## 17. Computational realization
A function `expected_gain(test, belief, likelihoods, partition)` evaluated by RT05 (semantic validator) when ranking candidate tests, with RT09 (assurance kernel) weighing test hazards and delays separately. Realized gain is recorded by RT12 after each result so test yield can be audited. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0131 in its source basis, and no predicate takes information gain as an argument.

## 19. Executable check
`validate_gain(g)` requires a bearer, a prior, likelihoods, a measure, a decision partition and a unit. It refuses a gain value with no declared measure, partition or unit, refuses a value computed with a utility or cost term in it (that quantity is a Value of information BCSO:0275), refuses expected gain computed from likelihoods whose population does not match the patient's profile, and refuses a missing prior silently replaced by a uniform one (A12).

## 20. Falsifier
If tests ranked highest by expected information gain over the declared partition did not, on average, move posterior beliefs over that partition more than lower-ranked tests in recorded cases, the gain computation would not be tracking what it claims. Failing to change decisions would not falsify it, since gain is defined independently of any improvement in decision quality.

## 21. Competency questions
- Which available test is expected to reduce uncertainty over the decision-relevant partition most?
- How much uncertainty did the last result actually remove?
- Is a high-gain test also decision-relevant, safe and timely?

## 22. Axiom bindings
- A12 Uncertainty explicitness: prior uncertainty and its source are explicit, not defaulted.
- A34 Semantic determinacy: the measure, unit and partition are declared for deterministic computation.
- A39 Model-error allowance: gain is only as good as the likelihood model, and out-of-spectrum use is flagged.

## 23. Source register
- S1: Stengel D et al., 2018, Point-of-care ultrasonography for diagnosing thoracoabdominal injuries in patients with blunt trauma, Cochrane Database of Systematic Reviews 2018(12):CD012669, doi:10.1002/14651858.CD012669.pub2; 34 studies, 8635 participants of all ages, target condition any thoracoabdominal injury, pooled sensitivity 0.74 (95% CI 0.65 to 0.81) and specificity 0.96 (95% CI 0.94 to 0.98); children-only pooled sensitivity 0.62 and specificity 0.91; verified 2026-12-18.
- S2: Sox HC, Higgins MC and Owens DK, 2013, Medical Decision Making, 2nd edition, Wiley-Blackwell, ISBN 978-0-470-65866-6, chapter 4 (Understanding New Information: Bayes' Theorem, from p. 61), chapter 5 (Measuring the Accuracy of Diagnostic Information, from p. 93) and chapter 9 (Selection and Interpretation of Diagnostic Tests, from p. 243); verified 2026-12-18.
- S3: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, shock chapter (chapter numbers and pages not verified); verified 2026-12-18.
- S4: Cover TM and Thomas JA, 2006, Elements of Information Theory, 2nd edition, Wiley-Interscience (chapter 2).
- S5: Lindley DV, 1956, On a measure of the information provided by an experiment, Annals of Mathematical Statistics 27(4):986 to 1005.

## 24. Known gaps and limitations
RC-3.0 C074 moved "decision-relevant" from the uncertainty to the partition and added that gain is independent of any improvement in decision quality, so the boundary against Value of information BCSO:0275 is now stated in the release rather than held only by this record. What the release does not say is who fixes the partition, or what to do when two decisions in play imply different partitions and so different gain values for the same test. No BCSOR relation expresses "gain of test T", so the bearer is an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
