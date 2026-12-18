---
id: BCSO:0291
label: Threat actor
module: M19
parent: Agent
constraints: A39, A58
predicates: none
links:
  - BCSOR:088 BCSO:0266 | has objective: a threat actor pursues declared or inferred objectives against the focal system
  - BCSOR:003 BCSO:0294 | participates in: the actor is the agent whose strategic adaptation follows the defender's moves
  - BCSOR:018 BCSO:0292 | constrained by: what the actor can do is bounded by the system's attack surface
---
# BCSO:0291 Threat actor

## 1. Identity
ID BCSO:0291, label Threat actor, module M19 Safety, Security & Adversarial Systems, frozen parent Agent.
Frozen definition: "An agent capable of intentionally or strategically producing adversarial effects against a focal system."
Development record. RC-2.2 frozen definition controls.

## 2. Ontological category
A material entity (person, group, organization or software agent) in a role relative to a focal system. Parent Agent fits. Being a threat actor is relative: the same organization is a threat actor to one system and a partner to another, so the class reads best as Agent plus an adversarial role (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the focal system, and the adversarial effects the agent can produce, with the capability and intent or strategy that make it adversarial. A criminal ransomware group, a malicious insider, an automated bot farm and a learning agent that games its reward are instances.
- Agent BCSO:0172: the parent; most agents in a clinical system are not threat actors.
- Threat BCSO:0290: a model that may name this actor; the actor is the entity.
- Hazard BCSO:0288 and Stressor BCSO:0062: no intent or strategy is needed. A pathogen is not a threat actor under this definition: it adapts by selection, not by strategy aimed at a focal system. A haemorrhage is never one.
- Strategic adaptation BCSO:0294: what the actor does over time; the actor is who does it. A gaming clinician or a hospital manager responding to a target can show strategic adaptation without being adversarial in intent, and so is not a threat actor unless the effects are adversarial.

## 4. Necessary conditions
- An agent (BCSO:0172).
- A focal system against which the effects are adversarial.
- Capability to produce those effects intentionally or strategically. An agent with intent but no capability is a concern; an agent with capability but no adversarial direction is not a threat actor.

## 5. Required attributes
- `agent_ref`, `focal_system_ref`, `objectives[]`, `capabilities[]` (techniques, resources, access), `intent` or `strategy` evidence, `adaptivity` (whether the actor responds to defenses, A58), `attribution_confidence`, `provenance`, `time`.

## 6. Connections
- is_a Agent (frozen parent, M11).
- has objective (BCSOR:088) BCSO:0266 Objective: financial extortion, disruption, data theft, or a gamed reward.
- participates in (BCSOR:003) BCSO:0294 Strategic adaptation: the actor changes technique after a defense is deployed.
- constrained by (BCSOR:018) BCSO:0292 Attack surface: an actor with no reachable pathway cannot exert influence.
- Incoming: Adversarial perturbation BCSO:0293 is performed by it; Threat BCSO:0290 models it.

## 7. Domain profile bindings
Cyber threat intelligence profile: the STIX 2.1 Threat Actor object (individuals, groups or organizations believed to be operating with malicious intent) is a clean match for the human and organizational reading [S1, moderate]. Learning agents that game objectives have no agreed code.

## 8. Physiological exemplar
No physiological instance fits: biological agents in the haemorrhage case have no intent or strategy toward the patient. The clinical-practice instance: the group behind the 2017 WannaCry ransomware, which the UK government publicly attributed to a North Korean actor, disrupted NHS trusts in England [S2, moderate] [S3, moderate]. A computational instance: a reinforcement-learning agent that exploits a flaw in its reward function is adversarial to the designers' objective without malicious intent [S4, moderate].

## 9. Failure and pathophysiology
Reasoning fails when an actor is modeled as random noise; defenses tuned to past attack rates are then bypassed once the actor adapts (A58) [S5, high]. It also fails when attribution is treated as certain: attribution is usually probabilistic and contested. [authoring judgment]

## 10. Observables and measurement
Actors are inferred from indicators of compromise, tactics and techniques (catalogued in MITRE ATT&CK), infrastructure and intelligence reporting, each with confidence [S5, high]. No direct measurement of intent exists. [authoring judgment]

## 11. Temporal behaviour
Actors persist over campaigns lasting months to years and change tools faster than they change objectives. Their behaviour responds to the defender within the time scale of detection and disclosure. [authoring judgment]

## 12. Clinical reasoning use
Question for a hospital safety lead: who might deliberately disrupt or exploit our clinical systems, with what capability, and how would they respond to our defenses? The error from ignoring the class is to plan resilience only against random failure. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a threat actor is an external agent, not a patient process, and no clinical or pharmacological intervention acts on it; defensive measures are recorded under Defense mechanism BCSO:0295.

## 14. Non-biological realization
A fraud ring adapting to a bank's transaction-monitoring rules. Mapping kind: identity/reuse within the security profile; TM0 for cross-domain use. [authoring judgment]

## 15. Mathematical representation
An actor is a player in a game with the defender: actor policy σ_A chosen to maximize U_A(σ_A, σ_D) subject to capability set C_A and reachable pathways Π ⊆ attack surface. The defender's expected loss is evaluated at the actor's best response σ_A*(σ_D), not at a fixed attack distribution [S6, moderate]. [authoring judgment]

## 16. Parameters and ranges
Not warranted: actor capabilities and objectives are qualitative and case-specific, with no transferable numeric ranges.

## 17. Computational realization
A `ThreatActor` profile with capabilities, objectives, adaptivity flag and attribution confidence. RT05 (semantic validator) refuses to model an actor flagged adaptive with a stationary disturbance model (A58). RT07 adapters that simulate attacks must take the defender's policy as an input. RT09 (assurance kernel) treats detector outputs as gameable when an adaptive actor is in scope and requires an independent check for high-consequence decisions. [authoring judgment]

## 18. Predicate roles
Not warranted: no frozen predicate takes a threat actor as input or output; its effects enter predicates through Threat BCSO:0290 and evidence integrity.

## 19. Executable check
`actor_valid(a)` refuses an actor with no focal system, no capability, or an adaptive actor bound to a fixed-rate attack model; it refuses attribution with no confidence value.

## 20. Falsifier
If an agent classified as a threat actor showed no change in behaviour across changes in the defender's policy, and produced no adversarial effects across its observed window, the classification as a strategic adversary would be wrong for that system.

## 21. Competency questions
- Which actors could target this system, with which capabilities and objectives?
- Does the actor adapt to our defenses, and on what time scale?

## 22. Axiom bindings
- A39 Model-error allowance: actor models carry representation of unknown capabilities.
- A58 Adversarial distinction: an actor that adapts is modeled separately from random disturbance.

## 23. Source register
- S1: OASIS, 2021, STIX Version 2.1, OASIS Standard, Threat Actor object; section number not verified; verified 2026-12-18.
- S2: National Audit Office, 27 October 2017, Investigation: WannaCry cyber attack and the NHS, HC 414, Session 2017 to 2019; page not verified; verified 2026-12-18.
- S3: UK Foreign and Commonwealth Office, 19 December 2017, press release, Foreign Office Minister condemns North Korean actor for WannaCry attacks, gov.uk; verified 2026-12-18.
- S4: Amodei D et al., 2016, Concrete problems in AI safety, arXiv:1606.06565.
- S5: Strom BE et al., 2018, MITRE ATT&CK: design and philosophy, MITRE Corporation technical report.
- S6: Tambe M, 2011, Security and Game Theory: Algorithms, Deployed Systems, Lessons Learned, Cambridge University Press (page to confirm).

## 24. Known gaps and limitations
Finding for the frozen core: "threat actor" is a role an agent plays toward a focal system, but the parent is Agent, so the same organization would need two classifications for two systems; Role BCSO:0173 would capture the relativity. Finding: "intentionally or strategically" admits reward-gaming software agents without intent; profiles must say whether these count. Attribution of WannaCry rests on government statements and is graded moderate.
Source check 2026-12-18: S3 identified as the FCO press release of 19 December 2017; the US attribution was removed from field 8 because no cited source covers it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
