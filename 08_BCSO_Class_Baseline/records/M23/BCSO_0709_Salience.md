---
id: BCSO:0709
label: Salience
module: M23
parent: Quality
constraints: A02, A45, A53
predicates: none
links:
  - BCSOR:117 BCSO:0098 | quality of: a finding has salience, how strongly it stands out from the rest of the case and competes for the clinician's processing
  - BCSOR:117 BCSO:0373 | quality of: an alert is designed to be salient in proportion to its urgency
  - BCSOR:025 BCSO:0668 | salience contributes to bottom-up capture of attention
  - BCSOR:026 BCSO:0649 | mediated by: salient events evoke phasic dopamine and noradrenaline responses that prioritize processing and learning
  - BCSOR:025 BCSO:0385 | vivid, salient cases and findings contribute to cognitive biases such as availability and anchoring
---
# BCSO:0709 Salience

## 1. Identity
ID BCSO:0709, label Salience, module M23 Cognition & Learning, parent Quality. Tier 2, RC-3.0 draft addition.
Definition: "A quality of a stimulus, event or state by which it stands out from its context and competes for priority in processing."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A relational quality: it inheres in a stimulus, event or state, but only relative to a context and a processing system. Parent Quality fits, provided the context and observer are declared (A45). [authoring judgment]

## 3. Scope and distinctions
An instance needs a bearer (stimulus, event, finding, alert), a context it stands out from, a processing system it competes in, a measure of how much it stands out, and a time. A red item among green ones (feature contrast) [S1, high]; an unexpected event that changes the observer's beliefs (surprise) [S2, moderate]; a single hypotensive reading among normal ones on a ward chart; a monitor alarm among dozens of non-actionable alarms are instances.
- Attention BCSO:0668: the selection process; salience is a quality that biases it. Test: is it a property of the item in context (salience) or of the observer's allocation (attention)?
- Value estimate BCSO:0713: expected reward; a salient event can be valueless or aversive. Incentive salience (wanting) is a motivational sense, closer to Motivational state BCSO:0699 (field 24).
- Severity BCSO:0126 and Acuity BCSO:0381: clinical importance; a finding can be salient and unimportant or important and not salient. That gap is the clinical hazard.
- Anomalous finding BCSO:0360: inconsistent with models; often salient, but salience is about standing out to an observer, not about inconsistency with a knowledge claim.

## 4. Necessary conditions
- A context the bearer differs from. With no context, there is intensity but not salience.
- A processing system in which bearers compete for priority. Salience is always salience to someone or something.
- A difference large enough to change priority. Remove it and the bearer does not stand out.

## 5. Required attributes
- `bearer_ref`, `context_ref`, `observer_or_system_ref` (A45), `time` (A02).
- `source` (feature contrast, novelty, surprise, reward or threat association), `magnitude` with method, `scale` (A53).

## 6. Connections
- is_a Quality (upper level).
- quality of (BCSOR:117) BCSO:0098 Finding and BCSO:0373 Alert.
- contributes to (BCSOR:025) BCSO:0668 Attention: bottom-up capture.
- mediated by (BCSOR:026) BCSO:0649 Phasic signalling.
- contributes to (BCSOR:025) BCSO:0385 Cognitive bias.
- Incoming: Replay BCSO:0706 is moderated by salience.

## 7. Domain profile bindings
Not warranted: salience has no clinical terminology code; alarm standards set priority levels by urgency, not by measured salience.

## 8. Physiological exemplar
Saliency-map models predict where people first look from local feature contrast in colour, intensity and orientation [S1, high]; surprise, the change in an observer's beliefs caused by an event, predicts gaze better than feature contrast alone [S2, moderate]. Dopamine neurons include populations that respond to salient events whether rewarding or aversive, alongside value-coding populations [S3, moderate]. Anterior insula and dorsal anterior cingulate form an intrinsic connectivity network associated with salience processing [S4, moderate]. In associative learning, stimuli whose outcomes were recently unpredicted receive more processing (Pearce-Hall associability) [S5, high].

## 9. Failure and pathophysiology
Aberrant salience: excess dopamine release is proposed to assign salience to irrelevant stimuli and thoughts, from which delusions arise as explanations [S6, moderate]. Blunted salience to relevant events: alarm fatigue, where clinicians exposed to large numbers of non-actionable alarms (reported as 72% to 99% of alarms in reviewed studies) respond less to real ones [S7, moderate]. Reasoning failure: salient features (a dramatic finding, a recent vivid case) drive judgement out of proportion to their diagnostic value [S8, high].

## 10. Observables and measurement
First-fixation and dwell time on eye tracking [S1, high]; computational saliency maps; detection latency for an alarm; ratings of conspicuity; in learning, associability estimates from model fits [S5, moderate]. Salience is always measured relative to a context and an observer [authoring judgment].

## 11. Temporal behaviour
Bottom-up capture by a salient stimulus occurs within a few hundred milliseconds [S1, moderate]. Salience habituates with repetition of an inconsequential stimulus, which is the mechanism of alarm fatigue [S7, moderate]. Novelty-based salience falls as the stimulus becomes familiar [authoring judgment].

## 12. Clinical reasoning use
Question: does what stands out match what matters? It drives alarm and display design (salience proportional to urgency), warns that a salient finding can anchor a differential, and that an important but quiet finding (a slowly rising lactate, a narrowing pulse pressure in compensated haemorrhage) can be missed. Ignoring it equates conspicuousness with importance. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Antipsychotic response in first-episode schizophrenia was associated with striatal D2 receptor occupancy above about 65%, with hyperprolactinaemia above about 72% and extrapyramidal effects above about 78% [Evidence: observational] [S9, high]; the aberrant-salience account proposes that D2 blockade dampens the salience of psychotic content [S6, moderate].
- Reducing non-actionable alarms (customizing thresholds and delays) is recommended to restore the salience of actionable alarms [Evidence: expert consensus] [S7, moderate].

## 14. Non-biological realization
Anomaly and surprise scores in monitoring systems; priority in prioritized replay buffers (transitions with larger errors replayed more); saliency maps in computer vision [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Feature-contrast saliency: S(x) = Σ_features N(|F_center(x) − F_surround(x)|), combined across scales [S1, high]. Bayesian surprise: KL(P(M | D) ‖ P(M)) [S2, moderate]. Pearce-Hall associability: α_{t+1} = γ·|λ_t − V_t| + (1 − γ)·α_t [S5, high]. Alert salience target: perceived salience ∝ urgency rank. [authoring judgment]

## 16. Parameters and ranges
- striatal D2 occupancy associated with antipsychotic response | Occ_D2_response | above about 65 | % | [S9, high]
- striatal D2 occupancy associated with hyperprolactinaemia | Occ_D2_prolactin | above about 72 | % | [S9, high]
- striatal D2 occupancy associated with extrapyramidal side effects | Occ_D2_EPS | above about 78 | % | [S9, high]
- proportion of non-actionable or false clinical monitor alarms in reviewed studies | p_alarm_false | about 72 to 99 | % | [S7, moderate]

## 17. Computational realization
A `Salience` attribute on findings, alerts and events, computed by a declared method relative to a declared context and observer. RT11 (monitor) checks that alert salience tracks urgency and counts non-actionable alerts per clinician-hour; RT07 (reasoning engine) can flag when the most salient finding dominates a differential while a less salient, high-severity finding is unexplained. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P016 SafeAbstentionRequired depends on monitoring; a monitor whose alerts have lost salience (alarm fatigue) is functionally absent, which should count as insufficient monitoring.

## 19. Executable check
Given an instance, verify a bearer, a context, an observer or system and a method. It refuses a salience value with no declared context (A45), refuses to use salience as a proxy for severity, and refuses an alert design whose salience order inverts its urgency order.

## 20. Falsifier
If items with high feature contrast or surprise were no more likely to be fixated, detected or learned about than items without it, salience as defined would not affect priority [S1, high] [S2, moderate]; if aberrant salience measures did not differ in psychosis, the account in field 9 would fail [S6, moderate].

## 21. Competency questions
- What stands out in this case or display, to whom, and why?
- Does the salience of findings and alerts match their severity and urgency?
- Is a salient but low-value finding anchoring the differential?

## 22. Axiom bindings
- A02 State-time binding: salience changes as context and observer change.
- A45 Reference contextuality: salience is defined only against a context and an observer.
- A53 Scale binding: perceptual salience, neural salience signals and team-level salience of an alert are different claims.

## 23. Source register
- S1: Itti L and Koch C, 2001, Computational modelling of visual attention, Nature Reviews Neuroscience 2(3):194 to 203.
- S2: Itti L and Baldi P, 2009, Bayesian surprise attracts human attention, Vision Research 49(10):1295 to 1306.
- S3: Bromberg-Martin ES, Matsumoto M and Hikosaka O, 2010, Dopamine in motivational control: rewarding, aversive, and alerting, Neuron 68(5):815 to 834.
- S4: Seeley WW et al., 2007, Dissociable intrinsic connectivity networks for salience processing and executive control, Journal of Neuroscience 27(9):2349 to 2356.
- S5: Pearce JM and Hall G, 1980, A model for Pavlovian learning: variations in the effectiveness of conditioned but not of unconditioned stimuli, Psychological Review 87(6):532 to 552.
- S6: Kapur S, 2003, Psychosis as a state of aberrant salience: a framework linking biology, phenomenology, and pharmacology in schizophrenia, American Journal of Psychiatry 160(1):13 to 23.
- S7: Sendelbach S and Funk M, 2013, Alarm fatigue: a patient safety concern, AACN Advanced Critical Care 24(4):378 to 386.
- S8: Tversky A and Kahneman D, 1974, Judgment under uncertainty: heuristics and biases, Science 185(4157):1124 to 1131.
- S9: Kapur S, Zipursky R, Jones C, Remington G and Houle S, 2000, Relationship between dopamine D2 occupancy, clinical response, and side effects: a double-blind PET study of first-episode schizophrenia, American Journal of Psychiatry 157(4):514 to 520.

## 24. Known gaps and limitations
- Release finding: "salience" is used in two senses in M23 sources, perceptual or attentional salience (this definition) and incentive salience (wanting, Berridge), which is motivational. The translation note ("priority in replay buffers") and why_needed ("aberrant salience is a model of psychosis") mix both; a sibling class "Incentive salience" under Motivational state BCSO:0699 may be needed.
- Wanted relation: a link from an intervention to a quality it changes; BCSOR:121 modulates and BCSOR:126 counteracts do not take a Quality as range, so the D2-antagonist effect on aberrant salience is only textual (field 13). BCSOR:126 would fit if "aberrant salience" were a Pathological process class.
- The 72% to 99% figure is quoted as reported in the review (S7), graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
