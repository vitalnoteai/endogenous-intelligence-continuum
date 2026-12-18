---
id: BCSO:0691
label: Forgetting
module: M23
parent: BCSO:0014
constraints: A02, A12, A35
predicates: none
links:
  - BCSOR:026 BCSO:0696 | mediated by: much forgetting is mediated by interference from other learning rather than by passive decay
  - BCSOR:111 BCSO:0673 | inhibits: forgetting degrades the accessibility or content of a memory trace
  - BCSOR:073 BCSO:0224 | forgetting proceeds at a rate that slows with time since learning (decelerating forgetting curve)
  - BCSOR:111 BCSO:0707 | inhibited by: retrieval practice (testing) slows forgetting more than restudy
  - BCSOR:064 BCSO:0110 | maps to: time-to-live expiry and cache eviction of stored data, governed by freshness requirements, are the artifact counterpart (heuristic)
---
# BCSO:0691 Forgetting

## 1. Identity
ID BCSO:0691, label Forgetting, module M23 Cognition & Learning, parent BCSO:0014 Process. Tier 2, RC-3.0 draft addition.
Definition: "Loss of accessibility or content of stored information over time through decay, interference, retrieval failure or active removal."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process (loss over time) with several mechanisms. Parent Process fits. The definition joins loss of accessibility (the trace exists but cannot be retrieved) and loss of content (the trace is degraded or removed); the record keeps the two apart as attributes. [authoring judgment]

## 3. Scope and distinctions
An instance needs stored information shown to be available at one time, a later failure or degradation of retrieval, and the interval between. A patient who could state their anticoagulant dose at discharge but not two weeks later, a nurse whose CPR skills decline in the months after training, and a model whose accuracy on an old task falls after training on a new one are instances.
- Interference BCSO:0696: one mechanism of forgetting (mediated by), not forgetting itself.
- Extinction BCSO:0690: response decline through new learning when a contingency is removed; forgetting needs no such learning trials.
- Encoding failure (BCSO:0684): information never stored was not forgotten. Test: was it shown to be available after encoding?
- Retrieval BCSO:0707: a retrieval failure that resolves with a better cue is forgetting of accessibility, not of content.
- Machine unlearning: deliberate removal is included in the definition as "active removal".

## 4. Necessary conditions
- Information shown to be stored at an earlier time. Otherwise the failure is encoding, not forgetting.
- A later loss of accessibility or content on a comparable test.
- An elapsed interval. Forgetting is defined over time.

## 5. Required attributes
- `item_ref`, `first_test` and `later_test` with times and procedures (A02, A44 by practice).
- `loss_type` (accessibility or content), `mechanism` (decay, interference, retrieval failure, active removal, unknown).
- `cue_conditions` at test, `interval_activity` (sleep, new learning), `deliberate` (true for unlearning or erasure).

## 6. Connections
- is_a BCSO:0014 Process.
- mediated by (BCSOR:026) BCSO:0696 Interference.
- inhibits (BCSOR:111) BCSO:0673 Memory trace: degrades accessibility or content.
- changes at rate (BCSOR:073) BCSO:0224 Rate of change: the forgetting curve.
- inhibited by (BCSOR:111) BCSO:0707 Retrieval: retrieval practice slows forgetting.
- maps to (BCSOR:064) BCSO:0110 Freshness: data expiry.

## 7. Domain profile bindings
Not warranted: forgetting is a general cognitive and computational process; clinical codes address amnesia and dementia, which belong to condition classes.

## 8. Physiological exemplar
Ebbinghaus measured his own retention of nonsense syllables by savings in relearning and found rapid early loss followed by slower loss [S1, high]; forgetting across many datasets is well described by a power function of time [S2, high]. Retention after sleep was better than after equal time awake, an early argument that interference rather than decay drives much forgetting [S3, high] [S4, high]. Retrieving some items can cause forgetting of related unretrieved items (retrieval-induced forgetting) [S5, high]. Active forgetting mechanisms have been described in flies and rodents, in which signalling pathways remove memories [S6, moderate].

## 9. Failure and pathophysiology
Accelerated forgetting in some epilepsies and in early Alzheimer disease; loss of resuscitation and procedural skills months after training without practice [S7, moderate]. Adaptive forgetting fails when outdated information persists (an old protocol remembered after a change, proactive interference). In artificial systems: catastrophic forgetting [S8, high]; failure to remove data that must be erased. Reasoning failure: concluding that information was never given (or never learned) when it was forgotten, or that it was forgotten when it was never encoded (A12). [authoring judgment]

## 10. Observables and measurement
Retention curves from repeated testing at delays; savings in relearning [S1, high]; recall versus recognition or cued recall to separate accessibility from content loss; in models, held-out performance on earlier tasks after new training [S8, high]. [authoring judgment]

## 11. Temporal behaviour
Rapid initial loss, then slower loss (power-law-like) [S2, high]; slowed by sleep after learning [S3, high], by spaced practice [S9, high] and by retrieval practice [S10, high]. Skill decay for rarely used procedures appears within months. [S7, moderate]

## 12. Clinical reasoning use
Question: has information or skill that was once available been lost, and by which mechanism? It drives refresher training intervals, repeat and written discharge teaching, and checks of medication knowledge at follow-up. Ignoring it assumes that training and teaching persist, or that a failure now means it was never learned. [S7, moderate] [S10, high]

## 13. Intervention and pharmacological evidence
- Retrieval practice (testing) produced better retention after a week than restudy of the same material [Evidence: RCT] [S10, high].
- Spacing study sessions improves long-term retention compared with massed study across many experiments [Evidence: RCT] [S9, high].
- The right to erasure obliges controllers to delete personal data on valid request, a legal requirement for deliberate forgetting in data systems [Evidence: guideline] [S11, high].

## 14. Non-biological realization
Cache eviction, time-to-live expiry, machine unlearning (removing a training example's influence from a model) [S12, moderate], and catastrophic forgetting in continual learning [S8, high]. Mapping kind: functional for loss of stored information over time; TM0. Deliberate removal in governed systems must itself be recorded (A35). [authoring judgment]

## 15. Mathematical representation
Retention R(t) after interval t: power form R(t) = a·(1 + b·t)^(−c) or exponential R(t) = exp(−t/τ) [S2, high]. Accessibility versus content: P(recall given cue q, t) = P(content survives to t)·P(access given q, content). Interference form: dR/dt = −k_d·R − k_i·L(t)·R, with new learning load L(t). [authoring judgment]

## 16. Parameters and ranges
- exponent of a power-law forgetting function | c | dataset-specific, below 1 in many fits | dimensionless | [S2, moderate]
- retention interval in the testing-effect study showing a retrieval-practice advantage | Δt_test | 7 | days | [S10, high]

## 17. Computational realization
A `RetentionPolicy` and `ForgettingEvent`: item, store, test times, loss type, mechanism, and for deliberate removal, request, authority and confirmation. RT06 (event-sourced state store) records deletion and expiry events so that removal is itself auditable (A35). RT11 (monitor) schedules refreshers and re-tests. RT05 (semantic validator) refuses to report "not known" as "never taught" without an earlier test (A12). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: freshness predicates on evidence are the governed counterpart of forgetting stale information.

## 19. Executable check
Given an instance, verify an earlier successful test, a later test and the interval. It refuses a forgetting claim with no earlier evidence of storage (encoding failure), refuses an undocumented deletion in a governed store, and returns UNKNOWN for loss type when only free recall was tested.

## 20. Falsifier
If retention showed no systematic decline with delay across items and people, or sleep after learning never improved retention relative to wake, the record's account of forgetting as time-dependent and interference-mediated would be wrong.

## 21. Competency questions
- Was this information shown to be known earlier, and when?
- Is the loss of access (recoverable with cues) or of content?
- When should the training or teaching be refreshed?

## 22. Axiom bindings
- A02 State-time binding: forgetting is defined by the interval between tests.
- A12 Uncertainty explicitness: "not recalled now" is not "never stored" and not "erased".
- A35 Version provenance: deliberate removal from a model or store produces a version that must be identifiable.

## 23. Source register
- S1: Ebbinghaus H, 1885, Über das Gedächtnis, Duncker and Humblot, Leipzig; English translation by Ruger HA and Bussenius CE, 1913, Memory: A Contribution to Experimental Psychology, Teachers College, Columbia University.
- S2: Wixted JT and Ebbesen EB, 1991, On the form of forgetting, Psychological Science 2(6):409 to 415.
- S3: Jenkins JG and Dallenbach KM, 1924, Obliviscence during sleep and waking, American Journal of Psychology 35(4):605 to 612.
- S4: Wixted JT, 2004, The psychology and neuroscience of forgetting, Annual Review of Psychology 55:235 to 269.
- S5: Anderson MC, Bjork RA and Bjork EL, 1994, Remembering can cause forgetting: retrieval dynamics in long-term memory, Journal of Experimental Psychology: Learning, Memory, and Cognition 20(5):1063 to 1087.
- S6: Davis RL and Zhong Y, 2017, The biology of forgetting: a perspective, Neuron 95(3):490 to 503.
- S7: Arthur W, Bennett W, Stanush PL and McNelly TL, 1998, Factors that influence skill decay and retention: a quantitative review and analysis, Human Performance 11(1):57 to 101.
- S8: McCloskey M and Cohen NJ, 1989, Catastrophic interference in connectionist networks: the sequential learning problem, Psychology of Learning and Motivation 24:109 to 165.
- S9: Cepeda NJ, Pashler H, Vul E, Wixted JT and Rohrer D, 2006, Distributed practice in verbal recall tasks: a review and quantitative synthesis, Psychological Bulletin 132(3):354 to 380.
- S10: Roediger HL and Karpicke JD, 2006, Test-enhanced learning: taking memory tests improves long-term retention, Psychological Science 17(3):249 to 255.
- S11: Regulation (EU) 2016/679 (General Data Protection Regulation), Article 17, Right to erasure, Official Journal of the European Union L 119, 4 May 2016.
- S12: Bourtoule L et al., 2021, Machine unlearning, IEEE Symposium on Security and Privacy, pages 141 to 159.

## 24. Known gaps and limitations
- Release finding: the definition bundles loss of accessibility (trace intact) and loss of content (trace degraded or removed), which have different remedies and different falsifiers; the record carries the distinction as an attribute, but profiles may need two subclasses.
- The skill-decay source (S7) is a general meta-analysis of skill retention, not specific to resuscitation; resuscitation-specific decay data should be added.
- The link "inhibited by: Retrieval" uses Retrieval BCSO:0707 for retrieval practice; a class for retrieval practice or rehearsal does not exist.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
