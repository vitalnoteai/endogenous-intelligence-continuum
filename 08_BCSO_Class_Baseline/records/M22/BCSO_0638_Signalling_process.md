---
id: BCSO:0638
label: Signalling process
module: M22
parent: BCSO:0014
constraints: A01, A02, A14, A37
predicates: none
links:
  - BCSOR:001 BCSO:0636 | has part: receiver-side signal transduction is a part of every signalling process
  - BCSOR:001 BCSO:0519 | has part: binding of messenger to receptor is the step that starts transduction
  - BCSOR:026 BCSO:0637 | the emitter's influence on the receiver is mediated by the signalling messenger
  - BCSOR:001 BCSO:0034 | part of: a signalling process is the physical carrier of information in a feedback loop
  - BCSOR:071 BCSO:0227 | a signalling process has a latency from release to receiver state change
---
# BCSO:0638 Signalling process

## 1. Identity
ID BCSO:0638, label Signalling process, module M22 Signalling & Neuromodulation, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 1).
Definition: "Process in which an emitter releases a messenger that a specific receiver recognises and transduces into a change of its own state or activity."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process with three participants: emitter, messenger, receiver. The parent Process BCSO:0014 fits; the class is the root of the endocrine, paracrine, synaptic and neuromodulatory subclasses that Tier 2 adds. [authoring judgment]

## 3. Scope and distinctions
An instance has a named emitter, a named messenger, a named receiver with a matching receptor, and a change in receiver state. Sympathetic postganglionic fibres releasing noradrenaline onto alpha-1 adrenoceptors of arteriolar smooth muscle during haemorrhage is one; the adrenal medulla releasing adrenaline into blood that reaches cardiac beta-1 receptors is another.
- Connection BCSO:0007: a structural link. Signalling is the process that runs over it. Test: does anything get released and recognised?
- Feedback BCSO:0034: an information flow defined by its loop topology. A signalling process may or may not close a loop. Test: does the receiver's change return to the emitter?
- Signal transduction BCSO:0636: only the receiver-side conversion. Test: is release by an emitter part of the instance?
- Signal BCSO:0854: the varying quantity; signalling is the process that carries it.
- Binding BCSO:0519: association without consequence; signalling requires the receiver to change.

## 4. Necessary conditions
- An emitter that releases a messenger. Without release, a receiver responding to a standing property is sensing, not signalling.
- Selective recognition by a receiver bearing a matching receptor. Without selectivity, the effect is a nonspecific physical action.
- A change of receiver state or activity. Without it, the messenger was bound but nothing was signalled.

## 5. Required attributes
- `emitter_ref`, `messenger_ref`, `receiver_ref`, `receptor_ref`.
- `mode`: synaptic, paracrine, endocrine, autocrine, volume, juxtacrine (Tier 2 subclasses), or unspecified.
- `latency` and `termination` (how the signal ends); `scale` of emitter and receiver (A37); `time` interval (A02).

## 6. Connections
- is_a BCSO:0014 Process.
- has part (BCSOR:001) BCSO:0636 Signal transduction: Gq-PLC-IP3 calcium release in vascular smooth muscle after alpha-1 activation.
- has part (BCSOR:001) BCSO:0519 Binding: noradrenaline associating with the alpha-1 receptor.
- mediated by (BCSOR:026) BCSO:0637 Signalling messenger: the sympathetic influence on vessel tone passes through noradrenaline.
- part of (BCSOR:001) BCSO:0034 Feedback: the efferent limb of the baroreflex is a signalling process.
- has latency (BCSOR:071) BCSO:0227 Latency: under a second for neural release, minutes for hormonal axes.

## 7. Domain profile bindings
Not warranted: signalling process is a domain-neutral genus, and terminology codes exist only for specific pathways (for example GO biological process terms) that belong in a molecular-biology profile.

## 8. Physiological exemplar
In haemorrhage the arterial baroreceptors unload, sympathetic outflow rises, and postganglionic nerves release noradrenaline onto alpha-1 receptors of arterioles and veins (vasoconstriction, venoconstriction) and beta-1 receptors of the heart (tachycardia, inotropy); the adrenal medulla adds circulating adrenaline; vasopressin from the posterior pituitary and angiotensin II from the renin-angiotensin system follow over minutes [S1, high]. Each is a separate signalling process with its own emitter, messenger, receptor and time scale [S1, high] [S2, high].

## 9. Failure and pathophysiology
Signalling fails at any of its steps: emitter (adrenal insufficiency, autonomic failure), messenger (degradation, binding proteins), receptor (desensitization, downregulation, blockade) or transduction (acidosis, depleted second messengers) [S2, high]. Reasoning fails when a missing response is attributed to the emitter while the fault is at the receiver, for example raising noradrenaline dose in a patient whose adrenergic responsiveness is reduced [authoring judgment].

## 10. Observables and measurement
Emitter output can be measured as messenger concentration (plasma catecholamines, cortisol, vasopressin or copeptin, in molar or mass concentration units) and receiver change as a downstream observable (heart rate, vascular resistance, blood pressure) [S1, high]. The process itself is inferred from the pair, which makes a messenger level alone insufficient evidence that signalling occurred (A03). [authoring judgment]

## 11. Temporal behaviour
Synaptic noradrenergic signalling acts within a second; adrenal catecholamines within seconds to a minute; vasopressin and angiotensin II over minutes; glucocorticoid genomic effects over hours [S1, high]. Termination (reuptake, metabolism, clearance) sets how fast the signal can change [S2, high].

## 12. Clinical reasoning use
Question: where along emitter, messenger, receptor and transduction is the signal failing or being modified? Ignoring the class collapses a multi-step chain into "the drug did not work" and hides whether to increase the messenger, bypass the receptor or treat the receiver. [authoring judgment]

## 13. Intervention and pharmacological evidence
Drugs act at identified steps of signalling: exogenous noradrenaline replaces the messenger, beta-blockers block the receptor, phosphodiesterase inhibitors act on transduction downstream of the receptor [Evidence: mechanistic] [S2, high]. In septic shock, noradrenaline is the recommended first-line vasopressor, titrated to a MAP target of 65 mmHg [Evidence: guideline] [S3, high].

## 14. Non-biological realization
Publish-subscribe message passing: a publisher emits a typed message on a topic, and only subscribers with a matching handler decode it and change their state [authoring judgment]. Mapping kind: functional (emitter, typed payload, selective receiver, state change); TM0. The mapping does not carry concentration-dependence, diffusion or degradation kinetics unless a profile adds them.

## 15. Mathematical representation
A tuple Σ = (e, m, r, ρ, τ_d, τ_off): emitter e releasing messenger at rate s_e(t), messenger concentration c(t) obeying dc/dt = s_e(t) − k_off·c(t), receiver r with receptor ρ, receiver state x_r obeying dx_r/dt = f(x_r, occ(c)), where occ is fractional occupancy and τ_d the transport delay. Signalling holds when ∂x_r/∂s_e ≠ 0 through occ. [authoring judgment]

## 16. Parameters and ranges
- neural noradrenergic signalling latency | τ_neural | under 1 | s | [S1, high]
- hormonal signalling latency (vasopressin, angiotensin II) | τ_hormonal | minutes | min | [S1, high]
- messenger termination rate constant | k_off | profile-specific; ln2 divided by messenger half-life | 1/min | [authoring judgment]

## 17. Computational realization
A `SignallingProcess` record `{id, emitter, messenger, receiver, receptor, mode, latency, termination, interval}` in the runtime state. RT03 (ontology and profile resolver) resolves the messenger and receptor classes; RT05 (semantic validator) refuses a signalling claim with no receiver change or no receptor; RT07 (reasoning engine) uses the chain to localize a failed response to a step; RT06 (event-sourced state store) versions release and response events separately so latency is computable. [authoring judgment]

## 18. Predicate roles
No predicate names Signalling process in its source basis. It is an indirect input: compensatory signalling (sympathetic, hormonal) is what makes CompensationActive true in P002 Compensated, and a failed signalling step after adequate exposure is a reason for P017 ReassessmentRequired [S4, high]. [authoring judgment]

## 19. Executable check
`validate_signalling(p)` returns the chain with each step's status. It refuses an instance with no emitter, a messenger with no matching receptor on the receiver, or no declared receiver change; it refuses to infer signalling from a raised messenger level alone (A03).

## 20. Falsifier
If blocking the declared receptor (for example with a selective antagonist) left the receiver's state change unchanged while the messenger was still released, the change was not produced by this signalling process.

## 21. Competency questions
- Who emits, what is the messenger, which receptor recognises it, and what changes in the receiver?
- At which step is a failed or excessive response located?
- What latency and termination time does this signal have, and is it fast enough for the control task?

## 22. Axiom bindings
- A01 Contextualized identity: emitter and receiver are declared inside a system context.
- A02 State-time binding: release and response are time indexed, so latency is defined.
- A14 Causal-claim burden: asserting that the messenger caused the receiver change needs the chain and its assumptions.
- A37 Multi-scale consistency: molecular binding and organ-level response are linked only through an explicit chain.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; autonomic nervous system, nervous regulation of the circulation and endocrine chapters; edition and page to confirm.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; chapters on pharmacodynamics and adrenergic agonists and antagonists; edition and page to confirm.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P002 and P017.

## 24. Known gaps and limitations
The definition requires a specific receiver; volume transmission reaching whole populations fits only if "specific" means receptor-specific rather than addressed. Wanted links (Tier 2): BCSOR:001 has part BCSO:0654 Signal termination; subclass links to BCSO:0642 Endocrine signalling and BCSO:0656 Synaptic transmission. Relation wished for: "emitted by" (messenger to emitter), which the current set cannot express except through participates in.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
