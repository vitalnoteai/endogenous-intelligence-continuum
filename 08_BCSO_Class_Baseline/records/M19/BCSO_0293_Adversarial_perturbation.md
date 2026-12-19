---
id: BCSO:0293
label: Adversarial perturbation
module: M19
parent: Perturbation
constraints: A03, A29, A39, A58
predicates: P016
links:
  - BCSOR:054 BCSO:0291 | performed by: an adversarial perturbation is constructed by a threat actor
  - BCSOR:026 BCSO:0292 | mediated by: the perturbation enters through a member of the attack surface
  - BCSOR:025 BCSO:0297 | contributes to: a successful adversarial perturbation contributes to an incident
---
# BCSO:0293 Adversarial perturbation

## 1. Identity
ID BCSO:0293, label Adversarial perturbation, module M19 Safety, Security & Adversarial Systems, RC-3.0 parent Perturbation.
RC-3.0 definition: "A perturbation intentionally or strategically constructed to alter, evade, exploit, degrade, or redirect system behavior."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: a change in input, structure, parameter or state, as for any perturbation, whose form is chosen by an agent with knowledge of the system. Parent Perturbation fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the perturbation, the actor or optimization that constructed it, the system it targets, the entry route and the intended effect (alter, evade, exploit, degrade, redirect). An image of a skin lesion with a small, visually imperceptible pixel change that flips a classifier from benign to malignant is one; a phishing email crafted for a named clinician is another.
- Perturbation BCSO:0061: the parent. Haemorrhage, sepsis and power cuts are perturbations without construction, and so are not adversarial (the M05 record says the same).
- Stressor BCSO:0062: defined by its demand on regulation; an adversarial perturbation can impose little demand and still redirect behaviour.
- Threat BCSO:0290: the modeled possibility; this class is the realized or attempted process.
- Strategic adaptation BCSO:0294: a change in the agent's policy over time; this class is one constructed input or change. Adaptation produces new perturbations.
- Distribution shift: a non-constructed change in inputs (new scanner, new population) degrades models too but is not adversarial; it belongs to Perturbation BCSO:0061.

## 4. Necessary conditions
- A perturbation (BCSO:0061).
- Construction: the form was chosen by an agent or optimization aimed at the target system's behaviour. Remove the construction and the same change is ordinary perturbation.
- A target behaviour to be altered, evaded, exploited, degraded or redirected.

## 5. Required attributes
- `target_system_ref`, `actor_ref` or `generator` (algorithm), `entry_route_ref`, `intended_effect`, `knowledge_model` (white-box, black-box), `magnitude` with norm and budget, `observed_effect`, `time`.

## 6. Connections
- is_a Perturbation (release parent, M05).
- performed by (BCSOR:054) BCSO:0291 Threat actor: a person, group or automated agent constructs it.
- mediated by (BCSOR:026) BCSO:0292 Attack surface: the classifier's image input, a clinician's inbox, an unpatched network service.
- contributes to (BCSOR:025) BCSO:0297 Incident: a misclassification acted on, or an encrypted EHR, is an incident.
- Incoming: Defense mechanism BCSO:0295 responds to it; Strategic adaptation BCSO:0294 contributes to it.

## 7. Domain profile bindings
Not warranted: adversarial perturbations are catalogued as techniques in security taxonomies, but no agreed code matches the class itself.

## 8. Physiological exemplar
No physiological perturbation in the haemorrhage case is constructed by an agent, so the class has no honest physiological instance. The clinical-computational instance: Finlayson and colleagues showed that small, constructed perturbations to fundoscopy, chest radiograph and dermoscopy images could make deep-learning classifiers that performed well on clean images return the wrong diagnosis with high confidence, and discussed incentives (for example billing) that could motivate such manipulation [S1, moderate].

## 9. Failure and pathophysiology
Learned models are vulnerable because they respond to features that humans do not perceive; Szegedy and colleagues first showed that imperceptible changes can flip image classifications, and Goodfellow and colleagues attributed this largely to locally linear behaviour in high dimensions [S2, high] [S3, high]. The reasoning failure is to validate only on natural inputs and treat test accuracy as robustness, or to treat an attack as random noise (A58). [authoring judgment]

## 10. Observables and measurement
Robust accuracy under a declared threat model: the fraction of inputs still classified correctly under the strongest attack within a perturbation budget (for example an L-infinity norm bound) [S4, moderate]. Detection of perturbations in deployment is unreliable, so measurement is mostly offline red-teaming. [authoring judgment]

## 11. Temporal behaviour
A single perturbation acts instantly at inference; campaigns of perturbations evolve as defenders respond (see Strategic adaptation BCSO:0294). [authoring judgment]

## 12. Clinical reasoning use
Question for a clinical AI deployment: could a constructed input make this model wrong in a way that harms patients or defrauds payers, and would we notice? The error from ignoring the class is to accept a model on retrospective accuracy alone. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no clinical or pharmacological intervention acts on a constructed input; computational defenses such as adversarial training are recorded under Defense mechanism BCSO:0295.

## 14. Non-biological realization
Spam crafted to evade a filter; a sticker on a stop sign that misleads a vision system. Mapping kind: identity/reuse within the machine-learning security profile; TM0 for cross-domain use. [authoring judgment]

## 15. Mathematical representation
Given model f, input x with label y and loss L, an adversarial perturbation is δ* = argmax over ‖δ‖_p ≤ ε of L(f(x + δ), y) (untargeted), or argmin of L(f(x + δ), y_target) (targeted) [S3, high] [S4, moderate]. More generally, any change Δ to input, structure or state chosen as Δ* = argmax U_A(behaviour(S, Δ)) under an actor utility U_A and budget.

## 16. Parameters and ranges
- common L-infinity budget for CIFAR-10 robustness benchmarks | ε | 8/255 | fraction of pixel range | [S4, moderate]
- attack knowledge settings | knowledge | white-box or black-box | categorical | [S2, high]

## 17. Computational realization
An `AdversarialPerturbation` event, linked to the input or change, the actor or generator and the route. RT05 (semantic validator) refuses to treat model outputs as validated in a profile that declares adversarial inputs unless robustness under that profile's threat model has been tested (A29). RT09 (assurance kernel) treats suspected tampering of inputs as an integrity failure, which triggers abstention or escalation (P016). Adversarial and random input models are held separately (A58). [authoring judgment]

## 18. Predicate roles
- P016 SafeAbstentionRequired: a suspected or undetectable adversarial perturbation makes the integrity of the input UNKNOWN, so a consequence-bearing action must abstain or escalate unless a safe exception exists [S5, high]. No release predicate names this class. [authoring judgment]

## 19. Executable check
`adversarial_perturbation_valid(p)` refuses a record with no target, no construction (no actor or generator) or no entry route; it refuses to classify a non-constructed distribution shift as adversarial, and refuses a robustness claim with no declared budget or threat model.

## 20. Falsifier
If the declared perturbation, applied to the target system, produced no change in behaviour beyond that of random perturbations of the same magnitude, it was not effectively adversarial for that system.

## 21. Competency questions
- Was this change constructed to alter the system's behaviour, and by whom or what?
- Is the model's accuracy robust under the declared threat model, or only on natural inputs?

## 22. Axiom bindings
- A03 Observation-state separation: a tampered input is an observation that no longer reflects the state.
- A29 Target-domain validation: robustness must be tested in the clinical domain and threat model before reliance.
- A39 Model-error allowance: models include representation of out-of-distribution and adversarial inputs.
- A58 Adversarial distinction: constructed perturbations are modeled separately from random disturbance.

## 23. Source register
- S1: Finlayson SG, Bowers JD, Ito J, Zittrain JL, Beam AL and Kohane IS, 2019, Adversarial attacks on medical machine learning, Science 363(6433):1287 to 1289.
- S2: Szegedy C et al., 2014, Intriguing properties of neural networks, International Conference on Learning Representations.
- S3: Goodfellow IJ, Shlens J and Szegedy C, 2015, Explaining and harnessing adversarial examples, International Conference on Learning Representations.
- S4: Madry A, Makelov A, Schmidt L, Tsipras D and Vladu A, 2018, Towards deep learning models resistant to adversarial attacks, International Conference on Learning Representations.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P016.

## 24. Known gaps and limitations
The ε = 8/255 value is a benchmark convention for one dataset, not a clinical threshold. Finding: there is no relation from a perturbation to the threat it realizes ("realizes" or "instance of threat"), so the tie to Threat BCSO:0290 is prose only. "Strategically constructed" includes optimization by automated agents without intent; profiles should say whether such cases count.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
