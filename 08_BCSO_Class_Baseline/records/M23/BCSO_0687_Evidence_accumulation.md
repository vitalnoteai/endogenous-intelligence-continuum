---
id: BCSO:0687
label: Evidence accumulation
module: M23
parent: BCSO:0014
constraints: A11, A12
predicates: none
links:
  - BCSOR:093 BCSO:0273 | uses decision rule: accumulation stops and commits to a choice by a bound-crossing rule
  - BCSOR:018 BCSO:0130 | constrained by: the decision bound is a decision threshold; raising it trades speed for accuracy
  - BCSOR:025 BCSO:0123 | accumulated log-likelihood ratio plus prior log-odds is the posterior belief that the bound is set on
  - BCSOR:019 BCSO:0107 | perturbed by: momentary evidence is noisy, so the accumulated total diffuses and errors and variable decision times arise
  - BCSOR:064 BCSO:0153 | maps to: group-sequential monitoring of a clinical trial with stopping boundaries is the research counterpart of accumulation to a bound (heuristic)
---
# BCSO:0687 Evidence accumulation

## 1. Identity
ID BCSO:0687, label Evidence accumulation, module M23 Cognition & Learning, parent BCSO:0014 Process. Tier 2, RC-3.0 draft addition.
Definition: "A process in which noisy evidence is integrated over time until a decision bound is reached, trading speed against accuracy."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process with a running state (the accumulated evidence) and a termination event (bound crossing). Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a stream of noisy evidence samples, an integrator that sums them over time, a bound (or bounds) and a choice at crossing. A monkey judging the net direction of moving dots, a person deciding whether a faint tone was present, and a clinician watching serial heart rates, pressures and lactates before deciding a trauma patient is bleeding are instances.
- Diagnostic revision BCSO:0132: a change of diagnosis after new evidence; accumulation is the continuous integration that leads up to a commitment.
- Posterior belief BCSO:0123: the state at a time; accumulation is the process over time.
- Decision threshold BCSO:0130: the bound; accumulation is what reaches it.
- Stopping rule BCSO:0153: a criterion for ending an intervention; the sequential-trial counterpart is mapped, not identical.
- Attention BCSO:0668: selects what evidence enters the accumulator; accumulation integrates it.

## 4. Necessary conditions
- Evidence arriving over time, each sample noisy. A single noiseless observation needs no accumulation.
- Integration: later state depends on the sum (or a leaky sum) of past samples.
- A bound whose crossing ends accumulation and fixes the choice. Integration without commitment is estimation, not this class.

## 5. Required attributes
- `alternatives[]` and `evidence_stream` with sample times (A02).
- `drift` (mean evidence per unit time), `noise`, `bound` (or bounds), `starting_point` (bias), `leak` if any, `non_decision_time`.
- `choice` and `decision_time`, with the evidence state at commitment and alternatives still open (A11).

## 6. Connections
- is_a BCSO:0014 Process.
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule: the bound-crossing rule.
- constrained by (BCSOR:018) BCSO:0130 Decision threshold: the bound.
- contributes to (BCSOR:025) BCSO:0123 Posterior belief: what the accumulator represents in the optimal case.
- perturbed by (BCSOR:019) BCSO:0107 Noise: momentary evidence noise.
- maps to (BCSOR:064) BCSO:0153 Stopping rule: sequential trial monitoring.

## 7. Domain profile bindings
Not warranted: evidence accumulation is a domain-neutral decision process with no clinical terminology or laboratory code.

## 8. Physiological exemplar
The drift-diffusion model accounts jointly for choice accuracy and the full distributions of correct and error response times in two-choice tasks [S1, high] [S2, high]. Neurons in the lateral intraparietal area of monkeys deciding the direction of random-dot motion ramp up at a rate that depends on motion strength and reach a common level shortly before the saccadic choice, consistent with accumulation to a bound [S3, high] [S4, high]. The sequential probability ratio test, which sums log-likelihood ratios until a bound, minimizes the expected number of samples for given error rates [S5, high]. Clinical exemplar: deciding that a trauma patient with a heart rate of 110 and normal pressure is in compensated haemorrhagic shock is reached by integrating serial vital signs, lactate and response to fluid rather than one reading. [authoring judgment]

## 9. Failure and pathophysiology
Slow accumulation: sleep deprivation reduces drift rate in diffusion-model fits of reaction-time tasks [S6, moderate]; delirium and sedation slow processing. Bound misplacement: too low a bound gives fast, error-prone premature closure; too high a bound gives delay (waiting for one more test while the patient decompensates). Biased starting point: anchoring on an initial impression. Reasoning failure: collapsing ongoing uncertainty into a premature "normal" (A12) or dropping alternatives before the bound is reached (A11). [authoring judgment]

## 10. Observables and measurement
Choice accuracy and reaction-time distributions fitted with the diffusion model to estimate drift, boundary separation and non-decision time [S2, high]; ramping neural activity [S4, high]; in clinical settings, time to decision and error rates under time pressure. [authoring judgment]

## 11. Temporal behaviour
Perceptual decisions: hundreds of milliseconds to a few seconds [S2, high]. Clinical decisions: minutes to hours, as observations arrive. Bounds can collapse over time (urgency) when waiting is costly. [authoring judgment]

## 12. Clinical reasoning use
Question: is there enough accumulated evidence to commit, given the cost of delay and the cost of error? It makes explicit the speed-accuracy trade-off in triage and in recognizing occult shock, and why fatigue degrades decisions. Ignoring it treats a single normal reading as decisive or keeps testing past the point where waiting costs more than error. [S6, moderate] [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no intervention with clinical evidence targets the accumulation process itself; interventions act on its inputs (tests) or on states (sleep, sedation) recorded elsewhere.

## 14. Non-biological realization
Sequential probability ratio tests, group-sequential trial monitoring with stopping boundaries [S7, high], early-exit inference in neural networks, and alarm logic that requires a condition to persist before firing. Mapping kind: functional (noisy samples integrated to a bound); TM0. [authoring judgment]

## 15. Mathematical representation
Drift-diffusion: dx = v·dt + s·dW, x(0) = z, decision when x reaches a or 0; response time = decision time + T_er [S2, high]. With s fixed by convention and an unbiased start z = a/2, P(correct) = 1/(1 + exp(−v·a/s²)). SPRT: Λ_n = Σ_{k≤n} log[p(y_k given H1)/p(y_k given H0)]; stop when Λ_n ≥ log B or ≤ log A [S5, high]. Speed-accuracy trade-off: increasing a raises accuracy and mean decision time.

## 16. Parameters and ranges
- diffusion noise scaling parameter by convention | s | 0.1 | evidence units per square root second | [S2, high]
- boundary separation in drift-diffusion fits | a | task- and person-specific | evidence units | [S2, moderate]
- non-decision time in two-choice perceptual tasks | T_er | about 0.3 to 0.5 | s | [S2, moderate]

## 17. Computational realization
An `Accumulator`: hypotheses, running log-likelihood ratio or evidence total, bound, leak, start time, samples with provenance. RT07 (reasoning engine) updates it as observations arrive and keeps alternatives open until the bound (A11). RT11 (monitor) feeds samples and enforces a time limit or collapsing bound when delay is costly. RT05 (semantic validator) refuses to treat an unresolved accumulator as a negative result (A12). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: evidence-sufficiency predicates are the rule-based counterpart of the bound; an accumulator below its bound is evidence-insufficient, not negative.

## 19. Executable check
Given an instance, verify an evidence stream with times, an integration rule, a bound and a decision time. It refuses a decision claimed from accumulation without a declared bound, refuses to report "no condition" when the accumulator ended by timeout without reaching either bound, and returns UNKNOWN when sample noise is undeclared.

## 20. Falsifier
If response-time distributions in two-choice tasks were systematically inconsistent with diffusion-model predictions (for example error and correct time distributions unrelated to accuracy changes), the accumulation account would be wrong for those tasks; if lateral intraparietal activity did not depend on evidence strength, the neural exemplar would be wrong.

## 21. Competency questions
- How much evidence has accumulated for each alternative, and where is the bound?
- Is waiting for more evidence worth its cost now?
- Why was this decision fast and wrong, or slow and late?

## 22. Axiom bindings
- A11 Differential preservation: alternatives stay open until the bound is crossed or they are explicitly excluded.
- A12 Uncertainty explicitness: an accumulator short of its bound is undecided, not negative.

## 23. Source register
- S1: Ratcliff R, 1978, A theory of memory retrieval, Psychological Review 85(2):59 to 108.
- S2: Ratcliff R and McKoon G, 2008, The diffusion decision model: theory and data for two-choice decision tasks, Neural Computation 20(4):873 to 922.
- S3: Gold JI and Shadlen MN, 2007, The neural basis of decision making, Annual Review of Neuroscience 30:535 to 574.
- S4: Roitman JD and Shadlen MN, 2002, Response of neurons in the lateral intraparietal area during a combined visual discrimination reaction time task, Journal of Neuroscience 22(21):9475 to 9489.
- S5: Wald A, 1945, Sequential tests of statistical hypotheses, Annals of Mathematical Statistics 16(2):117 to 186.
- S6: Ratcliff R and Van Dongen HPA, 2011, Diffusion model for one-choice reaction-time tasks and the cognitive effects of sleep deprivation, Proceedings of the National Academy of Sciences 108(27):11285 to 11290.
- S7: O'Brien PC and Fleming TR, 1979, A multiple testing procedure for clinical trials, Biometrics 35(3):549 to 556.

## 24. Known gaps and limitations
- The definition fixes a bound-crossing termination; some accumulation models terminate at a fixed time or use collapsing bounds. The record admits collapsing bounds as a bound that changes over time.
- Applying the model to clinical decisions over hours is an authoring extrapolation; the evidence base is perceptual decisions over seconds.
- Relation wished: "accumulates / accumulated by" (process to evidence stream); constrained by (BCSOR:018) and contributes to (BCSOR:025) are approximations.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
