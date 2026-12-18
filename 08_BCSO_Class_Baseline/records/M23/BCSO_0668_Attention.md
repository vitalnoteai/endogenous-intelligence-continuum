---
id: BCSO:0668
label: Attention
module: M23
parent: BCSO:0015
constraints: A03, A12, A53
predicates: none
links:
  - BCSOR:018 BCSO:0048 | constrained by: attention exists because processing capacity is limited and is bounded by it
  - BCSOR:015 BCSO:0046 | consumes: selection allocates a limited processing resource (time, representational bandwidth, compute)
  - BCSOR:026 BCSO:0676 | mediated by: in predictive-processing accounts, selection is implemented by raising the precision of attended prediction errors (contested)
  - BCSOR:121 BCSO:0631 | modulated by: attentional selection is partly realized as multiplicative gain change in sensory neurons
  - BCSOR:105 BCSO:0373 | triggered by: an alert is a designed bottom-up capture of a designated agent's attention
  - BCSOR:098 BCSO:0288 | has hazard: whatever is not selected can be missed (inattentional blindness, alert fatigue)
---
# BCSO:0668 Attention

## 1. Identity
ID BCSO:0668, label Attention, module M23 Cognition & Learning, parent BCSO:0015 System process. Tier 1, RC-3.0 draft addition.
Definition: "A process that selectively allocates limited processing resources to a subset of available information, driven by goals (top-down) or salience (bottom-up)."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process: an ongoing allocation that has a time course, a selected subset and an unselected remainder. Parent System process fits, because the allocation is defined relative to a declared processing system (a brain, a clinician, a transformer layer, an alerting pipeline). [authoring judgment]

## 3. Scope and distinctions
An instance needs a declared processor with a capacity limit, a set of available inputs larger than can be fully processed, a selected subset, and a driver (goal or salience). A resident scanning a trauma bay for the next sign while the monitor alarms is one; a multi-head attention layer computing weights over 4096 tokens is another.
- Precision weighting BCSO:0676: one proposed mechanism of attention (scaling errors by reliability). Test: can selection be described without any reliability estimate? If yes (pure goal-relevance routing), it is attention without precision weighting.
- Gain modulation BCSO:0631: a neuromodulatory change of input-output slope that can implement attention but also occurs without selection (global arousal gain). Test: is the gain change restricted to a subset of inputs chosen by goal or salience?
- Metacognitive monitoring BCSO:0674: evaluates one's own processing; attention selects what to process. Test: is the object the world's inputs or the system's own processing?
- Alert BCSO:0373: an information artifact designed to capture attention; the artifact is not the allocation.
- Arousal state BCSO:0630: the overall level of responsiveness; attention is the distribution within it. An aroused but inattentive delirious patient shows the two dissociate.
- Wanted Tier 2 neighbours: Salience BCSO:0709, Vigilance BCSO:0714, Working memory BCSO:0715, Executive control BCSO:0688 (field 24).

## 4. Necessary conditions
- A capacity limit on processing. Remove it and there is nothing to allocate; all inputs are processed.
- More available information than capacity. Remove it and selection is trivial.
- A selection that favours some inputs over others in downstream processing. Remove it and the process is uniform processing, not attention.
- A driver: a goal representation (top-down) or a stimulus property (bottom-up). Remove it and the selection is noise.

## 5. Required attributes
- `processor_ref` (the system whose resources are allocated) and its `capacity` with unit.
- `candidate_set` and `selected_set` (or weights over the candidate set summing to at most the capacity).
- `driver` in {top_down, bottom_up, mixed} with the goal or salience source named.
- `time` or interval (A02 via parent) and `scale` (neuron, network, person, team, software module) (A53).

## 6. Connections
- is_a BCSO:0015 System process: attention is a process of a declared processing system.
- constrained by (BCSOR:018) BCSO:0048 Capacity: the processing limit that makes selection necessary.
- consumes (BCSOR:015) BCSO:0046 Resource: the time, representational bandwidth or compute allocated.
- mediated by (BCSOR:026) BCSO:0676 Precision weighting: the predictive-processing proposal that attention is the optimization of precision; a hypothesis, not settled.
- modulated by (BCSOR:121) BCSO:0631 Gain modulation: attended stimuli evoke larger, multiplicatively scaled responses in visual cortex.
- triggered by (BCSOR:105) BCSO:0373 Alert: an alarm or early-warning flag is engineered bottom-up capture.
- has hazard (BCSOR:098) BCSO:0288 Hazard: unattended signals are missed, the cost of every selection.

## 7. Domain profile bindings
Not warranted: attention is a domain-neutral cognitive process and no single external code captures the process as opposed to its clinical findings.

## 8. Physiological exemplar
Two attentional systems are distinguished in human imaging: a dorsal frontoparietal network for goal-directed (top-down) selection and a right-lateralized ventral network that reorients attention to salient unexpected events (bottom-up) [S2, high]; earlier work separated orienting, alerting and executive networks [S1, high]. Attention biases the competition between stimuli for neural representation [S3, high]. In the emergency department, a clinician fixed on a visible limb fracture (goal: splint it) may not select the slowly rising heart rate and narrowing pulse pressure of a concealed pelvic haemorrhage; experts are not immune, since 83 percent of radiologists searching CT scans for lung nodules failed to notice a large gorilla image inserted in the scan [S7, moderate].

## 9. Failure and pathophysiology
Inattention is the cardinal required feature of delirium in the Confusion Assessment Method (acute onset and fluctuating course plus inattention, plus disorganized thinking or altered level of consciousness) [S6, high]. Other failures: neglect after right parietal injury, attentional capture by irrelevant salience, and in systems, alert fatigue, where repeated low-value alerts lead clinicians to override drug-safety alerts in 49 to 96 percent of cases [S8, high]. The reasoning failure is to treat unselected information as absent or normal (A12). [authoring judgment]

## 10. Observables and measurement
In people: bedside tests of attention (months of the year backwards, digit span, the CAM inattention item) [S6, high]; reaction time and accuracy in cueing tasks; the attentional blink, a dip in report of a second target presented about 200 to 500 ms after a first [S12, high]. In neurons: firing-rate modulation by attended location. In software: attention weight maps, which describe routing but are not by themselves an explanation of a model's decision. [authoring judgment]

## 11. Temporal behaviour
Bottom-up capture is fast (within a few hundred milliseconds); top-down allocation is sustained for as long as the goal is held and degrades with time on task (vigilance decrement, wanted class BCSO:0714) [S1, high]. In delirium, attention fluctuates over hours, which is why the CAM requires a fluctuating course [S6, high].

## 12. Clinical reasoning use
Question: was the information that would have changed the decision ever selected? It separates "not looked at" from "looked at and judged normal", which call for different remedies (redesign of displays and alerts versus feedback on interpretation). Ignoring it produces the error of blaming knowledge when the failure was selection, and of adding more alerts to a team whose attention is already saturated [S8, high]. Delirium screening uses attention as its gate symptom [S6, high].

## 13. Intervention and pharmacological evidence
- Delirium: multicomponent non-pharmacological prevention (reorientation, sleep, hydration, mobility, sensory aids) is recommended for at-risk inpatients; no drug is recommended to treat inattention itself [Evidence: guideline] [S10, high].
- Attention-deficit/hyperactivity disorder: methylphenidate improved core symptoms over 14 months more than behavioural treatment alone in a large randomized trial [Evidence: RCT] [S11, high].
- Alert design: tiering and reducing low-value alerts is the system-level remedy for alert fatigue [Evidence: observational] [S8, moderate].

## 14. Non-biological realization
Scaled dot-product attention in transformers, softmax(QK^T/sqrt(d_k))V, allocates mixing weight over tokens by learned query-key relevance [S5, high]; an ICU early-warning system that ranks patients for review allocates a team's limited attention. Mapping kind: functional (comparable input-output role of selective weighting); TM0, because no target-domain validation is recorded and transformer "attention" shares the name more than the mechanism with biological attention. [authoring judgment]

## 15. Mathematical representation
Allocation over candidates i = 1..n with weights a_i(t) ≥ 0, Σ_i a_i(t) ≤ C (capacity). A common form is a_i = C·exp(β·π_i)/Σ_j exp(β·π_j), with priority π_i = w_td·g_i + w_bu·s_i (goal relevance g, salience s) and β the sharpness (a gain, cf. BCSO:0631). Normalization model of attention: R(x,θ) = A(x,θ)E(x,θ) / (S(x,θ) + σ), where E is stimulus drive, A the attention field and S the suppressive pool [S4, high]. Transformer attention: Attention(Q,K,V) = softmax(QK^T/sqrt(d_k))V [S5, high]. Predictive-processing variant: attention sets the precision Π_i of prediction error ε_i (see BCSO:0676) [S9, moderate].

## 16. Parameters and ranges
- attentional blink window after first target | T_AB | about 200 to 500 | ms | [S12, high]
- working-memory capacity limiting what is held after selection | K_wm | about 3 to 5 | chunks | [S13, moderate]
- drug-safety alert override rate in CPOE | r_override | 49 to 96 | percent of alerts | [S8, high]
- key dimension in base transformer attention scaling | d_k | 64 | dimensions | [S5, high]

## 17. Computational realization
An `AttentionAllocation` object: processor, candidate set, weight vector, capacity, driver, time. RT11 (monitor) carries it explicitly: every monitored channel declares whether it is currently attended, by whom, and with what review interval, so an unattended channel is reported as UNKNOWN rather than normal (A12). RT05 (semantic validator) refuses an allocation whose weights exceed declared capacity. RT08 (planner) uses it when routing alerts: a new alert is charged against the recipient's attention budget. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect role: P016 SafeAbstentionRequired is triggered when required monitoring is UNKNOWN; an unattended monitored channel is one way monitoring becomes UNKNOWN.

## 19. Executable check
Given an instance: confirm a processor, capacity and candidate set are declared; confirm Σ a_i ≤ C; confirm the driver is named. It refuses an instance with no capacity limit ("attention" to everything is not attention), refuses weights that sum above capacity, and refuses to convert an unattended channel's last value into a current normal state.

## 20. Falsifier
If performance on unattended inputs were equal to performance on attended inputs under load in a well-powered cueing study (no cost of non-selection), the class's premise of selective allocation under a capacity limit would be wrong for that processor.

## 21. Competency questions
- Which information was selected for processing at time t, by whom, and which was not?
- Is a missed finding a selection failure or an interpretation failure?
- Does adding this alert exceed the recipient's attention budget?

## 22. Axiom bindings
- A03 Observation-state separation: what is attended is an observation stream, not the state; an unattended state still exists.
- A12 Uncertainty explicitness: an unattended channel is UNKNOWN, never silently normal.
- A53 Scale binding: attention at neuron, person and team scale are different claims and must declare scale.

## 23. Source register
- S1: Posner MI and Petersen SE, 1990, The attention system of the human brain, Annual Review of Neuroscience 13:25 to 42.
- S2: Corbetta M and Shulman GL, 2002, Control of goal-directed and stimulus-driven attention in the brain, Nature Reviews Neuroscience 3(3):201 to 215.
- S3: Desimone R and Duncan J, 1995, Neural mechanisms of selective visual attention, Annual Review of Neuroscience 18:193 to 222.
- S4: Reynolds JH and Heeger DJ, 2009, The normalization model of attention, Neuron 61(2):168 to 185.
- S5: Vaswani A et al., 2017, Attention is all you need, Advances in Neural Information Processing Systems 30.
- S6: Inouye SK et al., 1990, Clarifying confusion: the confusion assessment method, Annals of Internal Medicine 113(12):941 to 948.
- S7: Drew T, Vo MLH and Wolfe JM, 2013, The invisible gorilla strikes again: sustained inattentional blindness in expert observers, Psychological Science 24(9):1848 to 1853.
- S8: van der Sijs H, Aarts J, Vulto A and Berg M, 2006, Overriding of drug safety alerts in computerized physician order entry, Journal of the American Medical Informatics Association 13(2):138 to 147.
- S9: Feldman H and Friston KJ, 2010, Attention, uncertainty, and free-energy, Frontiers in Human Neuroscience 4:215.
- S10: National Institute for Health and Care Excellence, 2010 (updated 2023), Delirium: prevention, diagnosis and management in hospital and long-term care, NICE guideline CG103.
- S11: MTA Cooperative Group, 1999, A 14-month randomized clinical trial of treatment strategies for attention-deficit/hyperactivity disorder, Archives of General Psychiatry 56(12):1073 to 1086.
- S12: Raymond JE, Shapiro KL and Arnell KM, 1992, Temporary suppression of visual processing in an RSVP task: an attentional blink?, Journal of Experimental Psychology: Human Perception and Performance 18(3):849 to 860.
- S13: Cowan N, 2001, The magical number 4 in short-term memory: a reconsideration of mental storage capacity, Behavioral and Brain Sciences 24(1):87 to 114.

## 24. Known gaps and limitations
- Wanted links (Tier 2): BCSOR:026 BCSO:0709 Salience (bottom-up driver), BCSOR:018 BCSO:0715 Working memory, BCSOR:109 BCSO:0714 Vigilance (sustained phase), BCSOR:012 BCSO:0688 Executive control (top-down driver), Tier 2.
- The definition names only goals and salience as drivers; learned value (reward history) also drives attention and is not covered. Profiles should add it.
- The link to Precision weighting reflects one theory (predictive processing); biased-competition and normalization accounts do not require it.
- No relation exists for "selects / selected by"; consumes (BCSOR:015) and constrained by (BCSOR:018) are approximations.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
