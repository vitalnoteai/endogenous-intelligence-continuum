---
id: BCSO:0664
label: Neuroendocrine signalling
module: M22
parent: BCSO:0638
constraints: A01, A02, A09, A53
predicates: none
links:
  - BCSOR:044 BCSO:0642 | precedes: neural secretion into the circulation is the upstream step and endocrine distribution to distant receivers the downstream one
  - BCSOR:002 BCSO:0655 | process of: neuroendocrine signalling is the transducing process of the hypothalamic-pituitary and sympatho-adrenal axes
  - BCSOR:001 BCSO:0643 | has part: the released neurohormone is the messenger part of the process
  - BCSOR:021 BCSO:0065 | neuroendocrine release compensates for a fall in effective circulating volume by systemic vasoconstriction and fluid retention
  - BCSOR:121 BCSO:0630 | modulates: the same axes set the system-wide arousal state in which all other control loops run
  - BCSOR:064 BCSO:0854 | maps to: converting addressed neural traffic into a global broadcast corresponds to emitting a system-wide signal from a local decision (heuristic)
---
# BCSO:0664 Neuroendocrine signalling

## 1. Identity
ID BCSO:0664, label Neuroendocrine signalling, module M22 Signalling & Neuromodulation, parent BCSO:0638 Signalling process (RC-3.0 draft addition, Tier 3).
Definition: "Signalling process in which neurons secrete messengers (neurohormones) into the circulation, converting addressed neural activity into systemic endocrine broadcast."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, a subclass of Signalling process, individuated by the emitter being a neuron and the distribution being the circulation. Parent fits. Its distinctive content is a change of addressing mode: from a wired, addressed channel to an unaddressed broadcast. [authoring judgment]

## 3. Scope and distinctions
An instance requires a neuron whose secretory terminal abuts a vascular bed, release into blood, and action at distant receivers: magnocellular hypothalamic neurons releasing vasopressin and oxytocin from the posterior pituitary into the systemic circulation; parvocellular neurons releasing corticotropin-releasing hormone and vasopressin into the hypophyseal portal circulation; chromaffin cells of the adrenal medulla, innervated by preganglionic sympathetic fibres, releasing adrenaline into the blood.
- Endocrine signalling BCSO:0642: the general class of secretion into the circulation; this class restricts the emitter to a neuron (or a directly innervated neural-crest-derived secretory cell).
- Synaptic transmission BCSO:0656: addressed delivery to a specific receiver; neuroendocrine release gives up the address.
- Volume transmission BCSO:0659: diffusion within nervous tissue, not entry into the circulation.
- Signalling axis BCSO:0655: the multi-level chain (hypothalamus to pituitary to target gland); this class is the transducing step within it.
- Hormone BCSO:0643: the messenger; a neurohormone is a hormone whose emitter is a neuron.

## 4. Necessary conditions
- A neuronal (or directly innervated chromaffin) emitter. A pituitary corticotroph releasing corticotropin is endocrine, not neuroendocrine, since it is not a neuron.
- Release into a vascular compartment, so distribution is by bulk flow rather than by anatomical connection.
- Action at receivers that have no neural connection to the emitter. Remove this and the process is synaptic or volume transmission.
- A declared compartment (portal or systemic) and time index (A01, A02).

## 5. Required attributes
- `emitter_ref` (neuron population or nucleus), `messenger_ref`, `vascular_compartment` (portal or systemic), `receiver_set`.
- `release_pattern` (tonic, phasic, pulsatile) and `stimulus` with time index (A02).
- `plasma_concentration` with unit where measured, `scale` for the asserted effect (A53).

## 6. Connections
- is_a BCSO:0638 Signalling process (parent).
- precedes (BCSOR:044) BCSO:0642 Endocrine signalling: neural secretion into blood comes first, systemic distribution follows.
- process of (BCSOR:002) BCSO:0655 Signalling axis: it is the transducing step of the hypothalamic-pituitary and sympatho-adrenal axes.
- has part (BCSOR:001) BCSO:0643 Hormone: the neurohormone released is a part of the process.
- compensates for (BCSOR:021) BCSO:0065 Compensation: vasopressin and catecholamine release are part of the compensatory response to hypovolaemia.
- modulates (BCSOR:121) BCSO:0630 Arousal state: the same axes set system-wide arousal.
- maps to (BCSOR:064) BCSO:0854 Signal: a local decision emitted as a global signal.

## 7. Domain profile bindings
The neurohormones themselves have laboratory codes (LOINC entries for plasma copeptin, cortisol and catecholamines) and the structures have UBERON terms (posterior pituitary, adrenal medulla, hypophyseal portal system); a clinical profile reuses those rather than minting BCSO children (A27) [S5, high].

## 8. Physiological exemplar
Magnocellular neurons of the supraoptic and paraventricular nuclei synthesize vasopressin and transport it down their axons to terminals in the posterior pituitary, where action potentials trigger release directly into the systemic circulation; the posterior pituitary is therefore a neural, not a glandular, secretory structure [S1, high]. The adrenal medulla is a modified sympathetic ganglion whose chromaffin cells, innervated by preganglionic fibres, release predominantly adrenaline into the blood, so one sympathetic command produces both an addressed noradrenergic action at innervated vessels and an unaddressed adrenaline broadcast [S1, high]. In haemorrhage, baroreceptor unloading drives both: plasma vasopressin rises steeply once blood loss is large enough to reduce arterial pressure, far above the concentrations needed for its osmotic antidiuretic action, and contributes to vasoconstriction [S1, high] [S2, moderate].

## 9. Failure and pathophysiology
Two failures matter clinically. Excess: the syndrome of inappropriate antidiuresis, where non-osmotic neuroendocrine release continues against a low plasma osmolality. Deficiency: central diabetes insipidus from loss of the magnocellular neurons, and the relative vasopressin deficiency described in prolonged vasodilatory shock, in which plasma vasopressin is lower than the degree of hypotension would predict, attributed to depletion of neurohypophyseal stores [S3, moderate]. Because the broadcast is unaddressed, there is no way to deliver it to one vascular bed only, so the compensation is inherently non-selective and costs perfusion in splanchnic and cutaneous beds (A09) [S1, moderate].

## 10. Observables and measurement
Plasma concentrations of the neurohormone (catecholamines, vasopressin or its stable surrogate copeptin, cortisol as the downstream output of the hypothalamic-pituitary-adrenal axis) [S3, moderate] [S4, moderate]. Vasopressin itself is unstable and largely platelet-bound, which is why copeptin, co-secreted in equimolar amounts from the same precursor, is the practical surrogate [S4, moderate]. A plasma level is an observation of the broadcast after dilution and clearance, not of the neuron's firing (A03) [authoring judgment].

## 11. Temporal behaviour
Release is as fast as the neural command: adrenal catecholamine secretion rises within seconds of sympathetic activation, and plasma adrenaline has a half-life of only a few minutes, so the broadcast tracks the drive closely [S1, high]. Vasopressin's plasma half-life is of the order of 10 to 35 minutes, giving a longer tail [S3, moderate]. Store depletion in prolonged stimulation develops over hours, which is the proposed basis of relative vasopressin deficiency in late vasodilatory shock [S3, moderate]. Axonal transport of the peptide from the hypothalamus to the terminal takes hours to days, so sustained demand is limited by synthesis upstream [S1, moderate].

## 12. Clinical reasoning use
Question: when a central decision has been made, which part of the response is addressed (and therefore selective) and which part is broadcast (and therefore global)? The error from ignoring the class is reading a plasma hormone level as a measure of neural activity, or expecting a systemic neurohormone to act selectively on one bed. In vasodilatory shock the class carries a specific, actionable claim: if the endogenous broadcast is depleted rather than ineffective, replacing it at low dose is reasonable, which is the rationale for adding vasopressin to noradrenaline [S3, moderate] [S6, high].

## 13. Intervention and pharmacological evidence
- The Surviving Sepsis Campaign suggests adding vasopressin to noradrenaline rather than escalating noradrenaline alone in adults with septic shock on moderate noradrenaline doses, with vasopressin typically given at a fixed low dose [Evidence: guideline] [S6, high].
- In the VASST trial, low-dose vasopressin (0.01 to 0.03 units per minute) added to noradrenaline did not reduce 28-day mortality overall compared with noradrenaline alone in septic shock [Evidence: RCT] [S7, high].
- The mechanistic rationale is replacement of a relatively deficient endogenous neurohormone acting at V1a receptors, a pathway independent of adrenoceptors and therefore unaffected by adrenergic desensitization [Evidence: mechanistic] [S3, moderate].
- Desmopressin, a V2-selective analogue, treats central diabetes insipidus, the deficiency state of this process, without the V1a vasoconstrictor action [Evidence: guideline] [S8, moderate].

## 14. Non-biological realization
A gateway that converts an addressed command into a global parameter change: a controller that, instead of messaging one service, writes a value to a configuration store that every service reads, so the decision reaches components the controller does not know about and cannot be aimed at one of them [authoring judgment]. Mapping kind: functional; TM0. The mapping carries loss of addressing, global reach and the resulting non-selectivity; it does not carry store depletion unless the gateway has a finite outbound buffer.

## 15. Mathematical representation
Secretion rate is a function of the neural drive, S(t) = k_s·r(t)·A(t), where r(t) is firing rate and A(t) the available releasable store; the plasma concentration follows dC/dt = S(t)/V_d − k_el·C, a first-order system whose time constant 1/k_el sets how closely the broadcast tracks the drive. Store dynamics are dA/dt = k_synth − k_s·r(t)·A, which gives depletion under sustained high r and is the formal statement of relative deficiency. Receiver effect is the usual concentration-response relation at the receptor (BCSO:0520).

## 16. Parameters and ranges
- plasma half-life of adrenaline released from the adrenal medulla | t_half_Adr | about 2 | min | [S1, moderate]
- plasma half-life of vasopressin | t_half_AVP | about 10 to 35 | min | [S3, moderate]
- fixed low-dose vasopressin infusion rate used in septic shock | R_AVP | 0.01 to 0.03 | unit per minute | [S7, high]
- adrenaline share of adrenal medullary catecholamine output | p_Adr | about 80 | percent | [S1, high]
- time scale of neurohypophyseal store depletion in sustained stimulation | t_depl_AVP | hours | h | [S3, low]

## 17. Computational realization
A `NeuroendocrineRelease` process object `{emitter, messenger, compartment, drive_signal, store_state, plasma_concentration, time}` feeding a one-compartment kinetic model and a broadcast bus with no addressee. RT03 resolves messenger and structure codes; RT04 refuses a plasma concentration or infusion rate without a unit; RT05 refuses a claim that a systemic neurohormone acts on one declared vascular bed selectively, and refuses to equate a plasma level with neural drive; RT11 tracks the store-depletion state so that "deficiency" and "resistance" remain distinguishable. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. The class supplies evidence for P002 Compensated and P003 StrainedCompensation: neuroendocrine output is a measurable component of control effort, and a high broadcast sustaining a normal pressure is the signature of strained compensation rather than of health (A07). It also supports P018 MechanismMatched for vasopressin replacement, where the declared mechanism is depletion of this process's output.

## 19. Executable check
`validate_neuroendocrine(p)` requires a neuronal emitter, a declared vascular compartment, and receivers without a neural connection to the emitter. It refuses an instance whose emitter is a non-neuronal endocrine cell, refuses one whose receivers are reached by diffusion within nervous tissue rather than by the circulation, refuses a bed-selective effect claim for a systemically released messenger, and returns UNKNOWN when the store state is unknown and the question asked is deficiency versus resistance.

## 20. Falsifier
If plasma vasopressin or adrenaline did not rise after a verified large fall in arterial pressure with intact hypothalamic and adrenal structures, the compensatory claim would be wrong. If a systemically infused neurohormone produced its effect only in the vascular bed innervated by the emitter neurons and not in others expressing the same receptor, the broadcast account would be wrong.

## 21. Competency questions
- Is this response addressed or broadcast, and can it therefore be aimed?
- Does a low plasma neurohormone level in shock mean depletion of the store or reduced drive?
- Which beds will also receive this signal, and at what cost?

## 22. Axiom bindings
- A01 Contextualized identity: emitter, vascular compartment and receiver set are declared.
- A02 State-time binding: release, store and plasma states are indexed to time.
- A09 Many-to-many manifestation: one broadcast acts at many receivers and one receiver response has several neurohormonal contributors.
- A53 Scale binding: the claim spans cell-level release and organism-level effect, and the aggregation step is declared.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; posterior pituitary, adrenal medulla and circulatory shock chapters; edition and page to confirm.
- S2: Boron WF and Boulpaep EL, 2017, Medical Physiology, 3rd edition, Elsevier; integrated control of the circulation and neuroendocrine regulation; edition and page to confirm.
- S3: Landry DW and Oliver JA, 2001, The pathogenesis of vasodilatory shock, New England Journal of Medicine 345(8):588 to 595.
- S4: Christ-Crain M and Fenske W, 2016, Copeptin in the diagnosis of vasopressin-dependent disorders of fluid homeostasis, Nature Reviews Endocrinology 12(3):168 to 176.
- S5: Regenstrief Institute, LOINC, plasma copeptin, catecholamine and cortisol analytes, https://loinc.org.
- S6: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S7: Russell JA et al., 2008, Vasopressin versus norepinephrine infusion in patients with septic shock (VASST), New England Journal of Medicine 358(9):877 to 887.
- S8: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; vasopressin and its analogues; edition and page to confirm.

## 24. Known gaps and limitations
The definition says "neurons secrete messengers into the circulation", which on a strict reading excludes adrenal chromaffin cells: they are neural-crest-derived, directly innervated secretory cells, not neurons. The sympatho-adrenal case is the clearest example of the class's own translation note (a central decision becoming a global broadcast), so the row should either widen the emitter clause or the release should accept that the adrenal medulla sits outside it. The definition also does not distinguish release into a portal circulation (hypothalamic releasing hormones, reaching one downstream tissue at high concentration) from release into the systemic circulation (vasopressin, adrenaline); those differ in reach and in whether a plasma level means anything, and this record declares `vascular_compartment` to keep them apart. Release finding on relations: BCSOR:044 precedes reaches Endocrine signalling BCSO:0642 only as a process ordering; the honest relation would be a subsumption-like "specializes" or a "feeds" relation, since neuroendocrine release is the neural entry point into endocrine distribution rather than an earlier event of a different kind. The depletion time scale is graded low: the clinical literature describes relative deficiency but I could not confirm a sourced numeric time constant.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
