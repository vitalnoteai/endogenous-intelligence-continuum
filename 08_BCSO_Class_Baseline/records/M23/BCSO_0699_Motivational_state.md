---
id: BCSO:0699
label: Motivational state
module: M23
parent: BCSO:0016
constraints: A02, A38, A52
predicates: none
links:
  - BCSOR:121 BCSO:0713 | modulates: motivational state reweights the incentive value of outcomes and so the value estimates that drive choice
  - BCSOR:020 BCSO:0057 | responds to: internal needs such as energy or water deficit set the motivational state (hunger, thirst)
  - BCSOR:026 BCSO:0658 | mediated by: tonic dopamine level is proposed to carry the average reward rate that sets response vigour
  - BCSOR:025 BCSO:0400 | motivation contributes to adherence and to engagement in rehabilitation; apathy undermines both
  - BCSOR:064 BCSO:0266 | maps to: in an artificial agent a motivational state maps to state-dependent weights on declared objectives (heuristic)
---
# BCSO:0699 Motivational state

## 1. Identity
ID BCSO:0699, label Motivational state, module M23 Cognition & Learning, parent BCSO:0016 System state. Tier 2, RC-3.0 draft addition.
Definition: "Internal state that assigns incentive value to classes of outcomes according to current needs, directing action selection and vigour."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A time-indexed state of an agent. Parent System state fits. The definition gives the state an active role ("assigns", "directing"), which strictly belongs to the processes the state modulates; the record reads it as the state that sets those weights (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance needs a bearer agent, one or more needs or drives with levels, the outcome classes whose incentive value they change, and a time. Hunger after a fast, which raises the value of food and the speed of food-seeking, is one [S1, high]; satiety that devalues one food but not another is another [S2, high]; a ward patient's apathy after stroke, with intact ability but reduced self-initiated activity, is a disorder of it [S3, high].
- Arousal state BCSO:0630: global activation and readiness, not outcome-specific. Test: does the state change the value of particular outcomes (food over water) or responsiveness to everything? Outcome-specific means motivational.
- Modulatory state BCSO:0634: the joint tonic modulator levels; one realization of motivational state, not the same thing.
- Value estimate BCSO:0713: a learned expectation of future reinforcement; motivational state rescales the incentive value that enters it.
- Preference BCSO:0271: a declared, relatively stable ordering over outcomes in a decision context; motivational state is need-dependent and fluctuates within hours.
- Fatigue BCSO:0333: rising effort cost from sustained activity; it lowers vigour through cost, not through outcome value.

## 4. Necessary conditions
- An internal need or drive variable with a current level. Without it, value is fixed and there is no motivational state.
- Outcome-specific reweighting: a change in need changes the incentive value of the related outcome class.
- An effect on action selection or vigour. A need with no behavioural or choice consequence is a physiological deficit only.

## 5. Required attributes
- `bearer_ref`, `time` (A02).
- `needs[]` with levels and set-points (energy, fluid, temperature, social, rest).
- `outcome_weights{}` (incentive value by outcome class), `vigour` (latency or effort index).
- `assessment_source` (self-report scale, effort task, observed behaviour).

## 6. Connections
- is_a BCSO:0016 System state.
- modulates (BCSOR:121) BCSO:0713 Value estimate: need reweights incentive value.
- responds to (BCSOR:020) BCSO:0057 Resource deficit: needs come from internal deficits.
- mediated by (BCSOR:026) BCSO:0658 Tonic signalling: tonic dopamine and response vigour.
- contributes to (BCSOR:025) BCSO:0400 Adherence: motivation supports adherence and engagement.
- maps to (BCSOR:064) BCSO:0266 Objective: state-dependent objective weights in machines.

## 7. Domain profile bindings
Not warranted: no clinical terminology code names motivational state as such; validated apathy scales measure one disorder of it, not the state itself.

## 8. Physiological exemplar
Activation of hypothalamic AgRP neurons in sated mice drives rapid, intense food-seeking and eating without prior training, showing that a need signal can directly set incentive value and vigour [S1, high]. Rats trained while hungry work less for a food after it is devalued by satiety, but only once they have re-experienced the food in the new state (incentive learning) [S2, high]. Tonic dopamine is proposed to encode the average reward rate, which sets the opportunity cost of time and so the vigour of responding [S4, moderate]; dopamine depletion in nucleus accumbens shifts rats from high-effort to low-effort options without abolishing consumption [S5, moderate].

## 9. Failure and pathophysiology
Too little: apathy, a primary loss of motivation not attributable to reduced consciousness, cognitive impairment or emotional distress, common after stroke and in Parkinson disease and dementia [S3, high]; hypoactive delirium can be mistaken for it [authoring judgment]. Misdirected or excessive: compulsive drug-seeking when drug cues acquire incentive value detached from need [S6, moderate]; impulse-control disorders on dopamine agonists. Reasoning failure: reading low activity as low capacity, or nonadherence as unwillingness, when the motivational state is the problem [authoring judgment].

## 10. Observables and measurement
Apathy Evaluation Scale (18 items, self, informant or clinician versions) [S7, high]; effort-based choice tasks (willingness to exert effort for reward) [S5, moderate]; visual analogue scales of hunger and thirst; behavioural latency and response rate as vigour [S4, moderate]. Motivational state is inferred, never read directly [authoring judgment].

## 11. Temporal behaviour
Physiological drives cycle within hours (meals, fluid intake, sleep pressure) [authoring judgment]; AgRP-driven feeding begins within minutes of neuronal activation [S1, high]. Apathy after brain injury persists for months and is a state that may become a trait-like condition [S3, moderate].

## 12. Clinical reasoning use
Question: does this person want to act, and toward what, given their current needs? It separates "cannot" from "will not start" in rehabilitation and adherence, flags apathy as a treatable target after stroke or in dementia, and warns that drugs acting on dopamine can create or remove incentive. Ignoring it labels an apathetic patient as non-compliant or a hungry, thirsty or sleep-deprived one as uncooperative. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Methylphenidate 20 mg daily improved apathy compared with placebo over 6 months in people with Alzheimer disease (ADMET 2) [Evidence: RCT] [S8, moderate].
- The D2/D3 agonist piribedil reduced apathy compared with placebo in a small trial in patients with Parkinson disease after subthalamic stimulation [Evidence: RCT] [S9, moderate].
- Dopamine agonists are associated with impulse-control disorders in Parkinson disease, an example of drug-induced excessive incentive [Evidence: observational] [S10, moderate].

## 14. Non-biological realization
State-dependent reweighting of objectives (an energy-aware robot that values the charger more as its battery falls); homeostatic reinforcement learning, where reward is defined as reduction in drive distance from set-points [S11, moderate]; effort budgets that shrink with internal load. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Incentive value: r_eff(o, s_t) = w(n_t, o)·r(o), with need vector n_t. Homeostatic RL: drive D(H_t) = (Σ_i |h*_i − h_{i,t}|^n)^{1/m}; reward of an outcome = D(H_t) − D(H_{t+1}) [S11, moderate]. Vigour: optimal response latency τ* = √(C_v / R̄), where C_v is the vigour cost and R̄ the average reward rate [S4, moderate].

## 16. Parameters and ranges
- methylphenidate dose for apathy in Alzheimer disease (ADMET 2) | D_MPH_apathy | 20 | mg per day | [S8, moderate]
- Apathy Evaluation Scale range (18 items scored 1 to 4) | AES | 18 to 72 | score | [S7, high]
- average reward rate setting vigour | R̄ | form: reward per unit time | reward units per second | [S4, moderate]

## 17. Computational realization
A `MotivationalState` record: needs with levels and set-points, outcome weights, vigour index, time, source. RT08 (planner) reads outcome weights to rank options; RT11 (monitor) tracks drives and flags sustained low vigour; RT05 (semantic validator) keeps declared objectives (fixed by governance) separate from internal motivational weights (state-dependent), so a machine's internal need cannot silently rewrite its declared objective (A52). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: where adherence is a precondition for an expected response, a low motivational state is one reason P017 ReassessmentRequired may fire on nonresponse.

## 19. Executable check
Given an instance, verify bearer, time, at least one need with a level, and outcome weights. It refuses a motivational state with no need variable, refuses one whose weights are identical across all outcome classes (that is arousal, not motivation), and refuses to infer apathy from low activity when consciousness or cognition has not been assessed.

## 20. Falsifier
If manipulating a need (food deprivation, AgRP activation) left the incentive value of the related outcome and the vigour of seeking it unchanged, the class would have no instances [S1, high]. If outcome devaluation always took effect without re-exposure in the new state, the incentive-learning reading of field 8 would be wrong [S2, high].

## 21. Competency questions
- Which outcomes does this agent currently value, and how strongly, given its needs?
- Is reduced activity due to apathy (motivation), fatigue (cost) or reduced capacity?
- Could a drug acting on dopamine be changing incentive value or vigour?

## 22. Axiom bindings
- A02 State-time binding: motivational state fluctuates; every instance has a time.
- A38 Goal plurality: several needs compete and must be represented together.
- A52 Value plurality: internal need-weighted values are distinct from declared objectives and from others' values.

## 23. Source register
- S1: Aponte Y, Atasoy D and Sternson SM, 2011, AGRP neurons are sufficient to orchestrate feeding behavior rapidly and without training, Nature Neuroscience 14(3):351 to 355.
- S2: Balleine BW and Dickinson A, 1998, Goal-directed instrumental action: contingency and incentive learning and their cortical substrates, Neuropharmacology 37(4-5):407 to 419.
- S3: Marin RS, 1991, Apathy: a neuropsychiatric syndrome, Journal of Neuropsychiatry and Clinical Neurosciences 3(3):243 to 254.
- S4: Niv Y, Daw ND, Joel D and Dayan P, 2007, Tonic dopamine: opportunity costs and the control of response vigor, Psychopharmacology 191(3):507 to 520.
- S5: Salamone JD and Correa M, 2012, The mysterious motivational functions of mesolimbic dopamine, Neuron 76(3):470 to 485.
- S6: Berridge KC and Robinson TE, 1998, What is the role of dopamine in reward: hedonic impact, reward learning, or incentive salience?, Brain Research Reviews 28(3):309 to 369.
- S7: Marin RS, Biedrzycki RC and Firinciogullari S, 1991, Reliability and validity of the Apathy Evaluation Scale, Psychiatry Research 38(2):143 to 162.
- S8: Mintzer J et al., 2021, Effect of methylphenidate on apathy in patients with Alzheimer disease: the ADMET 2 randomized clinical trial, JAMA Neurology 78(11):1324 to 1332.
- S9: Thobois S et al., 2013, Parkinsonian apathy responds to dopaminergic stimulation of D2/D3 receptors with piribedil, Brain 136(5):1568 to 1577.
- S10: Weintraub D et al., 2010, Impulse control disorders in Parkinson disease: a cross-sectional study of 3090 patients, Archives of Neurology 67(5):589 to 595.
- S11: Keramati M and Gutkin B, 2014, Homeostatic reinforcement learning for integrating reward collection and physiological stability, eLife 3:e04811.

## 24. Known gaps and limitations
- Release finding: the definition gives a state agency ("assigns", "directing"); a state sets weights that processes use. Suggested wording: "Internal state, set by current needs, that determines the incentive value of classes of outcomes and thereby biases action selection and vigour."
- Boundary with Arousal state BCSO:0630 and Modulatory state BCSO:0634 (M22) needs a shared rule; the outcome-specificity test in field 3 is proposed.
- Wanted relation: "has disposition" or "sets weight on" to say that a state sets the weights a process uses; BCSOR:121 modulates was used.
- The ADMET 2 dose (10 mg twice daily) is graded moderate pending check against the paper.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
