---
id: BCSO:0294
label: Strategic adaptation
module: M19
parent: BCSO:0014
constraints: A03, A05, A39, A58
predicates: P017
links:
  - BCSOR:020 BCSO:0295 | responds to: an adversary changes technique after a defense or detector is deployed
  - BCSOR:020 BCSO:0179 | responds to: agents change behaviour in response to a rule, target or incentive policy
  - BCSOR:025 BCSO:0293 | contributes to: strategic adaptation produces new adversarial perturbations
  - BCSOR:025 BCSO:0108 | contributes to: gaming biases the indicator the rule rewards
---
# BCSO:0294 Strategic adaptation

## 1. Identity
ID BCSO:0294, label Strategic adaptation, module M19 Safety, Security & Adversarial Systems, RC-3.0 parent Process (BCSO:0014).
RC-3.0 definition: "Behavioral or policy change by an agent in response to a model, rule, intervention, incentive, or detection mechanism."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: a temporally extended change in an agent's behaviour or policy, conditioned on what the agent knows or infers about the system's model, rules or detectors. Parent Process BCSO:0014 fits and carries no claim about fit, which is what the class needs: the change is made by another agent and often degrades the focal system. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the model, rule, intervention, incentive or detector it responds to, and the change in behaviour or policy. Hospitals changing how they record emergency department waits after a four-hour target was attached to sanctions, and an attacker changing malware signatures after a detector update, are instances.
- Adaptation BCSO:0064: a sibling under Process, not the parent. Adaptation requires improved fit of the focal system, and physiological adaptation (for example plasma volume expansion with training) involves no response to a model or rule. A strategic adaptation that happens to improve the focal system's fit as well may be both, but it is not an adaptation in virtue of being strategic.
- Maladaptation BCSO:0075: an adaptation that worsens fit for the adapting system; strategic adaptation usually improves the agent's fit and worsens the system's (the M05 record notes the senses are unrelated).
- Threat actor BCSO:0291: the agent; not every strategically adapting agent is adversarial in intent.
- Adversarial perturbation BCSO:0293: one constructed input; strategic adaptation is the change in policy that generates successive perturbations.
- Antimicrobial resistance and immune escape: selection on populations, not an agent responding to a model or rule. They are not instances under this definition, though they show the same arms-race pattern.
- Semantic drift BCSO:0215: change in meaning of a construct; gaming is one cause of an indicator's meaning drifting.

## 4. Necessary conditions
- An agent (BCSO:0172).
- A model, rule, intervention, incentive or detector to which the agent is exposed or which it can infer.
- A change in the agent's behaviour or policy that depends on it. Remove the dependence (the agent would have changed anyway) and the change is not strategic.

## 5. Required attributes
- `agent_ref`, `stimulus_ref` (model, rule, intervention, incentive, detector), `behaviour_before`, `behaviour_after`, `onset`, `adversarial` flag, `affected_indicators[]`, `evidence` of dependence, `time`.

## 6. Connections
- is_a Process BCSO:0014 (RC-3.0 parent, M01): a temporally extended occurrence capable of changing state, with no claim that fit improves.
- responds to (BCSOR:020) BCSO:0295 Defense mechanism: attackers shift technique after detection rules change.
- responds to (BCSOR:020) BCSO:0179 Policy: organizations change practice and recording in response to a performance target.
- contributes to (BCSOR:025) BCSO:0293 Adversarial perturbation: each adaptation yields new constructed inputs.
- contributes to (BCSOR:025) BCSO:0108 Bias: once an indicator is rewarded, gaming biases it away from the quantity it was meant to track.
- Incoming: Threat actor BCSO:0291 participates in it.

## 7. Domain profile bindings
Not warranted: strategic adaptation spans economics, security and machine learning, and no agreed external code matches the class.

## 8. Physiological exemplar
No physiological process responds strategically to a model or rule, so the honest instance is clinical-administrative. Bevan and Hood documented gaming in the English NHS under targets with sanctions, including emergency department responses to the four-hour waiting target such as holding patients in ambulances so that the clock did not start; such behaviour improved the reported indicator without the improvement it was meant to show [S1, moderate]. The operational standard stood at 98 percent of patients within four hours until 2010, when it was reduced to 95 percent [S2, high].

## 9. Failure and pathophysiology
Goodhart's law: when a measure becomes a target, strategic adaptation decouples it from what it measured [S3, moderate]. In machine learning, strategic classification shows that a classifier trained on past behaviour loses accuracy once people adapt to it, and performative prediction formalizes models that change the distribution they predict [S4, moderate] [S5, moderate]. The reasoning failure is to read the indicator's improvement as the system's improvement (A03, A05). [authoring judgment]

## 10. Observables and measurement
Strategic adaptation is inferred from discontinuities around rule thresholds (bunching just under a cut-off), divergence between the rewarded indicator and an unrewarded audit measure, and changes in attack signatures after detector updates [S1, moderate] [authoring judgment].

## 11. Temporal behaviour
Begins when the agent learns of the rule or detector and continues as long as incentives persist; in adversarial settings it cycles with each defender update. [authoring judgment]

## 12. Clinical reasoning use
Question for a service evaluating a target or an early-warning score: will the people or systems being measured change behaviour so the metric improves without patients benefiting? The error from ignoring the class is to celebrate a met target while harm moves elsewhere (for example into ambulance queues). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no pharmacological intervention acts on an agent's strategic policy; the relevant measures (audit, indicator rotation, robust classifiers) are governance and engineering controls.

## 14. Non-biological realization
Search-engine optimization gaming a ranking algorithm; a reinforcement-learning agent finding a reward loophole [S6, moderate]. Mapping kind: control; TM0.

## 15. Mathematical representation
Agent best response: given the system's rule or model g, the agent chooses x' = argmax over x' of [U(g(x')) − c(x, x')], with c the cost of changing from x to x' [S4, moderate]. Performative stability: a model θ is stable if θ = argmin over θ' of E_{z∼D(θ)} L(z, θ'), where D(θ) is the data distribution induced by deploying θ [S5, moderate].

## 16. Parameters and ranges
- English emergency department four-hour standard, before the 2010 revision | target_4h_initial | 98 | percent of attendances | [S2, high]
- English emergency department four-hour standard, revised | target_4h_revised | 95 | percent of attendances | [S2, high]

## 17. Computational realization
A `StrategicAdaptation` record attached to an agent and the rule, model or detector it responds to. RT11 (monitor) watches rewarded indicators against unrewarded audit measures and raises a reassessment obligation when they diverge (P017). RT05 (semantic validator) refuses to treat a model deployed among adaptive agents as validated on pre-deployment data alone (A39, A58). [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired: divergence between a rewarded indicator and an independent measure, or a detector's falling yield after deployment, is material new evidence that reopens the maintained assessment [S7, high]. No release predicate names this class. [authoring judgment]

## 19. Executable check
`strategic_adaptation(agent, stimulus, series)` refuses to assert adaptation without a stimulus and a before-after behaviour series, refuses to attribute a change to the stimulus when no comparison (threshold discontinuity, audit measure or control group) exists, and refuses to classify population selection (for example antimicrobial resistance) as strategic.

## 20. Falsifier
If removing or changing the rule, incentive or detector left the agent's behaviour unchanged, the claimed adaptation was not strategic.

## 21. Competency questions
- Did the agent's behaviour change because of the rule, model or detector?
- Which indicators has the adaptation biased?
- Does the deployed model still predict well once agents respond to it?

## 22. Axiom bindings
- A03 Observation-state separation: a gamed indicator no longer reflects the state.
- A05 Action is not success: meeting a target is not the same as achieving the outcome it stood for.
- A39 Model-error allowance: deployed models include representation of agents' responses to them.
- A58 Adversarial distinction: adaptive behaviour is modeled separately from random disturbance.

## 23. Source register
- S1: Bevan G and Hood C, 2006, What's measured is what matters: targets and gaming in the English public health care system, Public Administration 84(3):517 to 538.
- S2: Department of Health (Flory D, Deputy NHS Chief Executive), 2010, The Quarter: Quarter 4 2009/10, Gateway reference 14939; states that the four-hour A&E threshold was changed from 98 percent to 95 percent and that the Revision to the NHS Operating Framework for 2010/11 was published on 21 June 2010; page not verified; verified 2026-12-18.
- S3: Manheim D and Garrabrant S, 2018, Categorizing variants of Goodhart's law, arXiv:1803.04585.
- S4: Hardt M, Megiddo N, Papadimitriou C and Wootters M, 2016, Strategic classification, Proceedings of the 2016 ACM Conference on Innovations in Theoretical Computer Science.
- S5: Perdomo JC, Zrnic T, Mendler-Dünner C and Hardt M, 2020, Performative prediction, Proceedings of the 37th International Conference on Machine Learning.
- S6: Amodei D et al., 2016, Concrete problems in AI safety, arXiv:1606.06565.
- S7: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P017.

## 24. Known gaps and limitations
RC-3.0 C023 reparented Strategic adaptation from Adaptation BCSO:0064 to Process BCSO:0014, which fixes the finding that it inherited a requirement of improved fit it does not meet. The cost of the move is that the class now sits directly under Process with no intermediate "agent behaviour change" node, so what it shares with Adaptation (a change in an agent's or system's future response, driven by what it registers) is no longer expressed in the hierarchy. Source check 2026-12-18: S2 re-identified as the Department of Health's The Quarter, Q4 2009/10, which states the 98 to 95 percent change; the 98 percent figure is re-cited to S2 because Bevan and Hood (S1) do not state it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
