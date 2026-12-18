---
id: BCSO:0753
label: Damage-associated signal
module: M25
parent: Information content entity
constraints: A03, A09, A12, A14
predicates: none
links:
  - BCSOR:101 BCSO:0342 | derived from: the signal is released or exposed by damaged components
  - BCSOR:105 BCSO:0759 | triggers: damage-associated signals start the inflammatory response
  - BCSOR:102 BCSO:0343 | indicator of: the signal stands in for injury that is not directly observed
  - BCSOR:120 BCSO:0635 | bound by: the signal is bound by pattern-recognition receptors
  - BCSOR:025 BCSO:0746 | contributes to: sterile damage signalling drives defense-induced damage after reperfusion
  - BCSOR:029 BCSO:0113 | evidence for: a raised damage signal is evidence for an injury hypothesis
---
# BCSO:0753 Damage-associated signal

## 1. Identity
ID BCSO:0753, label Damage-associated signal, module M25 Defense, Immunity & Repair, parent Information content entity (RC-3.0 draft addition, Tier 2).
Definition: "Signal released or exposed by damaged components that informs defense mechanisms of injury independent of its cause."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity by the release's parent, but every instance is also a material molecule (mitochondrial DNA, HMGB1, ATP, uric acid, exposed phosphatidylserine). The informational reading is what the class is for: the content is "a component here is damaged" (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is a molecule or exposed structure that was normally sequestered inside intact components and whose appearance outside informs defense mechanisms of injury: mitochondrial DNA and formyl peptides after cell lysis, HMGB1, extracellular ATP, heat-shock proteins, exposed phosphatidylserine on apoptotic cells [S1, high] [S2, high].
- Threat-associated pattern BCSO:0768: a conserved feature of a foreign agent. The test is origin: own damaged components here, foreign agent there. Both are read by overlapping receptors, which is why sterile injury and infection look alike early [S2, high].
- Signal BCSO:0854: the general class; this is damage-reporting content with a specific origin.
- Biomarker BCSO:0191: an indicator used by an observer. A damage-associated signal is read by the system's own defense mechanisms first, and only secondarily by clinicians.
- Alert BCSO:0373: a generated notification in a monitoring system; this class is endogenous.
- The definition's "independent of its cause" is the point: the same signal follows trauma, ischaemia, toxin or infection.

## 4. Necessary conditions
- Release or exposure consequent on damage to the system's own components.
- Recognition by a defense mechanism that changes its behaviour as a result; a leaked molecule nothing reads is not a signal.
- Content about damage rather than about identity of a foreign agent.

## 5. Required attributes
- `molecular_identity`, `source_component`, `receptor_refs`, `compartment` (normally sequestered where), `concentration` with unit, `time` (A02), `cause_agnostic` flag.

## 6. Connections
- is_a Information content entity (parent, upper level).
- derived from (BCSOR:101) BCSO:0342 Damage: the signal is computed, in the release's sense, from damage, since release or exposure is its origin.
- triggers (BCSOR:105) BCSO:0759 Inflammatory response: recognition starts local recruitment without asserting full causation.
- indicator of (BCSOR:102) BCSO:0343 Injury: it is the system's own indicator of an injury process it cannot otherwise observe.
- bound by (BCSOR:120) BCSO:0635 Receptor: pattern-recognition receptors (Toll-like receptor 9 for mitochondrial DNA, RAGE and TLR4 for HMGB1, P2X7 for ATP) bind it [S1, high].
- contributes to (BCSOR:025) BCSO:0746 Defense-induced damage: sterile signalling after haemorrhage and reperfusion drives the neutrophil response that injures the lung.
- evidence for (BCSOR:029) BCSO:0113 Hypothesis: a raised signal supports an injury hypothesis without identifying the cause.

## 7. Domain profile bindings
Not warranted: individual mediators have laboratory analyte codes only where assays are clinically used, and no terminology carries the class-level notion of a damage-reporting signal.

## 8. Physiological exemplar
After major trauma with haemorrhage, plasma mitochondrial DNA rises thousands of times above the level in healthy volunteers, and mitochondrial formyl peptides and DNA activate neutrophils through formyl peptide receptor 1 and TLR9; this is the proposed link between sterile tissue injury and the systemic inflammatory response that follows haemorrhage [S3, high] [S4, moderate]. HMGB1 is released from necrotic cells and actively secreted by activated macrophages, and is raised after trauma and in sepsis [S1, high].

## 9. Failure and pathophysiology
The signalling itself can be the pathology: a very large sterile release after trauma, burns or cardiac arrest produces a systemic response indistinguishable from sepsis, with no organism to kill [S3, high] [S4, moderate]. Conversely, failure to clear apoptotic cells leaves exposed phosphatidylserine and nuclear material in place, maintaining inflammation and contributing to autoimmunity [S2, high]. The reasoning error is treating the inflammatory picture as proof of infection, which drives unnecessary antibiotics (A09: one manifestation, several mechanisms) [authoring judgment].

## 10. Observables and measurement
Plasma mitochondrial DNA (copies per mL by quantitative PCR), HMGB1 (ng/mL by ELISA), extracellular ATP (luminescence), lactate dehydrogenase as a nonspecific lysis marker [S3, high] [S1, moderate]. Assays are poorly standardized across laboratories and mostly research-grade, so absolute values are not comparable between studies (A03, A12) [S4, moderate].

## 11. Temporal behaviour
Minutes to hours after injury: mitochondrial DNA is detectable within hours of trauma and falls over days where injury stops; HMGB1 release is biphasic, passive within hours and active over 8 to 32 hours [S1, moderate] [S3, moderate]. Persistence indicates ongoing damage rather than a single event.

## 12. Clinical reasoning use
Question: is this inflammatory picture infection or sterile damage? The class makes "both look the same because they are read by the same receptors" an explicit mechanism rather than a surprise, and it tells the clinician that the discriminating evidence must come from somewhere else (cultures, source imaging, procalcitonin), not from the inflammatory response itself [S4, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
No agent that blocks damage signalling has entered routine practice. Anti-HMGB1 strategies and purinergic blockade remain preclinical [Evidence: mechanistic] [S1, moderate]. The clinically established corollary is negative: because sterile damage signalling mimics sepsis, protocols require culture and source evidence before committing to prolonged antimicrobial therapy, and antimicrobials are de-escalated when no source is found [Evidence: guideline] [S5, high].

## 14. Non-biological realization
Error telemetry: a crash dump, a checksum mismatch, a failed integrity check or a kernel panic report, emitted by the damaged component itself and consumed by a monitoring system that responds without knowing the cause [authoring judgment] [S6, high]. Mapping kind: functional; TM0. The counterpart carries origin (emitted by the damaged part), cause-agnosticism and the false-alarm problem; it does not carry the fact that in biology the signal molecule is also structural debris, which is why clearance and signalling are coupled.

## 15. Mathematical representation
Signal concentration C from damage rate dD/dt: dC/dt = alpha·(dD/dt) − k_el·C, so C is a leaky integrator of recent damage with time constant 1/k_el; a standing raised C implies continuing damage, not past damage. Receptor activation is a saturating function R(C) = R_max·C^n/(EC50^n + C^n), so the response is threshold-like and a modest rise can be clinically silent.

## 16. Parameters and ranges
- plasma mitochondrial DNA after major trauma relative to healthy controls | f_mtDNA | thousandsfold higher | fold | [S3, high]
- time to detectable rise in circulating damage signals after injury | t_DAMP | hours | hours | [S3, moderate]
- damage-signal elimination time constant governing whether a raised level means ongoing damage | tau_C | agent-specific | hours | [authoring judgment]

## 17. Computational realization
A `DamageAssociatedSignal` record `{molecular_identity, source_component, receptor_refs, value, unit, time, assay}`. RT05 refuses to let a raised signal stand as evidence of infection, and refuses a value with no assay declared (A42's logic); RT06 keeps the series so persistence versus a single release is distinguishable; RT11 pairs the signal with the differential it supports rather than with a single diagnosis (A11). [authoring judgment]

## 18. Predicate roles
No predicate names Damage-associated signal in its source basis. It is an evidence item of the kind P006 EvidenceSufficient weighs, and a worked case of A12: a nonspecific raised signal must not be collapsed into "infection present" [authoring judgment].

## 19. Executable check
`validate_damage_signal(s)` refuses an instance with no source component or receptor, refuses one used as evidence that identifies a cause, refuses a value with no assay and unit, and refuses a single value offered as proof of ongoing damage.

## 20. Falsifier
If blocking the named receptor for a signal (for example FPR1 for mitochondrial formyl peptides) left the inflammatory response to sterile injury unchanged, the signal would not be informing defense in that setting and the triggers link would be wrong for it.

## 21. Competency questions
- Is this inflammatory response driven by damage signals or by a foreign agent?
- Is the signal still rising, which would mean damage is continuing?
- Which receptor reads it, and can that reading be blocked without disabling defense against infection?

## 22. Axiom bindings
- A03 Observation-state separation: the signal is an indicator, not the injury.
- A09 Many-to-many manifestation: one signal profile arises from trauma, ischaemia, toxin or infection.
- A12 Uncertainty explicitness: a nonspecific raised signal stays explicitly nonspecific.
- A14 Causal-claim burden: attributing the inflammatory response to a named signal states the model.

## 23. Source register
- S1: Scaffidi P, Misteli T and Bianchi ME, 2002, Release of chromatin protein HMGB1 by necrotic cells triggers inflammation, Nature 418(6894):191 to 195.
- S2: Matzinger P, 2002, The danger model: a renewed sense of self, Science 296(5566):301 to 305.
- S3: Zhang Q et al., 2010, Circulating mitochondrial DAMPs cause inflammatory responses to injury, Nature 464(7285):104 to 107.
- S4: Lord JM et al., 2014, The systemic immune response to trauma: an overview of pathophysiology and treatment, Lancet 384(9952):1455 to 1465.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143; recommendations on cultures, source control and de-escalation.
- S6: Denning DE, 1987, An intrusion-detection model, IEEE Transactions on Software Engineering SE-13(2):222 to 232.

## 24. Known gaps and limitations
The parent Information content entity makes the class informational, but each instance is a molecule that also has mass, a concentration and a clearance; nothing in the release lets a record be both an information content entity and a material entity, so field 5 carries the molecular identity as an attribute of an information object. "Independent of its cause" is true of the signal's content but not of its clinical use, where the cause is exactly what must be found. Release finding: Threat-associated pattern BCSO:0768 and this class are read by the same receptors, and no relation expresses "recognized by the same detector as", which is the clinically important overlap. Wanted link (Tier 3): triggers BCSO:0770 Debris clearance.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
