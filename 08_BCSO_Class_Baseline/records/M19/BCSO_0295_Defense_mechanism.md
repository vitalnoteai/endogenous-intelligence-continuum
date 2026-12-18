---
id: BCSO:0295
label: Defense mechanism
module: M19
parent: Mechanism
constraints: A05, A14, A21, A58
predicates: none
links:
  - BCSOR:020 BCSO:0293 | responds to: a defense detects or resists adversarial perturbations
  - BCSOR:001 BCSO:0029 | has part: a detecting defense has a sensor as a part
  - BCSOR:015 BCSO:0046 | consumes: defenses consume resources, as haemostasis consumes platelets and fibrinogen
  - BCSOR:027 BCSO:0281 | moderated by: layered, redundant defenses change how much protection each layer gives
---
# BCSO:0295 Defense mechanism

## 1. Identity
ID BCSO:0295, label Defense mechanism, module M19 Safety, Security & Adversarial Systems, RC-3.0 parent Mechanism.
RC-3.0 definition: "An intrinsic or standing causal process or control structure that detects, resists, contains, or mitigates a threat or hazard, as distinct from a deliberate intervention mounted in response to one."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A mechanism in the sense of BCSO:0116: a causally organized set of entities and activities, here directed at a hazard or threat. It is intrinsic or standing: a process the system runs of itself (haemostasis) or a control structure that is in place before the threat arrives (a firewall rule, a two-person check), as opposed to an act mounted once a threat has been recognized. Parent Mechanism fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the mechanism, the hazard or threat it addresses, which of the four actions it performs (detect, resist, contain, mitigate), and its operating conditions. Primary haemostasis and coagulation at a bleeding vessel, the bedside identity check before transfusion, and network intrusion detection are instances.
- Compensatory mechanism BCSO:0066: preserves a function despite a persisting deficit (tachycardia holds pressure); a defense acts on the hazard or threat itself (clot formation stops the bleeding). The M05 record draws the same line.
- Containment BCSO:0296: an intervention that limits propagation, exposure, authority or consequence. Test: was the thing already in place or running, or was it mounted in response to this threat or hazard? A tourniquet applied to this patient's bleeding limb is containment; the clot forming in the vessel is a defense mechanism. Both may contain, which is why the test is the standing-versus-mounted one and not the verb.
- Safety invariant BCSO:0181: the rule; a defense is the mechanism that keeps it true.
- Permission gate BCSO:0183: one kind of preventive defense that blocks actions lacking authority.
- Robustness BCSO:0044 and Redundancy BCSO:0281: system qualities that defenses help produce.

## 4. Necessary conditions
- A named hazard or threat.
- A causal pathway by which the mechanism detects, resists, contains or mitigates it.
- Operating conditions under which the pathway works. Remove the pathway and the item is only a label.
- Intrinsic or standing character: the mechanism is part of the system or is in place ahead of the threat. An act mounted in response to a recognized threat is an Intervention, typically Containment BCSO:0296, even when it does the same work.

## 5. Required attributes
- `mechanism_ref`, `hazard_or_threat_refs[]`, `action` (detect, resist, contain, mitigate), `layer` in a defense-in-depth scheme, `operating_conditions`, `failure_modes[]`, `resources_consumed[]`, `effectiveness` with uncertainty and evidence, `adaptive_adversary` flag (A58).

## 6. Connections
- is_a Mechanism (release parent, M08).
- responds to (BCSOR:020) BCSO:0293 Adversarial perturbation: an intrusion-detection rule fires on a crafted payload; a robust classifier resists a perturbed image.
- has part (BCSOR:001) BCSO:0029 Sensor: detection requires a sensing element, from platelet receptors for exposed collagen to a log monitor.
- consumes (BCSOR:015) BCSO:0046 Resource: clotting consumes platelets and fibrinogen; security monitoring consumes analyst time.
- moderated by (BCSOR:027) BCSO:0281 Redundancy: independent layers reduce the chance that one gap lets the hazard through.
- Incoming: Hazard BCSO:0288 and Threat BCSO:0290 are mitigated by it; Strategic adaptation BCSO:0294 responds to it.

## 7. Domain profile bindings
Not warranted: defense mechanisms span physiology, safety engineering and security, and no single external code matches the class across them.

## 8. Physiological exemplar
At an injured vessel, vasoconstriction, platelet adhesion and aggregation, and the coagulation cascade forming cross-linked fibrin together resist and contain bleeding [S1, high]. In major trauma this defense is itself consumed and diluted: acute traumatic coagulopathy, hypothermia and acidosis weaken it, and fibrinogen falls early [S2, moderate]. A standing clinical defense layered on top is the bedside identity check performed before every transfusion, which defends against the wrong-blood hazard [S3, moderate]; activation of a massive transfusion protocol for this bleeding patient is by contrast an intervention mounted in response, not a defense mechanism, though the protocol as a standing arrangement is one.

## 9. Failure and pathophysiology
Defenses fail by depletion (consumptive coagulopathy), by being bypassed when holes in successive layers align (the Swiss cheese model) [S4, high], by being turned off for convenience (alarm fatigue, disabled dose limits), and by being learned and evaded by an adaptive adversary (A58). A defense can cause harm: excessive clotting causes thrombosis, and false-positive detections disrupt care (A21). [authoring judgment]

## 10. Observables and measurement
Physiological: clotting tests and viscoelastic assays (clot strength, fibrinogen in g/L) [S2, moderate]. Engineering and security: detection rate, false-positive rate, time to detect, and the frequency of near misses caught by each layer [authoring judgment].

## 11. Temporal behaviour
Platelet plug formation begins within seconds to minutes of injury and fibrin stabilization follows over minutes [S1, high]. Standing defenses act continuously until they are depleted, bypassed or disabled; adversaries erode detection defenses over weeks to months. [authoring judgment]

## 12. Clinical reasoning use
Question: what stands between this hazard and the patient, is it working, and what is it consuming? The error from ignoring the class is to assume the body's haemostasis will hold in major trauma without checking fibrinogen and clot function, or to assume a defense still works because it is installed (A05). [authoring judgment]

## 13. Intervention and pharmacological evidence
Supporting the haemostatic defense: tranexamic acid within 3 hours of injury reduced all-cause mortality in bleeding trauma patients [Evidence: RCT] [S5, high]; guidelines recommend fibrinogen replacement when fibrinogen is low with significant bleeding and goal-directed coagulation management [Evidence: guideline] [S2, moderate]. Two-person or electronic bedside identity checks are recommended to defend against wrong-blood transfusion [Evidence: guideline] [S3, moderate].

## 14. Non-biological realization
An intrusion-detection system, a circuit breaker, a dose-error-reduction library on an infusion pump. Mapping kind: functional; TM0. Mapping haemostasis to network defense is heuristic only. [authoring judgment]

## 15. Mathematical representation
For layers i = 1..n with independent failure probabilities p_i, the probability that a hazard passes all layers is P_pass = Π p_i; with common-cause dependence, P_pass ≥ Π p_i [S4, high]. A detecting defense is characterized by sensitivity and false-positive rate on a ROC curve; against an adaptive adversary, sensitivity is a function of the adversary's policy, not a constant (A58). [authoring judgment]

## 16. Parameters and ranges
- fibrinogen level below which replacement is recommended in significant bleeding | Fib_trigger | about 1.5 to 2.0 | g/L | [S2, moderate]
- window for tranexamic acid benefit after injury | t_TXA | within 3 | hours | [S5, high]

## 17. Computational realization
A `DefenseMechanism` entry linked to the hazards and threats it mitigates, with action type, layer and evidence of effectiveness. RT05 (semantic validator) refuses a defense with no hazard or threat and refuses to count a defense as effective when its status is unknown or disabled. RT11 (monitor) tracks consumption and failure signals for each defense and raises an obligation when a layer is depleted. RT09 (assurance kernel) evaluates layer independence before crediting multiple layers. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes a defense mechanism as input or output; defenses enter predicates indirectly through containment and invariant terms of P001.

## 19. Executable check
`defense_valid(d)` refuses a defense with no named hazard or threat, refuses an entry that was mounted in response to the named threat rather than standing before it (that act is an Intervention, typically Containment BCSO:0296), refuses to credit independent layers that share a common cause, and refuses to treat installation as evidence of effectiveness (A05).

## 20. Falsifier
If disabling the defense left the rate or severity of the named harm unchanged under the same exposure, the mechanism was not defending against that hazard.

## 21. Competency questions
- Which defenses stand between this hazard and harm, and is each working now?
- What is each defense consuming, and how close is it to depletion?
- Are the layers independent?

## 22. Axiom bindings
- A05 Action is not success: an installed or active defense does not entail protection.
- A14 Causal-claim burden: the claim that the defense mitigates the hazard states its causal model.
- A21 Adverse response monitoring: defenses are monitored for harm (thrombosis, false alarms) as well as benefit.
- A58 Adversarial distinction: defenses against adaptive actors are evaluated against adaptation.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, haemostasis and blood coagulation chapter; chapter/page not verified; verified 2026-12-18.
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S3: British Society for Haematology, Robinson S et al., 2018, The administration of blood components: a British Society for Haematology guideline, Transfusion Medicine 28(1):3 to 21.
- S4: Reason J, 2000, Human error: models and management, BMJ 320(7237):768 to 770.
- S5: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.

## 24. Known gaps and limitations
The fibrinogen trigger varies by guideline edition and is graded moderate. RC-3.0 C061 added "intrinsic or standing" and the exclusion of a deliberate intervention, so the overlap with Containment BCSO:0296 over the verb "contains" is resolved in the release rather than by this record alone. What the change does not settle is the standing arrangement that is also an act when invoked, such as a massive transfusion protocol: the protocol is standing, its activation for a patient is an intervention, and the release gives no rule for which object a profile should record. Finding: BCSOR:099 mitigated by has range "Defense mechanism or intervention", which fits; there is no inverse "protects" relation from the defense to the asset.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
