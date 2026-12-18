---
id: BCSO:0647
label: Paracrine signalling
module: M22
parent: BCSO:0638
constraints: A01, A02, A53
predicates: none
links:
  - BCSOR:026 BCSO:0637 | local influence on neighbouring receivers is mediated by a diffusing messenger
  - BCSOR:001 BCSO:0759 | part of: local mediator diffusion is part of the inflammatory response at a site of injury
  - BCSOR:121 BCSO:0853 | modulates: locally released mediators set vascular tone and therefore local blood flux
  - BCSOR:071 BCSO:0227 | paracrine action has a short diffusion latency over micrometres
---
# BCSO:0647 Paracrine signalling

## 1. Identity
ID BCSO:0647, label Paracrine signalling, module M22 Signalling & Neuromodulation, parent BCSO:0638 Signalling process (RC-3.0 draft addition, Tier 2).
Definition: "Signalling process in which messengers diffuse locally through the extracellular medium to act on nearby receivers of a different type."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process; a local-diffusion signalling mode. Parent Signalling process BCSO:0638 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the emitter, the messenger, the diffusion distance and the neighbouring receiver type: endothelial nitric oxide acting on adjacent vascular smooth muscle; pancreatic islet cross-talk; mast cell histamine acting on local vessels.
- Autocrine signalling BCSO:0639: the receiver is the emitter itself.
- Endocrine signalling BCSO:0642: the messenger travels in the circulation to distant receivers.
- Volume transmission BCSO:0659: diffusion in brain extracellular space to extrasynaptic receptors on populations; paracrine is the general tissue case.
- Juxtacrine signalling (Tier 3, BCSO:0663): requires direct contact, no diffusion step.

## 4. Necessary conditions
- Diffusion through the extracellular medium rather than through the circulation.
- Receivers are nearby and of a different type from the emitter.
- Range limited by diffusion and local inactivation.

## 5. Required attributes
- `emitter_ref`, `messenger_ref`, `receiver type`, `effective range` with unit, `inactivation mechanism`, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0638 Signalling process (parent).
- mediated by (BCSOR:026) BCSO:0637 Signalling messenger: nitric oxide, prostacyclin, histamine, local cytokines.
- part of (BCSOR:001) BCSO:0759 Inflammatory response: local mediator release recruiting effectors at an injury site.
- modulates (BCSOR:121) BCSO:0853 Flux: locally released vasodilators change regional blood flow.
- has latency (BCSOR:071) BCSO:0227 Latency: diffusion over micrometres takes well under a second.

## 7. Domain profile bindings
Not warranted: paracrine signalling is a mode rather than a codeable clinical entity; its mediators are coded as substances in molecular profiles.

## 8. Physiological exemplar
Endothelium-derived nitric oxide diffuses from endothelial cells to the adjacent vascular smooth muscle, where it activates soluble guanylyl cyclase, raises cyclic GMP and relaxes the muscle; its effective life in blood is on the order of seconds because haemoglobin scavenges it, which confines the signal to the vessel wall [S1, high] [S2, high]. In haemorrhagic and septic shock, excess inducible nitric oxide production contributes to vasodilatation that opposes vasopressor action [S3, moderate].

## 9. Failure and pathophysiology
Endothelial dysfunction reduces local nitric oxide availability; inflammatory induction raises it inappropriately, causing vasoplegia [S3, moderate]. Reasoning fails when a local mediator problem is treated with a systemic dose increase, which raises exposure everywhere to fix a regional defect [authoring judgment].

## 10. Observables and measurement
Local mediators are rarely measured directly in care; surrogates include flow-mediated dilatation, exhaled nitric oxide for airway inflammation, and tissue mediator assays in research [S2, moderate]. A measured systemic level says little about the local concentration (A03). [authoring judgment]

## 11. Temporal behaviour
Onset within milliseconds to seconds; range limited to tens to hundreds of micrometres for rapidly inactivated mediators such as nitric oxide [S1, moderate].

## 12. Clinical reasoning use
Question: is the signal acting locally, and can it be reached without systemic exposure? Ignoring the mode mistakes regional problems for systemic ones, for example reading vasoplegia as inadequate pressor dose [S3, moderate]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Inhaled nitric oxide and inhaled prostacyclin exploit the paracrine mode to act on pulmonary vessels with limited systemic effect [Evidence: mechanistic] [S2, high]. Methylene blue and hydroxocobalamin have been used to oppose nitric oxide-mediated vasoplegia, with limited and mostly small-trial evidence [Evidence: observational] [S3, low].

## 14. Non-biological realization
Neighbourhood messaging within a module or layer: a unit publishes to its topological neighbours only, with the message decaying with distance [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Reaction-diffusion of the messenger: dc/dt = D·laplacian(c) − k·c + s(x, t), giving a steady-state length constant lambda = sqrt(D/k); receivers within a few lambda respond. [authoring judgment]

## 16. Parameters and ranges
- diffusion coefficient of nitric oxide in tissue | D_NO | about 3300 | micrometre squared per second | [S1, moderate]
- effective biological half-life of nitric oxide in blood or tissue | t_half_NO | about 0.1 to 2 | s | [S1, moderate]

## 17. Computational realization
A `SignallingProcess` with `mode = paracrine`, a range parameter and a neighbour set. RT03 resolves neighbouring receiver types; RT05 refuses a paracrine claim whose declared receiver lies beyond the declared range, and refuses inferring local concentration from a systemic level. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names Paracrine signalling in its source basis, and the predicates read system-level states rather than local diffusion.

## 19. Executable check
`validate_paracrine(p)` refuses an instance with no declared range or inactivation mechanism, refuses a receiver outside the declared range, and refuses a local-concentration claim derived only from a plasma level.

## 20. Falsifier
If the response in neighbouring receivers persisted when diffusion from the declared emitter was blocked or the messenger locally scavenged, the paracrine route claimed is wrong.

## 21. Competency questions
- How far does this messenger reach, and which neighbouring receivers does it act on?
- Can the signal be delivered or opposed locally rather than systemically?

## 22. Axiom bindings
- A01 Contextualized identity: emitter, receiver type and tissue context are declared.
- A02 State-time binding: release and local response are time indexed.
- A53 Scale binding: the claim holds at tissue scale, not organism scale.

## 23. Source register
- S1: Thomas DD, Liu X, Kantrow SP, Lancaster JR, 2001, The biological lifetime of nitric oxide: implications for the perivascular dynamics of NO and O2, Proceedings of the National Academy of Sciences USA 98(1):355 to 360.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; nitric oxide, autacoid and pulmonary pharmacology chapters; edition and page to confirm.
- S3: Lambden S, Creagh-Brown BC, Hunt J, Summers C, Forni LG, 2018, Definitions and pathophysiology of vasoplegic shock, Critical Care 22(1):174.

## 24. Known gaps and limitations
The definition requires receivers "of a different type", which excludes local signalling onto the same cell type (for example islet beta-to-beta coupling); that case has no in-scope class and currently falls between autocrine and paracrine. Range is not in the definition, although it is what separates paracrine from endocrine.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
