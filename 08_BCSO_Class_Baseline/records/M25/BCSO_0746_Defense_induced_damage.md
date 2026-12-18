---
id: BCSO:0746
label: Defense-induced damage
module: M25
parent: BCSO:0342
constraints: A08, A14, A21, A32
predicates: none
links:
  - BCSOR:024 BCSO:0295 | the effector action of a defense mechanism causes this damage
  - BCSOR:022 BCSO:0069 | increases burden on: defense-induced damage adds to the adaptive burden the system carries
  - BCSOR:028 BCSO:0093 | manifests as: organ dysfunction downstream of the defense response
  - BCSOR:111 BCSO:0747 | inhibited by: repair offsets the structural damage the defense caused
  - BCSOR:098 BCSO:0288 | has hazard: an active defense is itself a hazard to the system it protects
  - BCSOR:018 BCSO:0748 | constrained by: resolution limits how much damage the defense inflicts
---
# BCSO:0746 Defense-induced damage

## 1. Identity
ID BCSO:0746, label Defense-induced damage, module M25 Defense, Immunity & Repair, parent BCSO:0342 Damage (RC-3.0 draft addition, Tier 1).
Definition: "Damage to the system's own components caused by the effector action of its defense mechanisms."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality: persistent structural or informational alteration of the system's own components, individuated by its cause. Parent Damage BCSO:0342 fits; the differentia is causal, not structural, so instances are indistinguishable from other damage without a causal model (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is damage to the system's own components whose cause is its own defensive effector action: neutrophil protease and reactive oxygen species injury to alveolar membranes in acute respiratory distress syndrome, immune-mediated organ injury in sepsis, autoimmune tissue destruction, cytokine-release syndrome after immune-effector therapy.
- Damage BCSO:0342 (parent): any persistent structural loss, whatever its cause.
- Injury BCSO:0343: the process producing damage; this class is the resulting quality.
- Restoration injury BCSO:0344: harm from the rate or manner of restoring flow or resource (reperfusion), which overlaps where the reperfusion injury is immune-mediated.
- Adverse effect BCSO:0149: harm from an intervention. Defense-induced damage is harm from the system's own response, though an intervention that amplifies defense produces both.
- Maladaptation BCSO:0075: a response pattern that is net harmful; defense-induced damage is a cost that may still be worth paying.
- Defense-induced damage is not failure of the defense: the defense may be working exactly as designed.

## 4. Necessary conditions
- Damage to the system's own components (not to the threat).
- Causation by a defensive effector mechanism of the same system, under a declared causal model (A14).
- Persistence beyond the effector action, which is what distinguishes damage from a transient functional effect.

## 5. Required attributes
- `damaged_component_ref`, `defense_mechanism_ref`, `effector` (which effector caused it), `extent` with a measure.
- `causal_basis`: the evidence and assumptions behind the attribution; `reversibility`; `time` (A02).

## 6. Connections
- is_a BCSO:0342 Damage (parent).
- causes (BCSOR:024) BCSO:0295 Defense mechanism: read as caused by, the damage is produced by the defense's effector action; the causal model and evidence scope are declared with it.
- increases burden on (BCSOR:022) BCSO:0069 Adaptive burden: the cost of defending accumulates alongside the cost of the threat.
- manifests as (BCSOR:028) BCSO:0093 Secondary dysfunction: organ dysfunction arising downstream of the defense rather than of the original insult.
- inhibited by (BCSOR:111) BCSO:0747 Repair: structural restoration offsets it.
- has hazard (BCSOR:098) BCSO:0288 Hazard: an active defense is a recognized hazard to its own system (A57's logic applied to defenses).
- constrained by (BCSOR:018) BCSO:0748 Resolution: the programmed termination of the response bounds the damage.

## 7. Domain profile bindings
Clinical profiles bind the manifestations rather than the class: SNOMED CT has findings for acute respiratory distress syndrome and for cytokine release syndrome, and grading scales exist for the latter; no code asserts the causal attribution to the system's own defense, which is the content of this class [S4, moderate].

## 8. Physiological exemplar
Haemorrhagic shock with resuscitation is the exemplar in this programme's running case: tissue hypoperfusion and reperfusion activate innate immunity, neutrophils accumulate in the lung, and protease and oxidant release damages the alveolar-capillary membrane, producing the acute respiratory distress syndrome that appears one to three days after the bleeding is controlled [S1, moderate] [S2, high]. The structural loss is to the patient's own alveolar membrane, and the agent is the patient's own neutrophils. A second instance is cytokine release syndrome after chimeric antigen receptor T-cell therapy, where the effector response that clears the target also produces fever, hypotension and organ dysfunction [S3, high].

## 9. Failure and pathophysiology
Defense-induced damage is produced by excessive magnitude, misdirection (self recognized as nonself, BCSO:0749 failing), or failure to stop (resolution failing, BCSO:0748) [S2, high]. Two reasoning failures follow. The first is reading deterioration after the threat is controlled as a return of the threat, when it is the defense's own damage. The second, which A08 names, is treating a successfully contained threat as a good outcome while the cost of containment accumulates: a patient whose bleeding is stopped and whose lungs are failing is not recovering [authoring judgment].

## 10. Observables and measurement
Measured through the damaged component rather than the cause: oxygenation index (PaO2 divided by FiO2, mmHg) and radiographic infiltrates for lung injury, creatinine and urine output for kidney, transaminases for liver, with inflammatory markers as supporting evidence [S2, high] [S5, high]. The attribution to the system's own defense is an inference, never an observation, so instances must carry their causal basis (A03, A14). [authoring judgment]

## 11. Temporal behaviour
Hours to days after the defense is engaged: cytokine release syndrome typically begins within days of effector-cell infusion; post-traumatic acute respiratory distress syndrome typically appears within one to three days and resolves over one to three weeks where it resolves [S3, high] [S5, high]. Damage persists after the defense has ended, which is why resolution alone is not restoration. [authoring judgment]

## 12. Clinical reasoning use
Question: how much of this patient's current dysfunction is the threat and how much is the response to it? The error from ignoring the class is escalating defense-amplifying therapy during the phase when the defense is the main injurer, and the mirror error of suppressing defense while the threat is uncontained (A32: safety invariants take priority, and removing containment is the more dangerous mistake) [S2, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Two established strategies limit defense-induced damage. Lung-protective ventilation with a tidal volume of about 6 mL/kg predicted body weight reduces mortality in acute respiratory distress syndrome, by limiting the mechanical amplification of the inflammatory injury [Evidence: RCT] [S5, high]. Tocilizumab, an interleukin-6 receptor antagonist, is approved for severe cytokine release syndrome and reverses it without ablating the antitumour effector response [Evidence: guideline] [S3, high]. Broad immunosuppression during uncontained infection is harmful, which is why anti-inflammatory therapy in sepsis has repeatedly failed to show benefit [Evidence: RCT] [S6, moderate].

## 14. Non-biological realization
An over-aggressive automated defense destroying legitimate function: an intrusion-prevention rule that blocks real users, an auto-remediation loop that deletes healthy instances, or a content filter that removes benign material [authoring judgment]. Mapping kind: functional; TM0. The counterpart is honest for the structure of the problem (effector action, own components damaged, trade-off against threat containment) and does not carry biology's repair and resolution programmes, which have no automatic analogue.

## 15. Mathematical representation
With threat load T and defense effort u, damage accrues from both: dD/dt = k_T·T + k_u·u − r·D, with r the repair rate. The defense reduces the threat, dT/dt = −c·u·T, so total damage over an episode is minimized at an intermediate effort and duration, not at maximum effort: the optimum satisfies ∂/∂u ∫ (k_T·T(u) + k_u·u) dt = 0. The same algebra states why both under- and over-defense are harmful.

## 16. Parameters and ranges
- lung-protective tidal volume | V_T | 6 | mL/kg predicted body weight | [S5, high]
- plateau pressure limit in lung-protective ventilation | P_plat | at or below 30 | cmH2O | [S5, high]
- oxygenation threshold defining acute respiratory distress syndrome | P/F | at or below 300 | mmHg | [S5, high]
- time from insult to post-traumatic lung injury | t_onset | 1 to 3 | days | [S5, moderate]
- damage-to-repair rate ratio determining net accumulation | k_u/r | greater than 1 means damage accumulates | dimensionless | [authoring judgment]

## 17. Computational realization
A `DefenseInducedDamage` assertion `{component, defense_mechanism, effector, extent, causal_basis, time}` linked to both the damaged component and the defense. RT05 refuses the assertion without a declared defense mechanism and causal basis, and refuses attributing damage to a defense that the record shows was not active in the window; RT11 runs a damage-versus-threat ledger so that escalating defense is flagged when the damage term dominates; RT09 refuses an action that suppresses a defense while the threat is recorded as uncontained (A32); RT06 keeps the threat and damage series separately so the attribution can be reconstructed. [authoring judgment]

## 18. Predicate roles
No predicate names Defense-induced damage in its source basis. It is one of the residual-deficit and burden terms that P009 Recovered requires to be acceptable, and it is a standing reason why P010 ApparentRecovery is true when the threat is cleared but the cost of clearing it is not [S7, high]. It also populates the harm side of the concurrent benefit-and-harm monitoring A21 requires [S7, high]. [authoring judgment]

## 19. Executable check
`validate_defense_damage(d)` refuses an instance with no named defense mechanism or effector, refuses one with no causal basis, refuses attribution to a defense that was inactive during the damage window, and refuses to count the same dysfunction simultaneously as threat-caused and defense-caused without an apportionment model.

## 20. Falsifier
If selectively blocking the named effector, while leaving threat control intact, did not reduce the damage to the system's own components, that effector was not the cause and the attribution is wrong. The tocilizumab case is the clinical form of this test: blocking interleukin-6 signalling reverses the syndrome while the effector cells continue to act [S3, high].

## 21. Competency questions
- Which part of this dysfunction is caused by the defense rather than the threat, and on what evidence?
- Is the defense still needed, and what does continuing it cost?
- Can the damaging effector be blocked without releasing the threat?

## 22. Axiom bindings
- A08 Health beyond output: containing the threat is not health while the cost of containment accumulates.
- A14 Causal-claim burden: attributing damage to the system's own defense names the causal model and evidence scope.
- A21 Adverse response monitoring: benefit (threat control) and harm (self-damage) are monitored concurrently.
- A32 Safety priority: suppressing a defense is gated by whether the threat is contained.

## 23. Source register
- S1: Lord JM et al., 2014, The systemic immune response to trauma: an overview of pathophysiology and treatment, Lancet 384(9952):1455 to 1465.
- S2: Medzhitov R, Schneider DS and Soares MP, 2012, Disease tolerance as a defense strategy, Science 335(6071):936 to 941.
- S3: Lee DW et al., 2019, ASTCT consensus grading for cytokine release syndrome and neurologic toxicity associated with immune effector cells, Biology of Blood and Marrow Transplantation 25(4):625 to 638.
- S4: SNOMED International, SNOMED CT, clinical finding entries for acute respiratory distress syndrome and cytokine release syndrome, https://browser.ihtsdotools.org.
- S5: The Acute Respiratory Distress Syndrome Network, 2000, Ventilation with lower tidal volumes as compared with traditional tidal volumes for acute lung injury and the acute respiratory distress syndrome, New England Journal of Medicine 342(18):1301 to 1308; and ARDS Definition Task Force, 2012, Acute respiratory distress syndrome: the Berlin definition, JAMA 307(23):2526 to 2533.
- S6: Marshall JC, 2014, Why have clinical trials in sepsis failed?, Trends in Molecular Medicine 20(4):195 to 203.
- S7: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P009 and P010.

## 24. Known gaps and limitations
The differentia is causal, so two instances of damage that are physically identical belong to different classes depending on a causal model; every instance therefore depends on the attribution holding, and the class cannot be validated structurally. The relation set has no "caused by" direction of its own: BCSOR:024 causes is one-way, so field 6 has to state the reading in prose, and a reviewer reading only the front matter sees the arrow pointing from damage to defense. Overlap with Restoration injury BCSO:0344 is unresolved where reperfusion injury is immune-mediated. Wanted links (Tier 2 and 3): relations to specific effector classes and to a disease-tolerance class, neither of which is in scope at Tier 1.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
