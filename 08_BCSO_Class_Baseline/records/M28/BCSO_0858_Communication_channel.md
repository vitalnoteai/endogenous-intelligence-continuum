---
id: BCSO:0858
label: Communication channel
module: M28
parent: BCSO:0007
constraints: A03, A24, A34, A44
predicates: none
links:
  - BCSOR:007 BCSO:0854 | the channel's input and output are signals; its defining state variables are the input and output signal values
  - BCSOR:117 BCSO:0107 | has quality: every physical channel adds noise, which with bandwidth sets how much information it can carry
  - BCSOR:018 BCSO:0048 | constrained by: a channel's information rate is bounded by its capacity, max over input distributions of I(X;Y)
  - BCSOR:071 BCSO:0227 | a channel delays the signal (conduction, circulation, transcription) and the latency matters when it closes a control loop
  - BCSOR:003 BCSO:0178 | a verbal or written channel carries state, evidence and pending actions during a clinical handoff
  - BCSOR:114 BCSO:0642 | realized by: endocrine signalling realizes a broadcast channel through the circulation from gland to receptor-bearing tissues
---
# BCSO:0858 Communication channel

## 1. Identity
ID BCSO:0858, label Communication channel, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0007 Connection, tier 2.
Release definition (RC-3.0 draft): "A medium or pathway through which a signal passes from source to receiver, characterised by a conditional distribution of outputs given inputs."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A relational entity (a connection) characterised by a conditional probability distribution p(y|x). Parent Connection BCSO:0007 fits for the physical pathway; the information-theoretic channel is the conditional distribution, an abstraction of it (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names source, receiver, medium, input and output alphabets, the conditional distribution or noise model, bandwidth, latency and capacity. The baroreceptor afferent nerve, a hormone travelling in plasma to target receptors, a clinical handoff conversation, and a network link are instances.
- Signal BCSO:0854 (Tier 1): what passes through the channel.
- Connection BCSO:0007: the parent; a connection becomes a channel when a source, a receiver and p(y|x) are declared.
- Interface BCSO:0006: a boundary where exchange occurs; a channel may cross several interfaces.
- Handoff BCSO:0178: a process that uses a channel; the handoff is the event, the channel its medium.
- Signalling process BCSO:0638 (Tier 1, M22) and Endocrine signalling BCSO:0642 (Tier 2): biological processes that realize channels.
- Filter BCSO:0317 (Tier 2, M03): a component that shapes a signal; a channel's transfer function may include filtering.

## 4. Necessary conditions
- A declared source and receiver.
- A declared input and output (alphabets or signal spaces).
- A conditional distribution of output given input (or a noise and distortion model that determines it).

## 5. Required attributes
- `source_ref`, `receiver_ref`, `medium`, `input_space`, `output_space`, `transition_model` (p(y|x) or y = h∗x + n), `bandwidth` (Hz), `noise_model` and SNR, `latency`, `capacity` estimate, `loss_rate`, `encoding` used (A44), `time` (A02 for time-varying channels).

## 6. Connections
- is_a BCSO:0007 Connection (release parent).
- has state variable (BCSOR:007) BCSO:0854 Signal: input and output.
- has quality (BCSOR:117) BCSO:0107 Noise: additive and multiplicative noise, distortion.
- constrained by (BCSOR:018) BCSO:0048 Capacity: Shannon capacity.
- has latency (BCSOR:071) BCSO:0227 Latency: conduction and transport delay.
- participates in (BCSOR:003) BCSO:0178 Handoff: the medium of a handoff.
- realized by (BCSOR:114) BCSO:0642 Endocrine signalling: a broadcast channel.
- Incoming: Mutual information BCSO:0866 is about the channel.

## 7. Domain profile bindings
Not warranted: communication channel is domain-neutral; network links and device interfaces are specified in engineering standards (IEEE, HL7 transport profiles) within their own domain profiles, not here.

## 8. Physiological exemplar
Baroreflex afferent channel: carotid sinus stretch is encoded as action potential frequency in the glossopharyngeal nerve and decoded in the nucleus tractus solitarius; the channel saturates outside roughly 60 to 180 mmHg [S1, high]. Conduction velocity in large myelinated fibres reaches about 100 m/s, so the neural channel adds tens of milliseconds of delay, whereas an endocrine channel through the circulation adds seconds to minutes (circulation time) plus receptor and transcription delays [S1, high]. Single-cell biochemical channels carry about 1 bit about stimulus dose [S2, moderate]. Clinical handoff: a structured handoff channel (I-PASS) was associated with fewer medical errors and preventable adverse events in a multicentre study [S3, moderate].

## 9. Failure and pathophysiology
Channel loss (baroreceptor denervation, autonomic neuropathy), noise (low-perfusion pulse oximetry), saturation (pressure beyond the baroreceptor range), excessive latency, and in human systems omission or distortion of information at handoff [S1, high] [S3, moderate]. Reasoning failure: treating the receiver's estimate as the source state (A03), or ignoring the channel's latency when it closes a feedback loop. [authoring judgment]

## 10. Observables and measurement
Bandwidth (Hz), SNR (dB), bit error or message loss rate, latency (ms), and capacity (bits/s) estimated from input-output data [S4, high]. For handoffs: omission rate of key items, error rates after transfer [S3, moderate].

## 11. Temporal behaviour
Channels may be stationary or time-varying (fading links, receptor desensitization reducing the gain of a hormonal channel). Latency adds a pure delay to any loop the channel closes, reducing stability margins [authoring judgment]. Neural channels operate in milliseconds, endocrine in minutes to hours, handoffs at shift boundaries. [S1, high]

## 12. Clinical reasoning use
Question: what passes from source to receiver, how distorted and how late? It explains why a monitor value lags or misrepresents the patient, why a hormone's effect is delayed, and where information is lost at transitions of care. Ignoring it leads to trusting a degraded channel or blaming the receiver for loss that occurred in transmission. [authoring judgment]

## 13. Intervention and pharmacological evidence
Structured handoff programmes (I-PASS) improve the handoff channel and were associated with lower rates of medical errors and preventable adverse events [Evidence: observational] [S3, moderate]. Drugs that block or desensitize receptors reduce the gain of a hormonal channel at the receiver (beta-blockade on catecholamine signalling) [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
Network links, inter-agent message buses, model-to-tool interfaces, and context windows passing state between agents [authoring judgment]. Mapping kind: identity/reuse; the information-theoretic channel p(y|x) is the same object in biology and engineering (Shannon) [S4, high]. Claims that a biological channel operates near capacity are TM0 until measured.

## 15. Mathematical representation
Discrete memoryless channel: (X, p(y|x), Y) [S4, high]. Capacity C = max_{p(x)} I(X;Y) [S4, high]. Binary symmetric channel with crossover p: C = 1 − H_b(p) bits per use [S6, high]. Band-limited additive white Gaussian noise channel: C = B log2(1 + S/N) bits/s (Shannon-Hartley) [S7, high]. Physical model: y(t) = (h ∗ x)(t − τ) + n(t), with impulse response h, latency τ and noise n. Noisy channel coding theorem: rates R < C are achievable with arbitrarily small error, rates R > C are not [S4, high].

## 16. Parameters and ranges
- baroreceptor operating pressure range | P_baro | about 60 to 180 | mmHg | [S1, high]
- conduction velocity, large myelinated fibres | v_cond | up to about 100 | m/s | [S1, high]
- information capacity of single-cell TNF to NF-κB channel | C_NFκB | about 1 | bit | [S2, moderate]
- capacity of a binary symmetric channel | C_BSC | 1 − H_b(p) | bit per use | [S6, high]

## 17. Computational realization
A `Channel` object `{source_ref, receiver_ref, medium, input_space, output_space, transition_model, bandwidth, noise_model, latency, capacity, loss_rate}`. RT05 (semantic validator) refuses a derived state whose source channel quality is below profile floor; RT11 (monitor) separates channel failure (lead off, link down) from state change; RT06 (event-sourced state store) logs latency so that RT07 (reasoning engine) can align observations to the time of the source state; for handoffs, RT09 (assurance kernel) checks that the receiving agent acknowledged required items (A24). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Communication channel in its source basis; channel quality affects the freshness and integrity terms of P006 EvidenceSufficient through the evidence items it delivers, not as an argument.

## 19. Executable check
`check_channel(ch)` refuses a channel with no source, receiver or transition model, a claimed information rate above its declared capacity, or a latency missing where the channel closes a control loop; it refuses a handoff record that lacks required items.

## 20. Falsifier
If the output distribution of a declared channel did not depend on its input (output independent of input across inputs), the pathway is not a communication channel between the declared source and receiver; and if reliable communication were achieved above computed capacity, the channel model would be wrong.

## 21. Competency questions
- How much does the receiver's estimate lag and distort the source state?
- Where in this chain of channels is information lost?
- Did the handoff channel transfer all required state, evidence and pending actions?

## 22. Axiom bindings
- A03 Observation-state separation: what arrives through a channel is evidence of the source state, not the state.
- A24 Handoff sufficiency: handoff channels must carry state, evidence, uncertainty and pending actions.
- A34 Semantic determinacy: alphabets, units and transition model are declared.
- A44 Procedure dependence: encoding and filtering on the channel are preserved with the data.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on nervous regulation of the circulation and on nerve fibre conduction; chapter/page to confirm.
- S2: Cheong R, Rhee A, Wang CJ, Nemenman I and Levchenko A, 2011, Information transduction capacity of noisy biochemical signaling networks, Science 334(6054):354 to 358.
- S3: Starmer AJ, Spector ND, Srivastava R et al., 2014, Changes in medical errors after implementation of a handoff program, New England Journal of Medicine 371(19):1803 to 1812.
- S4: Cover TM and Thomas JA, 2006, Elements of Information Theory, 2nd edition, Wiley-Interscience; chapters 7 and 9 (channel capacity, Gaussian channel); page to confirm.
- S5: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; chapter on adrenergic agonists and antagonists; edition and page to confirm.
- S6: Shannon CE, 1948, A mathematical theory of communication, Bell System Technical Journal 27:379 to 423 and 623 to 656.
- S7: Shannon CE, 1949, Communication in the presence of noise, Proceedings of the IRE 37(1):10 to 21.

## 24. Known gaps and limitations
Release finding: the definition fuses a physical pathway (medium) with an abstract conditional distribution; parent Connection BCSO:0007 fits the first, while p(y|x) is an information content entity. Profiles should record both. A broadcast channel (one hormone, many targets) is not a single source-receiver pair; the class needs a multi-receiver variant. Wanted link: Channel capacity BCSO:0872 (Tier 3) in place of the generic Capacity BCSO:0048 used here. Wanted relation: "transmits / transmitted by" between a channel and a signal; BCSOR:007 has state variable is the nearest fit.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
