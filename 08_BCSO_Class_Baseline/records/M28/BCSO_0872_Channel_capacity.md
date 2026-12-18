---
id: BCSO:0872
label: Channel capacity
module: M28
parent: BCSO:0048
constraints: A31, A34, A43, A53
predicates: none
links:
  - BCSOR:117 BCSO:0858 | quality of: capacity inheres in a communication channel, fixed by its conditional distribution p(y|x) and its input constraints
  - BCSOR:101 BCSO:0866 | derived from: capacity is the supremum over input distributions of the mutual information I(X;Y) between channel input and output
  - BCSOR:101 BCSO:0370 | derived from: for a band-limited Gaussian channel, C = B·log2(1 + S/N), computed from bandwidth and signal-to-noise ratio
  - BCSOR:113 BCSO:0327 | defined against: capacity is judged against the information throughput a task demands of the channel; reliable transmission is possible only while the demanded rate stays below C
  - BCSOR:066 BCSO:0213 | has boundary condition: a stated capacity holds for a declared noise model, bandwidth, power constraint and memorylessness; arbitrarily reliable transmission near C needs long codes and delay
  - BCSOR:079 BCSO:0242 | channel capacity carries a unit: bit per channel use or bit per second
---
# BCSO:0872 Channel capacity

## 1. Identity
ID BCSO:0872, label Channel capacity, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0048 Capacity, tier 3.
Release definition (RC-3.0 draft): "The supremum of mutual information between input and output of a channel per use or per unit time."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality of a channel: the maximum rate at which information can be conveyed through it with arbitrarily small error. Parent Capacity BCSO:0048 ("maximum or feasible rate/amount of function ... under declared conditions") fits well: channel capacity is the information-theoretic case, with the conditions being the noise model and input constraints. [authoring judgment]

## 3. Scope and distinctions
An instance names the channel, its noise model or conditional distribution, input constraints (power, alphabet, bandwidth), the unit (per use or per second) and the value. The capacity of a binary symmetric channel with crossover probability 0.1, of a band-limited telephone line, of a spike train in a sensory neuron, or of a verbal handoff under time pressure (as an estimate) are instances.
Confusable classes:
- Mutual information BCSO:0866: the information actually conveyed for a given input distribution; capacity is its supremum over input distributions, a property of the channel alone.
- Throughput BCSO:0327: the realized rate of work or information through a system; capacity bounds achievable reliable throughput.
- Signal-to-noise ratio BCSO:0370: one input to capacity for Gaussian channels, not capacity itself.
- Communication channel BCSO:0858: the bearer.
- Bandwidth (no class): a frequency range in Hz; capacity in bit/s depends on bandwidth and SNR together.
- Bottleneck BCSO:0058: a role a component plays in a pathway; the channel of least capacity on a path may bear it.

## 4. Necessary conditions
- A declared channel with a conditional distribution of output given input.
- Declared input constraints (alphabet, power, bandwidth).
- A maximization over admissible input distributions; a mutual information computed for one input distribution is not capacity.

## 5. Required attributes
- `channel_ref`, `noise_model` (BSC with p, AWGN with N0, empirical), `input_constraints`, `bandwidth` (Hz) where relevant, `snr` (linear, not dB, in formulas), `unit` (bit/use, bit/s; A43), `value`, `estimation_method` (analytic, Blahut-Arimoto, empirical lower bound), `scale` (single neuron, nerve, organism, team; A53).

## 6. Connections
- is_a BCSO:0048 Capacity (release parent).
- quality of (BCSOR:117) BCSO:0858 Communication channel.
- derived from (BCSOR:101) BCSO:0866 Mutual information: supremum over inputs.
- derived from (BCSOR:101) BCSO:0370 Signal-to-noise ratio: Shannon-Hartley.
- defined against (BCSOR:113) BCSO:0327 Throughput: demanded information rate.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: noise model, constraints, code length.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- Incoming (named as wanted links in Tier 2 records): Communication channel BCSO:0858 and Mutual information BCSO:0866 point at generic Capacity BCSO:0048 in place of this class.

## 7. Domain profile bindings
Not warranted: channel capacity is a domain-neutral information-theoretic quantity; engineering standards specify channels, but no clinical or biological terminology codes capacity as a class.

## 8. Physiological exemplar
Sensory transmission: retinal ganglion cells compress about a hundred million photoreceptor signals into about a million optic nerve axons [S5, high]; recordings in guinea pig retina, scaled to the human, estimated that the human retina sends of the order of 10⁷ bits per second to the brain [S4, moderate]. Single sensory neurons convey from a fraction of a bit to a few bits per spike depending on stimulus and coding, estimated with the direct method of information theory [S6, moderate]. These are estimates of transmitted information, which are lower bounds on capacity. Clinical communication: a verbal handoff has finite capacity in the time available, which is one rationale for structured, compressed handoff formats; this is an analogy, not a measured capacity [authoring judgment].

## 9. Failure and pathophysiology
Capacity falls when noise rises or bandwidth narrows: demyelination slows and blurs conduction and degrades temporal precision of spike trains; a noisy ECG lead or a saturated alarm environment lowers the information that reaches the clinician [authoring judgment]. Reasoning failures: treating mutual information measured with one stimulus set as the channel's capacity; using SNR in decibels inside the Shannon-Hartley formula; assuming capacity can be reached without the coding delay the theorem requires [S2, high].

## 10. Observables and measurement
Analytic for model channels (BSC, AWGN) [S1, high] [S2, high]. Numerical for discrete memoryless channels with known transition matrix (Blahut-Arimoto algorithm) [S2, high]. Neural channels: estimate I(S;R) from repeated stimulus presentations (direct method, with bias corrections for finite samples); the maximum over tested stimulus ensembles is a lower bound on capacity [S6, moderate]. Units bit/use or bit/s.

## 11. Temporal behaviour
Capacity per second is capacity per use times uses per second; it changes when bandwidth, noise or input constraints change (fatigue, adaptation, interference) [authoring judgment]. Approaching capacity with low error requires long block codes, so there is a trade-off between rate, reliability and delay [S2, high].

## 12. Clinical reasoning use
Question: can this channel carry the information the decision needs, in the time available? It explains why adding more items to a handoff or more alarms to a monitor does not add information once the channel is saturated, and why lowering noise (quiet handoff, artefact rejection) can matter as much as adding signal. Ignoring it leads to designs that demand more throughput than the channel can carry reliably. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: channel capacity is a bound on information transmission, not a mechanism; no drug or procedure acts on it directly, and interventions that improve communication act on noise, bandwidth or coding.

## 14. Non-biological realization
Network bandwidth limits, bottleneck layers in neural networks, and the finite context window of a language model, which caps how much information can be conditioned on at once [authoring judgment]. Mapping kind: identity/reuse for engineered communication channels (the same mathematical object as in Shannon's theory) [S1, high]; heuristic for context windows and bottleneck layers, which bound representation size rather than define a noisy channel, TM0.

## 15. Mathematical representation
Discrete memoryless channel: C = max_{p(x)} I(X;Y) bit per use, with I(X;Y) = H(Y) − H(Y|X) [S1, high] [S2, high]. Channel coding theorem: for every rate R < C there are codes with error probability → 0 as block length → ∞; for R > C error probability is bounded away from 0 [S1, high]. Binary symmetric channel: C = 1 − H_b(p), H_b(p) = −p·log2 p − (1 − p)·log2(1 − p) [S2, high]. Band-limited AWGN channel (Shannon-Hartley): C = B·log2(1 + S/N) bit/s, B in Hz, S/N linear [S3, high]. Per-unit-time capacity C_t = C_use × uses per second.

## 16. Parameters and ranges
- capacity of a binary symmetric channel with p = 0.1 | C_BSC_0.1 | about 0.531 | bit per use | [authoring judgment]
- capacity of a 3 kHz channel at S/N = 1000 (30 dB) | C_tel | about 29.9 × 10³ | bit/s | [authoring judgment]
- estimated information rate from human retina to brain | R_retina | about 10⁷ | bit/s | [S4, moderate]
- Shannon-Hartley capacity | C_AWGN | B·log2(1 + S/N) | bit/s | [S3, high]

## 17. Computational realization
A `ChannelCapacity` quality `{channel_ref, noise_model, input_constraints, bandwidth, snr_linear, unit, value, method, is_lower_bound}`. RT04 (type and unit checker) refuses bit/use and bit/s mixed without a use rate and refuses SNR in dB inside the formula; RT07 (reasoning engine) compares demanded information rate against capacity when planning handoffs, alerts or sensing; RT05 (semantic validator) refuses calling a measured mutual information "capacity" unless the maximization over inputs is declared, otherwise it is stored as a lower bound. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Channel capacity in its source basis; it bounds what evidence can reach a decision but is not an argument of P006 EvidenceSufficient or of any other predicate.

## 19. Executable check
`check_capacity(c)` refuses an instance with no noise model or input constraints, a value above log2 of the input alphabet size for a discrete channel, SNR given in dB inside a Shannon-Hartley computation, or an empirical mutual information labelled as capacity without `is_lower_bound` set.

## 20. Falsifier
If a code were shown to transmit reliably (error probability tending to zero) at a rate above the computed capacity of a correctly specified memoryless channel, the record's mathematical representation (and Shannon's theorem) would be wrong.

## 21. Competency questions
- What is the maximum reliable information rate of this channel under its noise and bandwidth?
- Does this handoff, alarm stream or sensor demand more information throughput than its channel can carry?
- Is this reported information value a capacity or a lower bound from one stimulus set?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the noise model, input constraints and coding-delay condition are stated.
- A34 Semantic determinacy: per use versus per second, and the maximization, are declared.
- A43 Unit compatibility: bit/use, bit/s and dB are not mixed.
- A53 Scale binding: single-neuron capacity is not read as nerve or organism capacity without aggregation.

## 23. Source register
- S1: Shannon CE, 1948, A mathematical theory of communication, Bell System Technical Journal 27:379 to 423 and 623 to 656.
- S2: Cover TM and Thomas JA, 2006, Elements of Information Theory, 2nd edition, Wiley-Interscience; chapters 7 (channel capacity) and 9 (Gaussian channel); page to confirm.
- S3: Shannon CE, 1949, Communication in the presence of noise, Proceedings of the IRE 37(1):10 to 21.
- S4: Koch K, McLean J, Segev R, Freed MA, Berry MJ, Balasubramanian V and Sterling P, 2006, How much the eye tells the brain, Current Biology 16(14):1428 to 1434.
- S5: Kandel ER, Koester JD, Mack SH and Siegelbaum SA (eds), 2021, Principles of Neural Science, 6th edition, McGraw-Hill; chapters on the retina; chapter/page to confirm.
- S6: Borst A and Theunissen FE, 1999, Information theory and neural coding, Nature Neuroscience 2(11):947 to 957.

## 24. Known gaps and limitations
Release finding: the definition says "supremum of mutual information" but omits "over input distributions subject to declared constraints"; without that the phrase could be read as the largest MI observed. Capacity of human communication channels (handoffs, alarms) is not measurable in the strict sense; those uses are analogies. The retina figure (S4) is an extrapolation from guinea pig to human and is graded moderate. The release has no relation from a quality to the bound it imposes on another quantity (capacity bounds mutual information and throughput); BCSOR:113 defined against is the nearest fit. BCSOR:101 derived from is used for a quality derived from information quantities, which stretches its information-artifact domain.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 3. CM0: coherent specification only, not independently reviewed or tested.
