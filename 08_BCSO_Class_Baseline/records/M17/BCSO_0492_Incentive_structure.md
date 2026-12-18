---
id: BCSO:0492
label: Incentive structure
module: M17
parent: BCSO:0179
constraints: A38, A51, A58
predicates: none
links:
  - BCSOR:103 BCSO:0172 | is about: the agent whose actions or outcomes are rewarded or penalized
  - BCSOR:053 BCSO:0174 | authorized by: the party imposing the incentive (payer, regulator, system designer)
  - BCSOR:088 BCSO:0266 | has objective: the behaviour or outcome the imposing party wants to shape
  - BCSOR:025 BCSO:0294 | contributes to strategic adaptation, including gaming of the measured indicators
  - BCSOR:098 BCSO:0288 | has hazard: rewarding a proxy can shift effort away from unmeasured goals
---
# BCSO:0492 Incentive structure

## 1. Identity
ID BCSO:0492, label Incentive structure, module M17 Decision, Objective & Value Semantics, release parent BCSO:0179 Policy, tier 2.
Release definition (RC-3.0 draft): "A declared mapping from an agent's actions or outcomes to rewards or penalties, imposed by another party to shape behaviour."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity of policy kind: a rule set that maps measured actions or outcomes to consequences for an agent. Parent Policy fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the imposing party, the target agent, the measured indicators, the mapping to rewards or penalties, and the intended objective. A pay-for-performance scheme for primary care quality indicators is one.
- Policy BCSO:0179: any governing rule. Test: an incentive structure attaches rewards or penalties rather than permissions or prohibitions.
- Utility BCSO:0267: the agent's own valuation. Test: an incentive is imposed from outside; the agent's utility may or may not internalize it.
- Coverage rule BCSO:0200 and Payment outcome BCSO:0203: specific administrative rules and their results. Test: an incentive structure is designed to shape behaviour, not only to adjudicate payment.
- Reinforcement signal BCSO:0705: an evaluative signal inside a learner. Test: the incentive structure is the designer's mapping that generates it.

## 4. Necessary conditions
- An imposing party distinct from the target agent.
- Measured actions or outcomes of the agent.
- A declared mapping from measures to rewards or penalties.
- An intent to shape behaviour.

## 5. Required attributes
- `imposer_ref`, `agent_ref`, `indicators[]` with definitions, `mapping` (thresholds, rates, caps), `objective_ref`, `exceptions` (exclusion rules), `period`, `version`.

## 6. Connections
- is_a BCSO:0179 Policy (release parent).
- is about (BCSOR:103) BCSO:0172 Agent.
- authorized by (BCSOR:053) BCSO:0174 Authority.
- has objective (BCSOR:088) BCSO:0266 Objective.
- contributes to (BCSOR:025) BCSO:0294 Strategic adaptation.
- has hazard (BCSOR:098) BCSO:0288 Hazard.

## 7. Domain profile bindings
Not warranted: incentive schemes are local administrative constructs with no shared terminology code; scheme-specific indicator sets belong in an administrative profile.

## 8. Physiological exemplar
Not a physiological entity. Clinical case: the UK Quality and Outcomes Framework (2004) linked a substantial part of general practice income to performance on clinical indicators [S2, high]. Practices could exclude patients by "exception reporting", and high exception rates for some indicators raised concern about gaming [S3, high].

## 9. Failure and pathophysiology
When an agent has several tasks and only some are measured, rewarding the measured ones shifts effort away from the others [S1, high]. Agents adapt strategically to the measure (Goodhart's law in practice). Reasoning failure: reading improved indicator scores as improved care without checking unmeasured outcomes (A58) [authoring judgment].

## 10. Observables and measurement
Indicator achievement, exception or exclusion rates, unmeasured comparison outcomes, distribution of rewards across agents [S3, high].

## 11. Temporal behaviour
Agents learn the structure over cycles: early gains can plateau, and gaming grows as agents learn the rules. Effects can persist or reverse when incentives are withdrawn [authoring judgment].

## 12. Clinical reasoning use
Question: what does the payment or reward structure push agents to do, and what does it neglect? It explains care patterns that differ from clinical need. Ignoring it attributes incentive-driven behaviour to clinical judgment. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: incentive structures are organizational interventions evaluated by health services research, not pharmacological or clinical interventions acting on a patient mechanism.

## 14. Non-biological realization
A reward function used to train an agent: optimizing a misspecified reward produces reward hacking, where the agent maximizes the measured signal while failing the designer's intent [S4, moderate]. Mapping kind: functional; TM1 for reward design in RL, which matches the principal-agent structure closely [authoring judgment].

## 15. Mathematical representation
Principal chooses mapping w(m) from measures m = M(e) + ε of the agent's effort vector e. Agent chooses e* = argmax_e E[w(M(e) + ε)] − c(e). If M measures only some components of e, then e* shifts toward the measured ones, and the principal's true objective B(e) can fall even as E[m] rises [S1, high].

## 16. Parameters and ranges
- share of reward tied to measured indicators | w_share | 0 to 1 | fraction of total reward | [authoring judgment]

## 17. Computational realization
An `IncentiveStructure` policy object with indicators, mapping, objective and version. RT05 (semantic validator) refuses an incentive whose indicators have no link to the stated objective; RT11 (monitor) tracks unmeasured outcomes and exclusion rates alongside rewarded indicators; RT12 (provenance and replay) records the version in force for each decision. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Incentive structure in its source basis; incentives shape agents' choices outside the runtime's state predicates.

## 19. Executable check
`check_incentive(i)` refuses an incentive structure with no declared objective, no indicator definitions or no imposing authority, and refuses one with no monitoring of unmeasured outcomes.

## 20. Falsifier
If agents' behaviour did not change when the incentive mapping changed, with other conditions fixed, the structure would not be shaping behaviour as the class assumes.

## 21. Competency questions
- What behaviour does this structure reward, and what goes unmeasured?
- Who imposed it, and with what objective?
- Is there evidence of gaming or effort shifting?

## 22. Axiom bindings
- A38 Goal plurality: the agent's goals and the imposing party's goals can conflict.
- A51 Decision objective explicitness: the incentive's intended objective must be explicit.
- A58 Adversarial distinction: agents' strategic response to incentives is modelled apart from random variation.

## 23. Source register
- S1: Holmström B and Milgrom P, 1991, Multitask principal-agent analyses: incentive contracts, asset ownership, and job design, Journal of Law, Economics, and Organization 7(special issue):24 to 52.
- S2: Roland M, 2004, Linking physicians' pay to the quality of care: a major experiment in the United Kingdom, New England Journal of Medicine 351(14):1448 to 1454.
- S3: Doran T, Fullwood C, Gravelle H et al., 2006, Pay-for-performance programs in family practices in the United Kingdom, New England Journal of Medicine 355(4):375 to 384.
- S4: Amodei D, Olah C, Steinhardt J et al., 2016, Concrete problems in AI safety, arXiv:1606.06565.

## 24. Known gaps and limitations
Release finding: the definition requires "another party", which excludes self-imposed commitment devices; that is reasonable but should be explicit. No relation links an incentive to the indicator it rewards (a "rewards" relation is wished for), so indicators live in attributes. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
