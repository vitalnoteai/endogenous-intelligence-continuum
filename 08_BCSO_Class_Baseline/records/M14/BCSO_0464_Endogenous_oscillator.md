---
id: BCSO:0464
label: Endogenous oscillator
module: M14
parent: Functional entity
constraints: A01, A05, A53
predicates: none
links:
  - BCSOR:002 BCSO:0465 | has process: the oscillator generates an endogenous rhythm
  - BCSOR:121 BCSO:0633 | modulated by: autonomic and neuromodulatory signals change the oscillator's rate without being its source
  - BCSOR:001 BCSO:0001 | part of: an oscillator is a component of a declared system (sinoatrial node in the heart, suprachiasmatic nucleus in the brain)
---
# BCSO:0464 Endogenous oscillator

## 1. Identity
ID BCSO:0464, label Endogenous oscillator, module M14 Temporal Semantics, release parent Functional entity (upper level), tier 2.
Release definition (RC-3.0 draft): "Functional entity that generates a self-sustained periodic signal without periodic input, serving as pacemaker for downstream processes."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A material or functional entity (a tissue, circuit or device) bearing the function of generating a rhythm. Parent Functional entity fits. The rhythm it produces is a process (BCSO:0465); the dynamics are typically a limit cycle (BCSO:0506). [authoring judgment]

## 3. Scope and distinctions
An instance names the entity, its intrinsic period, the mechanism, and its downstream targets: "sinoatrial node, intrinsic rate about 100 per minute in a young adult under autonomic blockade, driving atrial and ventricular depolarization".
- Endogenous rhythm BCSO:0465: the process produced. Test: entity or process?
- Oscillation BCSO:0467: any repetitive variation, including forced ones; the oscillator is a source.
- Controller BCSO:0031: computes action from error; an oscillator generates timing without a reference error.
- Limit cycle BCSO:0506 (Tier 2): the dynamical description of its behaviour.
- Effector BCSO:0032: downstream tissue the pacemaker drives.

## 4. Necessary conditions
- An identifiable entity or circuit.
- Self-sustained periodic output when periodic inputs are removed (constant conditions, autonomic blockade).
- Downstream processes timed by its output.

## 5. Required attributes
- `entity_ref`, `intrinsic_period` (with conditions of measurement), `mechanism` (ion currents, transcription-translation loop), `outputs[]` (downstream targets), `modulators[]`, `entrainment_inputs[]`, `scale` (cell, tissue, organism; A53).

## 6. Connections
- is_a Functional entity (release parent, upper level).
- has process (BCSOR:002) BCSO:0465 Endogenous rhythm.
- modulated by (BCSOR:121) BCSO:0633 Modulatory signal: sympathetic and vagal input to the sinoatrial node.
- part of (BCSOR:001) BCSO:0001 System.
- Incoming: Entrainment BCSO:0466 is a process of it; Phase response curve BCSO:0469 is about it.

## 7. Domain profile bindings
Anatomy profile: UBERON codes the sinoatrial node and the suprachiasmatic nucleus as structures; bind there, not to this class (identifiers to confirm) [authoring judgment].

## 8. Physiological exemplar
The sinoatrial node fires spontaneously through diastolic depolarization carried partly by the hyperpolarization-activated "funny" current I_f through HCN channels [S1, high]. Under combined autonomic blockade, intrinsic heart rate in healthy adults falls with age, approximately 118.1 − 0.57 × age per minute [S2, moderate]. In haemorrhage, sympathetic drive raises the rate above intrinsic; a patient on chronic metoprolol cannot mount this, so tachycardia understates compensation [authoring judgment]. The suprachiasmatic nucleus is the master circadian pacemaker, coordinating peripheral clocks [S3, high].

## 9. Failure and pathophysiology
Sick sinus syndrome (failure of the pacemaker), loss of circadian rhythmicity after hypothalamic damage, and drug suppression of the pacemaker (beta-blockers, ivabradine). Reasoning fails when a modulated rate is taken for the intrinsic rate, or when a fall in heart rate during haemorrhage is read as recovery instead of vagal sympathoinhibition [S1, high] [authoring judgment].

## 10. Observables and measurement
Intrinsic period under constant conditions or pharmacological blockade (atropine plus propranolol for the sinoatrial node); for circadian clocks, period in constant routine or forced desynchrony protocols [S2, moderate] [S3, high].

## 11. Temporal behaviour
Periods range from under a second (sinoatrial node) to about a day (circadian) [S1, high] [S3, high]. Rate adapts within beats to autonomic input; circadian phase shifts take days.

## 12. Clinical reasoning use
Question: what is generating this rhythm, and is the observed rate intrinsic or modulated? Ignoring the class confuses pacemaker failure with modulation, and misses that beta-blockade caps the heart-rate response used to judge compensation. [authoring judgment]

## 13. Intervention and pharmacological evidence
Ivabradine inhibits I_f in the sinoatrial node and lowers heart rate without negative inotropy; in the SHIFT trial it reduced the composite of cardiovascular death or heart-failure hospitalization in chronic heart failure with sinus rhythm and heart rate 70 per minute or more [Evidence: RCT] [S4, high]. Beta-blockers slow the node by blocking sympathetic beta-1 drive [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
A hardware clock or scheduler that times maintenance, consolidation and update cycles in a computing system without external periodic triggers [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
A dynamical system dx/dt = f(x, u, θ) with a stable limit cycle γ of period T when periodic input u is absent; output y(t) = h(x(t)), y(t + T) = y(t). Rate modulation: T = T(θ), with θ changed by modulators (for the sinoatrial node, the slope of diastolic depolarization) [S1, high] [authoring judgment].

## 16. Parameters and ranges
- intrinsic heart rate under autonomic blockade | IHR | 118.1 − 0.57 × age | per minute | [S2, moderate]
- SHIFT trial heart rate entry criterion | HR_SHIFT | 70 or more | per minute | [S4, high]

## 17. Computational realization
An `Oscillator` component in the system graph `{entity_ref, intrinsic_period, modulators[], outputs[], entrainment_inputs[]}`; RT07 (reasoning engine) separates intrinsic from modulated rate when interpreting rate changes; RT05 (semantic validator) refuses a compensation inference from heart rate when a rate-limiting drug acting on the oscillator is active and undeclared. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Endogenous oscillator; its rate feeds channels that P003 StrainedCompensation reads, but the oscillator is not an argument.

## 19. Executable check
`intrinsic_rate(oscillator)` refuses a rate measured with periodic input or uncontrolled modulators present as "intrinsic", refuses a period outside the declared physiological range for the entity type, and returns UNKNOWN when no constant-condition measurement exists.

## 20. Falsifier
If the putative oscillator's output stopped when periodic inputs were removed while its parts were intact, it is a driven oscillation, not an endogenous oscillator.

## 21. Competency questions
- What generates this rhythm, and what is its intrinsic period?
- Which modulators are acting on it now?
- Could a drug be limiting its rate response?

## 22. Axiom bindings
- A01 Contextualized identity: the oscillator is identified within a declared system.
- A05 Action is not success: pacemaker firing does not entail effective downstream function (pulseless electrical activity).
- A53 Scale binding: cellular, tissue and organism oscillators are stated at their scale.

## 23. Source register
- S1: DiFrancesco D, 2010, The role of the funny current in pacemaker activity, Circulation Research 106(3):434 to 446.
- S2: Jose AD and Collison D, 1970, The normal range and determinants of the intrinsic heart rate in man, Cardiovascular Research 4(2):160 to 167.
- S3: Reppert SM and Weaver DR, 2002, Coordination of circadian timing in mammals, Nature 418(6901):935 to 941.
- S4: Swedberg K, Komajda M, Böhm M et al., 2010, Ivabradine and outcomes in chronic heart failure (SHIFT): a randomised placebo-controlled study, Lancet 376(9744):875 to 885.

## 24. Known gaps and limitations
The release has no relation for "drives" or "paces" from an oscillator to the downstream processes it times; downstream targets are attributes. Wished relation: "paces / paced by". BCSOR:126 counteracts does not fit here: rate-lowering drugs act on the oscillator, which is not a pathological mechanism.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
