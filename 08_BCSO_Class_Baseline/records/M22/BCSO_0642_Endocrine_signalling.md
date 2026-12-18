---
id: BCSO:0642
label: Endocrine signalling
module: M22
parent: BCSO:0638
constraints: A01, A02, A37, A53
predicates: none
links:
  - BCSOR:026 BCSO:0643 | endocrine influence on distant receivers is mediated by a hormone
  - BCSOR:001 BCSO:0655 | part of: each hormone-carrying link of a signalling axis is an endocrine signalling process
  - BCSOR:001 BCSO:0066 | part of: vasopressin, angiotensin-aldosterone and adrenal catecholamine release are part of the compensatory mechanism in haemorrhage
  - BCSOR:071 BCSO:0227 | endocrine signalling has a latency of seconds to hours from release to receiver response
---
# BCSO:0642 Endocrine signalling

## 1. Identity
ID BCSO:0642, label Endocrine signalling, module M22 Signalling & Neuromodulation, parent BCSO:0638 Signalling process (RC-3.0 draft addition, Tier 2).
Definition: "Signalling process in which messengers enter a shared circulating medium and reach distant receivers system-wide, any receiver with matching receptors responding."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process; a broadcast signalling mode. The parent Signalling process BCSO:0638 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the gland, hormone, circulating medium and at least one distant receiver: vasopressin from the posterior pituitary acting on renal V2 and vascular V1a receptors; cortisol from the adrenal cortex acting on glucocorticoid receptors throughout the body.
- Paracrine signalling BCSO:0647: local diffusion to nearby receivers; no circulation.
- Volume transmission BCSO:0659: diffusion in extracellular space of the brain over micrometres to millimetres, not through blood.
- Synaptic transmission BCSO:0656: addressed to one apposed receiver.
- Signalling axis BCSO:0655: a chain of endocrine links closed by feedback; one endocrine link is not an axis.

## 4. Necessary conditions
- The messenger enters a circulating medium. Without it the mode is local.
- Receivers are distant and selected only by receptor expression, not by address.

## 5. Required attributes
- `emitter_ref` (gland), `hormone_ref`, `medium` (blood), `receivers` (receptor-bearing tissues), `latency`, `half_life`, `carrier binding` where relevant, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0638 Signalling process (parent).
- mediated by (BCSOR:026) BCSO:0643 Hormone: the messenger of endocrine signalling.
- part of (BCSOR:001) BCSO:0655 Signalling axis: the CRH, ACTH and cortisol links of the HPA axis.
- part of (BCSOR:001) BCSO:0066 Compensatory mechanism: hormonal limbs of compensation in haemorrhage.
- has latency (BCSOR:071) BCSO:0227 Latency: seconds for adrenal catecholamines, minutes for vasopressin and angiotensin II, hours for genomic glucocorticoid action.

## 7. Domain profile bindings
Not warranted: endocrine signalling is a signalling mode, and clinical codes exist only for specific hormones and their measurements, which bind to BCSO:0643 Hormone in a clinical profile.

## 8. Physiological exemplar
In haemorrhage, the adrenal medulla releases adrenaline into the blood, the posterior pituitary releases vasopressin, and renal renin release raises angiotensin II and aldosterone; each hormone reaches every tissue but acts only where its receptor is expressed, producing vasoconstriction, renal water and sodium retention and cardiac stimulation [S1, high].

## 9. Failure and pathophysiology
Failures sit at the gland (adrenal insufficiency), in transport (altered binding proteins), at receivers (hormone resistance, see BCSO:0652) or in feedback (autonomous secretion) [S1, high]. In critically ill patients, inadequate cortisol activity relative to need contributes to vasopressor-refractory hypotension [S2, moderate].

## 10. Observables and measurement
Plasma or serum hormone concentrations (cortisol in nmol/L, vasopressin or its stable surrogate copeptin in pmol/L, aldosterone, renin activity), interpreted with time of day, binding proteins and paired upstream or downstream levels [S1, high]. A hormone level is evidence about the signal, not the response (A03). [authoring judgment]

## 11. Temporal behaviour
Slower than neural signalling: onset from seconds (adrenaline) to hours (genomic steroid effects), with duration set by plasma half-life and receptor mechanism [S1, high].

## 12. Clinical reasoning use
Question: is a system-wide change being driven by a circulating messenger, and is the fault at the gland, transport or receivers? Ignoring the mode misses systemic effects of a local intervention, or the reverse [authoring judgment].

## 13. Intervention and pharmacological evidence
Hormone replacement (hydrocortisone, vasopressin) substitutes the messenger: vasopressin is suggested as a second agent added to noradrenaline, and intravenous hydrocortisone is suggested in septic shock with ongoing vasopressor requirement [Evidence: guideline] [S2, high]. Receptor antagonists (for example spironolactone at the mineralocorticoid receptor) block the receiver side [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
A global broadcast bus or publish-subscribe topic read by every module holding a matching subscription [authoring judgment]. Mapping kind: functional; TM0. The mapping loses dilution, carrier binding and clearance kinetics unless a profile adds them.

## 15. Mathematical representation
Plasma concentration C(t) with V·dC/dt = S(t) − CL·C, where S is secretion rate, V distribution volume and CL clearance; receiver i responds with E_i = E_max,i·C^n/(C^n + EC50_i^n) if it expresses the receptor, else 0. [authoring judgment]

## 16. Parameters and ranges
- plasma cortisol half-life | t_half_cortisol | about 60 to 90 | min | [S1, moderate]
- typical circulating hormone concentration range | C_hormone | about 1e-12 to 1e-9 | mol/L | [S1, moderate]

## 17. Computational realization
A `SignallingProcess` with `mode = endocrine`, a medium and a receiver set computed from receptor expression. RT03 resolves receptor-bearing tissues; RT07 propagates the broadcast to every declared receiver; RT05 refuses an endocrine claim with no circulating medium. [authoring judgment]

## 18. Predicate roles
No predicate names Endocrine signalling in its source basis. Hormonal compensation contributes to CompensationActive in P002 Compensated [S4, high]. [authoring judgment]

## 19. Executable check
`validate_endocrine(p)` refuses an instance with no circulating medium, refuses a receiver that does not express the hormone's receptor, and refuses a time-free hormone level.

## 20. Falsifier
If the response persisted after removal of the emitting gland with no remaining circulating hormone, or if the response appeared in distant tissue without measurable circulating messenger, the endocrine route claimed is wrong.

## 21. Competency questions
- Which gland, hormone and receptor-bearing tissues make up this signal?
- Is the fault at the gland, in transport, or at the receivers?

## 22. Axiom bindings
- A01 Contextualized identity: emitter and receivers are declared in the organism context.
- A02 State-time binding: hormone levels vary diurnally and need a time index.
- A37 Multi-scale consistency: gland-level secretion and tissue-level response are linked through plasma concentration.
- A53 Scale binding: the claim holds at organism scale.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; endocrinology and circulatory shock chapters; edition and page to confirm.
- S2: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenocorticosteroid and diuretic chapters; edition and page to confirm.
- S4: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P002.

## 24. Known gaps and limitations
"System-wide" is stated for the organism; for the brain, the blood-brain barrier limits which hormones reach central receivers, which the definition does not mention. Relation wished for: "broadcast to" (process to receiver set).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
