---
id: BCSO:0651
label: Signal amplification
module: M22
parent: Quality
constraints: A02, A37, A42
predicates: none
links:
  - BCSOR:117 BCSO:0636 | quality of: amplification inheres in a signal transduction cascade
  - BCSOR:025 BCSO:0557 | strong amplification contributes to receptor reserve, where a maximal response needs only part of the targets
  - BCSOR:102 BCSO:0312 | indicator of: the measured amplification factor indicates the gain of the cascade
  - BCSOR:025 BCSO:0653 | amplification contributes to the receiver's sensitivity to small messenger concentrations
---
# BCSO:0651 Signal amplification

## 1. Identity
ID BCSO:0651, label Signal amplification, module M22 Signalling & Neuromodulation, parent Quality (upper-level; RC-3.0 draft addition, Tier 2).
Definition: "An increase in signal magnitude across successive transduction stages, so that few activated targets produce a large response."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality of a transduction cascade, expressed as a ratio between output and input magnitudes across stages. The upper-level parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the cascade, the input measure and the output measure: activated beta-adrenoceptors to cyclic AMP molecules to phosphorylated substrate; one photon-activated rhodopsin to many transducin and phosphodiesterase molecules.
- Gain BCSO:0312: the input-output slope of a component or loop at an operating point. Amplification is the multi-stage cascade case and is typically reported as a ratio of molecule counts.
- Receptor reserve BCSO:0557: the consequence at the response level, that maximal response needs only partial occupancy.
- Signal sensitivity BCSO:0653: response per unit messenger, to which amplification contributes along with affinity.

## 4. Necessary conditions
- Two or more stages with declared input and output measures.
- Output magnitude exceeds input magnitude in comparable units or counts.
- Stage ordering, so the increase is attributable to the cascade rather than to co-stimulation.

## 5. Required attributes
- `cascade_ref`, `stages`, `input measure` and `output measure` with units (A42), `amplification factor` per stage and overall, `time` (A02).

## 6. Connections
- quality of (BCSOR:117) BCSO:0636 Signal transduction: the cascade whose stages amplify.
- contributes to (BCSOR:025) BCSO:0557 Receptor reserve: a strongly amplifying cascade saturates the response below full occupancy.
- indicator of (BCSOR:102) BCSO:0312 Gain: the measured factor is evidence about cascade gain.
- contributes to (BCSOR:025) BCSO:0653 Signal sensitivity: amplification shifts the concentration-response relation leftward.

## 7. Domain profile bindings
Not warranted: amplification is a quantitative property of a cascade and has no clinical terminology code in any current domain profile.

## 8. Physiological exemplar
Phototransduction is the classic case: a single activated rhodopsin molecule activates hundreds of transducin molecules, each activating a phosphodiesterase that hydrolyses thousands of cyclic GMP molecules per second, so one absorbed photon produces a measurable change in membrane current [S1, high]. In the circulation, G-protein-coupled adrenoceptor cascades amplify so strongly that a maximal inotropic response is reached while a fraction of beta-adrenoceptors is occupied, which is the basis of receptor reserve and of partial agonism [S2, high].

## 9. Failure and pathophysiology
Amplification can be lost by uncoupling or substrate depletion, which lowers maximal response; excess amplification makes a system respond strongly to noise [S2, moderate]. Reasoning fails when a steep concentration-response curve is read as high affinity rather than high amplification [S2, high].

## 10. Observables and measurement
Measured as the ratio of counts or concentrations between stages, in research preparations only; clinically it is inferred from the shape of the concentration-response relation and from the presence of receptor reserve [S2, moderate].

## 11. Temporal behaviour
Amplification accumulates over the cascade's own time scale (milliseconds for ion channel and phototransduction cascades, seconds for cyclic nucleotide cascades), and so trades sensitivity against speed [S1, moderate].

## 12. Clinical reasoning use
Question: does a small change in agent concentration produce a large change in response here? Ignoring amplification makes dose-response behaviour look unpredictable, particularly the fact that a large fraction of receptors can be blocked before the maximal response falls [S2, high].

## 13. Intervention and pharmacological evidence
Because of receptor reserve created by amplification, a partial agonist can act as a full agonist in a highly amplifying tissue and as a partial agonist elsewhere, and an irreversible antagonist first shifts the curve rightward before reducing the maximum [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
Fan-out multiplication across stages of a pipeline: one event triggers many downstream messages, each triggering more, so a single input produces a large aggregate effect [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
A_total = product over stages i of A_i, with A_i the output-to-input ratio of stage i; the response is E = f(A_total·occ(c)), which saturates at occupancy below 1 when A_total is large. [authoring judgment]

## 16. Parameters and ranges
- transducin molecules activated per photoactivated rhodopsin | A_rhodopsin | hundreds, order 1e2 to 1e3 | molecules per activated receptor | [S1, moderate]
- overall cascade amplification factor | A_total | product of stage ratios | dimensionless | [authoring judgment]

## 17. Computational realization
A cascade descriptor `{stages[{input, output, ratio, unit}], A_total}` attached to a transduction process. RT04 refuses stage ratios with mismatched or missing units; RT07 uses A_total to predict whether partial target blockade will reduce the maximal response. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names Signal amplification in its source basis, and the predicates read system states rather than cascade ratios.

## 19. Executable check
`validate_amplification(a)` refuses a cascade with fewer than two stages, refuses stage ratios with incompatible units, and refuses an amplification claim where the apparent increase comes from a parallel input rather than from the declared stages.

## 20. Falsifier
If the declared output magnitude per activated target equalled or fell below one across the cascade under the stated conditions, the amplification claimed does not exist.

## 21. Competency questions
- How much does this cascade amplify, and over how many stages?
- Will blocking part of the targets reduce the maximal response?

## 22. Axiom bindings
- A02 State-time binding: amplification is measured over a declared interval.
- A37 Multi-scale consistency: molecule counts and organ-level responses are related only through the declared stages.
- A42 Measurement determinacy: each stage ratio carries quantity kind and unit.

## 23. Source register
- S1: Burns ME, Baylor DA, 2001, Activation, deactivation, and adaptation in vertebrate photoreceptor cells, Annual Review of Neuroscience 24:779 to 805.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter, receptor reserve and partial agonism; edition and page to confirm.

## 24. Known gaps and limitations
The parent is the upper-level label Quality, so the class reaches the graph only through its links; Gain BCSO:0312 would have been a more informative parent and the two classes overlap. The amplification factor has no single unit across stages, which makes A_total dimensionless only by convention.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
