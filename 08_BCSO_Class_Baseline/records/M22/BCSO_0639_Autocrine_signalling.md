---
id: BCSO:0639
label: Autocrine signalling
module: M22
parent: BCSO:0638
constraints: A01, A02, A14
predicates: none
links:
  - BCSOR:001 BCSO:0035 | part of: an inhibitory autocrine loop (presynaptic autoreceptor) is a local negative feedback loop
  - BCSOR:001 BCSO:0036 | part of: a stimulatory autocrine loop (growth factor acting on its own source) is a local positive feedback loop
  - BCSOR:026 BCSO:0637 | the emitter's effect on itself is mediated by the messenger it released
  - BCSOR:025 BCSO:0345 | autocrine growth-factor loops contribute to autonomous proliferation of tumour cells
---
# BCSO:0639 Autocrine signalling

## 1. Identity
ID BCSO:0639, label Autocrine signalling, module M22 Signalling & Neuromodulation, parent BCSO:0638 Signalling process (RC-3.0 draft addition, Tier 2).
Definition: "Signalling process in which a messenger acts on receptors of the same emitter that released it, closing a self-loop."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process; a signalling process whose emitter and receiver are the same unit. The parent Signalling process BCSO:0638 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names one unit as both emitter and receiver, the messenger and the receptor on that unit. Examples: noradrenaline acting on presynaptic alpha-2 autoreceptors of the sympathetic terminal that released it; interleukin-2 acting on the T cell that secreted it.
- Paracrine signalling BCSO:0647: the receiver is a different, nearby unit. Test: is the responding receptor on the emitting unit?
- Endocrine signalling BCSO:0642: the messenger travels through the circulation. A hormone that also feeds back on its own gland via circulating levels is endocrine feedback, not autocrine.
- Negative feedback BCSO:0035 and Positive feedback BCSO:0036: loop topologies at any scale; autocrine signalling is one physical carrier of a single-unit loop.

## 4. Necessary conditions
- The responding receptor is on the emitting unit. Without this it is paracrine or endocrine.
- The emitter's own state or release changes in response. Without this the messenger was merely bound.

## 5. Required attributes
- `emitter_ref` (equal to `receiver_ref`), `messenger_ref`, `receptor_ref`, `sign` (inhibitory or stimulatory loop), `scale` of the unit (A53), `time` interval (A02).

## 6. Connections
- is_a BCSO:0638 Signalling process (parent).
- part of (BCSOR:001) BCSO:0035 Negative feedback: alpha-2 autoreceptors on noradrenergic terminals limit further release.
- part of (BCSOR:001) BCSO:0036 Positive feedback: a growth factor stimulating the cell that secretes it.
- mediated by (BCSOR:026) BCSO:0637 Signalling messenger: the self-influence passes through the released messenger.
- contributes to (BCSOR:025) BCSO:0345 Autonomous proliferation: autocrine growth-factor loops are one route to growth-signal independence in cancer.

## 7. Domain profile bindings
Not warranted: autocrine signalling is a signalling topology, and specific autocrine pathways are coded only in molecular-biology profiles, not by a clean clinical code.

## 8. Physiological exemplar
Noradrenaline released from sympathetic postganglionic terminals acts on presynaptic alpha-2 adrenoceptors of the same terminal and inhibits further noradrenaline release, a local brake on sympathetic output during the high sympathetic drive of haemorrhage [S1, high]. In immunity, activated T cells secrete interleukin-2 and express its receptor, driving their own proliferation [S2, high].

## 9. Failure and pathophysiology
Loss of the brake raises transmitter release; gain of a stimulatory loop removes dependence on external growth signals, one of the recognised mechanisms of self-sufficiency in growth signals in cancer [S3, high]. Reasoning fails when a self-limiting autocrine effect is read as receptor failure downstream [authoring judgment].

## 10. Observables and measurement
Autocrine action is inferred experimentally by blocking the receptor on the emitter (or neutralising the messenger) and observing increased or decreased emitter output; there is no routine clinical measurement [S1, moderate].

## 11. Temporal behaviour
Autoreceptor inhibition acts within the release cycle (milliseconds to seconds); growth-factor autocrine loops act over hours to days through gene expression [S1, moderate] [S2, moderate].

## 12. Clinical reasoning use
Question: is the emitter limiting or amplifying its own output? Ignoring it misreads drug effects that act on autoreceptors: central alpha-2 agonists such as clonidine and dexmedetomidine reduce sympathetic outflow, which matters when a sedated patient becomes hypotensive [S1, high].

## 13. Intervention and pharmacological evidence
Alpha-2 adrenoceptor agonists (clonidine, dexmedetomidine) reduce noradrenaline release and sympathetic outflow; hypotension and bradycardia are labelled adverse effects [Evidence: mechanistic] [S1, high]. Blocking autocrine growth loops (for example receptor-targeted antibodies) is an established anticancer strategy [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
A module that reads its own output signal to stabilise (rate limiter on its own publications) or amplify (self-reinforcing activation) its activity [authoring judgment]. Mapping kind: functional; TM0. The mapping loses the concentration dependence that makes biological autocrine effects density-dependent.

## 15. Mathematical representation
Emitter release s(t) with messenger c(t): dc/dt = s(t) − k_off·c, s(t) = s_0·g(occ(c)), where g is decreasing (negative loop) or increasing (positive loop) in occupancy occ(c) = c/(c + K_d). Loop gain at the operating point is (∂s/∂c)·(1/k_off). [authoring judgment]

## 16. Parameters and ranges
- autocrine loop gain at the operating point | G_auto | (∂s/∂c)/k_off; negative for an inhibitory loop | dimensionless | [authoring judgment]
- receptor dissociation constant for the autocrine messenger | K_d_auto | agent-specific | nmol/L | [authoring judgment]

## 17. Computational realization
A `SignallingProcess` with `mode = autocrine` and `emitter == receiver`. RT05 refuses an autocrine claim whose receiver differs from the emitter; RT07 includes the self-loop in loop-gain and stability reasoning; RT03 resolves the receptor class on the emitting unit. [authoring judgment]

## 18. Predicate roles
No predicate names Autocrine signalling in its source basis. It is an indirect input to stability reasoning that informs P017 ReassessmentRequired when a self-limiting loop explains a smaller than expected response [S4, high]. [authoring judgment]

## 19. Executable check
`validate_autocrine(p)` refuses an instance where emitter and receiver are different units, where the receptor is not declared on the emitter, or where no change in emitter state is recorded.

## 20. Falsifier
If selective blockade of the receptor on the emitting unit, with the messenger still released, left the emitter's output unchanged, the autocrine loop claimed for that unit does not operate.

## 21. Competency questions
- Does this unit respond to its own messenger, and with which sign?
- Does a drug act on an autoreceptor and so change the emitter's output rather than the target's response?

## 22. Axiom bindings
- A01 Contextualized identity: the emitting unit and its receptor are declared in a system context.
- A02 State-time binding: release and self-response are time indexed.
- A14 Causal-claim burden: a self-loop claim needs the blockade evidence, not co-expression alone.

## 23. Source register
- S1: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; neurotransmission and adrenergic agonist chapters; edition and page to confirm.
- S2: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; cell signalling chapter; edition and page to confirm.
- S3: Hanahan D, Weinberg RA, 2011, Hallmarks of cancer: the next generation, Cell 144(5):646 to 674.
- S4: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P017.

## 24. Known gaps and limitations
The definition says "same emitter"; at tissue scale "same" depends on the declared unit (cell versus cell population), so A53 scale must be stated or autocrine and paracrine blur. No relation expresses "emitter equals receiver"; the record carries it as an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
