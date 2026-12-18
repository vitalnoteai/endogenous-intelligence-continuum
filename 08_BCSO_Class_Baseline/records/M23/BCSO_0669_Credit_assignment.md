---
id: BCSO:0669
label: Credit assignment
module: M23
parent: BCSO:0014
constraints: A14, A15, A26
predicates: none
links:
  - BCSOR:026 BCSO:0677 | mediated by: credit is assigned by distributing a prediction or outcome error to its causes
  - BCSOR:001 BCSO:0672 | part of: credit assignment is the subprocess of learning that decides which components change
  - BCSOR:064 BCSO:0436 | maps to: failure attribution in a care process is the clinical-team counterpart of credit assignment (heuristic)
  - BCSOR:086 BCSO:0263 | crediting an outcome to a past action is a causal claim that rests on identification assumptions
  - BCSOR:044 BCSO:0813 | precedes: in a learning system an error must be localized before the claim or parameter responsible is revised
---
# BCSO:0669 Credit assignment

## 1. Identity
ID BCSO:0669, label Credit assignment, module M23 Cognition & Learning, parent BCSO:0014 Process. Tier 1, RC-3.0 draft addition.
Definition: "A process attributing an outcome or error to the specific parameters, units or past actions that caused it, so that learning updates the right components."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process that takes an outcome or error and produces a distribution of responsibility over components or past actions. Parent Process fits. It is causal inference performed inside a learner, usually approximately. [authoring judgment]

## 3. Scope and distinctions
An instance needs an outcome or error signal, a set of candidate contributors (weights, units, earlier actions, team steps), and an assignment rule that produces per-contributor updates. Backpropagation computing a gradient for every weight is one; a dopamine burst strengthening only the corticostriatal synapses tagged by recent activity is another; a morbidity and mortality review deciding which step in a missed-haemorrhage case should change is a third.
- Prediction error BCSO:0677: the signal being distributed; credit assignment is the distribution. Test: is there a rule that maps one error to many components?
- Learning BCSO:0672: the whole change; credit assignment is the part that decides where the change goes.
- Failure attribution BCSO:0436: an assessment assigning an unmet clinical response to implementation, exposure, target or mechanism causes; the explicit, documented, team-level counterpart (mapped, not identical).
- Causal effect estimate BCSO:0262: a formal estimate under a declared estimand; credit assignment usually lacks one, which is why it can be wrong (A14).
- Wanted Tier 2 neighbours: Plasticity rule BCSO:0702, Error-driven learning BCSO:0686, Reinforcement signal BCSO:0705 (field 24).

## 4. Necessary conditions
- An outcome or error to be attributed. Without it there is nothing to assign.
- More than one candidate contributor. With one, assignment is trivial.
- A rule that yields different updates for different contributors. Without it every component changes equally and learning is unstructured.
- Retained information about which contributors were active (activations, eligibility traces, an action log). Without it, distal credit cannot be assigned (A26).

## 5. Required attributes
- `outcome_ref` or `error_ref`, with time of outcome.
- `contributors[]` with their activity record or log and time of activity.
- `assignment_rule` (gradient, eligibility trace, advantage, structured review) and its assumptions.
- `delay` between contributor activity and outcome; `scale` (synapse, unit, action, team step).

## 6. Connections
- is_a BCSO:0014 Process.
- mediated by (BCSOR:026) BCSO:0677 Prediction error: the error that is distributed.
- part of (BCSOR:001) BCSO:0672 Learning: the allocation step inside learning.
- maps to (BCSOR:064) BCSO:0436 Failure attribution: the clinical review counterpart; mapping kind heuristic.
- depends on assumption (BCSOR:086) BCSO:0263 Identification assumption: crediting an action is a causal claim and needs one.
- precedes (BCSOR:044) BCSO:0813 Knowledge update: localization before revision.

## 7. Domain profile bindings
Not warranted: credit assignment is a computational process with no clinical terminology code and no agreed measurement standard.

## 8. Physiological exemplar
Biology must bridge a gap of about a second between synaptic activity and a reward signal: dopamine promoted spine enlargement in striatal neurons only when it arrived within roughly 0.3 to 2 s after glutamatergic and postsynaptic activity [S6, moderate], consistent with a synaptic eligibility trace read out by a neuromodulatory third factor [S5, moderate] [S7, moderate]. Clinical exemplar: a patient with a splenic injury is discharged with "normal" blood pressure and returns in shock six hours later. The team must assign credit across components (triage, interpretation of a heart rate of 110, the decision not to image, the discharge handoff) and across time; the outcome is known, the responsible step is not. [authoring judgment]

## 9. Failure and pathophysiology
Temporal failure: credit given to the most recent rather than the causal action (the distal reward problem) [S7, moderate]. Structural failure: credit given to the wrong component, as when a whole network is updated for a local error. Clinical reasoning failures: hindsight bias, where knowing the outcome inflates the judged foreseeability of it [S8, high], and outcome bias, where the same care is rated less appropriate when the outcome was bad [S9, high]. Both mis-assign credit in morbidity reviews. [authoring judgment]

## 10. Observables and measurement
In artificial networks: per-parameter gradients and their norms. In reinforcement learning: advantage estimates and their variance [S3, high]. In synapses: plasticity that depends on the timing of activity relative to a later modulatory signal [S6, moderate]. In clinical review: the documented attribution and its agreement between independent reviewers; low agreement signals unreliable credit assignment. [authoring judgment]

## 11. Temporal behaviour
The core difficulty is delay. Eligibility traces decay over milliseconds to seconds in synapses [S5, moderate]; behavioural time-scale plasticity in hippocampal CA1 spans several seconds [S10, moderate]; in reinforcement learning the effective horizon is set by the discount γ and trace decay λ [S3, high]. Clinical outcomes may arrive hours to months after the decision, beyond any trace, so explicit records are needed. [authoring judgment]

## 12. Clinical reasoning use
Question: which step should change after an adverse outcome? Ignoring it gives either no learning (outcome blamed on chance) or wrong learning (the last person to touch the case, or the most visible decision, is blamed). Hindsight and outcome bias are documented sources of wrong credit [S8, high] [S9, high]. A review that separates "not attended", "attended but misread" and "read correctly but wrong decision" is doing structural credit assignment. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no drug or clinical intervention targets credit assignment as such; interventions act on learning or on the reinforcement signal.

## 14. Non-biological realization
Backpropagation of error gradients through a deep network [S2, high]; eligibility traces and advantage estimation in reinforcement learning [S3, high]; root-cause analysis in incident review. Whether cortex implements anything like backpropagation is contested: weight transport and separate error pathways are biologically problematic, and approximations are proposed [S4, moderate]. Mapping kind: heuristic; TM0. [authoring judgment]

## 15. Mathematical representation
Structural credit (backpropagation): for loss L, weight w_ij from unit i to unit j, ∂L/∂w_ij = δ_j·x_i with δ_j = f′(h_j)·Σ_k w_jk·δ_k [S2, high]. Temporal credit (TD(λ)): δ_t = r_{t+1} + γV(s_{t+1}) − V(s_t); e_t = γλ·e_{t−1} + ∇_θV(s_t); θ ← θ + α·δ_t·e_t [S3, high]. Advantage: A(s,a) = Q(s,a) − V(s) [S3, high]. Three-factor synaptic rule: τ_e·de_ij/dt = −e_ij + H(pre_i, post_j); dw_ij/dt = η·M(t)·e_ij(t), where M is a neuromodulatory signal [S5, moderate]. The problem itself was named by Minsky [S1, high].

## 16. Parameters and ranges
- dopamine effective window after activity for spine enlargement | T_DA | about 0.3 to 2 | s | [S6, moderate]
- behavioural time-scale plasticity window in CA1 | T_BTSP | several (order of seconds) | s | [S10, moderate]
- trace-decay parameter in TD(λ) | λ | 0 to 1 | dimensionless | [S3, high]
- discount factor | γ | 0 to 1 (often 0.9 to 0.99 in practice) | dimensionless | [S3, high]

## 17. Computational realization
A `CreditAssignment` record: outcome reference, contributor list with activity log, rule, assumptions, resulting per-contributor responsibility. RT12 (provenance and replay) supplies the action and evidence log without which distal credit cannot be assigned (A26). RT07 (reasoning engine) computes the attribution and marks it as a causal claim with its assumptions (A14). RT05 (semantic validator) refuses an attribution made from temporal order alone (A15). The output feeds the Knowledge update BCSO:0813 process. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P017 ReassessmentRequired reopens the differential after nonresponse, and the reassessment's first job is to assign the nonresponse to implementation, exposure, target or mechanism, a credit-assignment step.

## 19. Executable check
Given an instance, verify an outcome, at least two contributors with activity records, a rule and its declared assumptions. It refuses an attribution with no activity record for the credited contributor, refuses one whose only support is that the contributor acted last (A15), and returns UNKNOWN when the action log has gaps over the delay interval.

## 20. Falsifier
If blocking the eligibility mechanism (for example, delivering dopamine outside the 0.3 to 2 s window) left reward-driven synaptic change unaffected, the claim that biological credit assignment depends on a decaying trace read by a delayed signal would be wrong.

## 21. Competency questions
- Which component or earlier action is credited with this outcome, under what rule and assumptions?
- How long was the delay between action and outcome, and was the record retained across it?
- Is the attribution distinguishable from "acted last"?

## 22. Axiom bindings
- A14 Causal-claim burden: crediting a contributor is a causal claim and needs its model or assumptions.
- A15 Association non-equivalence: temporal adjacency to the outcome does not establish credit.
- A26 Audit reconstructability: distal credit needs a reconstructable record of actions and actors.

## 23. Source register
- S1: Minsky M, 1961, Steps toward artificial intelligence, Proceedings of the IRE 49(1):8 to 30.
- S2: Rumelhart DE, Hinton GE and Williams RJ, 1986, Learning representations by back-propagating errors, Nature 323(6088):533 to 536.
- S3: Sutton RS and Barto AG, 2018, Reinforcement Learning: An Introduction, 2nd edition, MIT Press (author-hosted free edition); chapters on TD learning and eligibility traces.
- S4: Lillicrap TP, Santoro A, Marris L, Akerman CJ and Hinton G, 2020, Backpropagation and the brain, Nature Reviews Neuroscience 21(6):335 to 346.
- S5: Gerstner W, Lehmann M, Liakoni V, Corneil D and Brea J, 2018, Eligibility traces and plasticity on behavioral time scales: experimental support of neoHebbian three-factor learning rules, Frontiers in Neural Circuits 12:53.
- S6: Yagishita S et al., 2014, A critical time window for dopamine actions on the structural plasticity of dendritic spines, Science 345(6204):1616 to 1620.
- S7: Izhikevich EM, 2007, Solving the distal reward problem through linkage of STDP and dopamine signaling, Cerebral Cortex 17(10):2443 to 2452.
- S8: Fischhoff B, 1975, Hindsight is not equal to foresight: the effect of outcome knowledge on judgment under uncertainty, Journal of Experimental Psychology: Human Perception and Performance 1(3):288 to 299.
- S9: Caplan RA, Posner KL and Cheney FW, 1991, Effect of outcome on physician judgments of appropriateness of care, JAMA 265(15):1957 to 1960.
- S10: Bittner KC, Milstein AD, Grienberger C, Romani S and Magee JC, 2017, Behavioral time scale synaptic plasticity underlies CA1 place fields, Science 357(6355):1033 to 1036.

## 24. Known gaps and limitations
- Wanted links (Tier 2): BCSOR:026 BCSO:0705 Reinforcement signal, BCSOR:059 BCSO:0702 Plasticity rule (the rule that implements assignment), BCSOR:001 BCSO:0686 Error-driven learning, Tier 2.
- The definition says "that caused it"; actual learners assign credit to what correlates with the outcome under their rule, which may not be causal. The record treats correct causal attribution as the ideal and the class as the attempt.
- No relation for "assigns credit to"; mediated by (BCSOR:026) and depends on assumption (BCSOR:086) are approximations. The BCSOR:001 part-of link treats a process as part of a process, which the relation's Entity domain stretches.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
