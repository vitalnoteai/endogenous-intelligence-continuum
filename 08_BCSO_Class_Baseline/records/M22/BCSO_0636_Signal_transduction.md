---
id: BCSO:0636
label: Signal transduction
module: M22
parent: BCSO:0014
constraints: A02, A14, A37, A39
predicates: none
links:
  - BCSOR:001 BCSO:0638 | part of: transduction is the receiver-side part of a signalling process
  - BCSOR:105 BCSO:0519 | triggered by: binding at the receptor initiates transduction
  - BCSOR:013 BCSO:0032 | transduction acts through the receiver's effector machinery
  - BCSOR:117 BCSO:0312 | has quality: a transduction cascade has a gain from occupancy to response
  - BCSOR:121 BCSO:0525 | modulated by: agents acting downstream of the receptor modulate transduction
  - BCSOR:071 BCSO:0227 | transduction has a latency set by its slowest step
---
# BCSO:0636 Signal transduction

## 1. Identity
ID BCSO:0636, label Signal transduction, module M22 Signalling & Neuromodulation, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 1).
Definition: "A process by which a detected signal is converted into an internal state change in the receiving unit, typically with amplification and integration."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process internal to the receiver, beginning at the detection event and ending in a state change. Parent Process BCSO:0014 fits. [authoring judgment]

## 3. Scope and distinctions
An instance runs from a detection event to a receiver state change: alpha-1 receptor occupancy to Gq activation, phospholipase C, IP3, calcium release and smooth-muscle contraction; beta-1 occupancy to Gs, adenylyl cyclase, cyclic AMP, protein kinase A and increased calcium transients.
- Signalling process BCSO:0638: the whole emitter-messenger-receiver process; transduction is its receiver-side part.
- Binding BCSO:0519: the initiating association, not the conversion.
- Mechanism BCSO:0116: an explanatory structure; transduction is the occurring process one mechanism describes.
- Signal amplification BCSO:0651 (Tier 2): a quality of the cascade, not the process.
- Modulation BCSO:0525: changing the cascade's gain, as opposed to running it.

## 4. Necessary conditions
- A detection event at a receptor or sensor.
- At least one intermediate step inside the receiver.
- A resulting state change of the receiver, observable as activity, parameter or configuration.

## 5. Required attributes
- `receptor_ref`, `steps[]` (ordered intermediates), `output_state_ref`.
- `gain` from occupancy to response, `latency`, `saturation point`, `time` (A02), `scale` of each step (A37).

## 6. Connections
- is_a BCSO:0014 Process.
- part of (BCSOR:001) BCSO:0638 Signalling process: transduction is what the receiver contributes.
- triggered by (BCSOR:105) BCSO:0519 Binding: occupancy starts the cascade.
- acts through (BCSOR:013) BCSO:0032 Effector: calcium-dependent myosin light-chain phosphorylation acts through the contractile machinery.
- has quality (BCSOR:117) BCSO:0312 Gain: the cascade's occupancy-to-response slope.
- modulated by (BCSOR:121) BCSO:0525 Modulation: phosphodiesterase inhibition raises cyclic AMP without touching the receptor.
- has latency (BCSOR:071) BCSO:0227 Latency: seconds for second-messenger cascades, hours for transcriptional ones.

## 7. Domain profile bindings
Individual pathways have authoritative identifiers in pathway resources (Reactome, KEGG) and Gene Ontology biological-process terms; a molecular-biology profile reuses those rather than enumerating cascades as BCSO children (A27) [S3, moderate].

## 8. Physiological exemplar
Noradrenaline at the alpha-1 adrenoceptor of arteriolar smooth muscle activates Gq, phospholipase C-beta, IP3 and diacylglycerol, raising cytosolic calcium and producing contraction within seconds; at the cardiac beta-1 adrenoceptor it activates Gs, adenylyl cyclase and protein kinase A, increasing calcium entry and contractility [S1, high] [S2, high]. One activated receptor activates many G proteins, and one adenylyl cyclase makes many cyclic AMP molecules, so few occupied receptors can give a large response: this amplification is why receptor reserve exists [S2, high].

## 9. Failure and pathophysiology
Transduction fails by uncoupling (GRK phosphorylation and arrestin), by depletion of substrates or energy, and by the intracellular conditions of shock: acidosis reduces the vasoconstrictor response to catecholamines, and in prolonged shock adrenergic responsiveness falls at receiver level rather than at the messenger [S1, moderate] [S2, moderate]. Reasoning error: a full receptor occupancy with a small response is read as inadequate dose, while the fault is in the cascade. [authoring judgment]

## 10. Observables and measurement
Rarely observed directly in care. Second-messenger levels (cyclic AMP, intracellular calcium) are research measurements; clinically, the cascade's integrity is inferred from the response achieved at a known exposure, which cannot distinguish receptor from downstream failure without a second agent acting at a different point (A03) [S2, moderate]. [authoring judgment]

## 11. Temporal behaviour
Ion-channel transduction: milliseconds. G-protein-coupled second-messenger cascades: seconds. Protein-kinase-driven changes in effector properties: seconds to minutes. Nuclear-receptor transcriptional transduction: hours, with effects persisting after the messenger has cleared [S1, high] [S2, high]. The slowest step sets the latency and bounds how fast the signal can be used in a control loop. [authoring judgment]

## 12. Clinical reasoning use
Question: given that the messenger reached the receptor, did the receiver convert it into a response, and with what gain? Ignoring the class hides the difference between a pharmacological problem fixable by dose and a receiver problem that needs a different pathway (vasopressin, or correcting acidosis and calcium) [authoring judgment].

## 13. Intervention and pharmacological evidence
Agents act at distinct points of the same cascade: beta agonists at the receptor, phosphodiesterase-3 inhibitors such as milrinone downstream by preventing cyclic AMP breakdown, which is why milrinone retains inotropic effect during beta-receptor downregulation or beta-blockade [Evidence: mechanistic] [S2, high]. Levosimendan acts further downstream still, by sensitizing troponin C to calcium [Evidence: mechanistic] [S2, moderate]. Correcting severe acidosis to restore catecholamine responsiveness is physiologically motivated but not supported by outcome trials [Evidence: expert consensus] [S1, low].

## 14. Non-biological realization
An event-handler pipeline: a matched message enters a handler chain whose stages transform it and whose last stage writes an internal parameter, with fan-out giving amplification [authoring judgment]. Mapping kind: functional; TM0. The honest counterpart of amplification is fan-out multiplication across stages; saturation corresponds to a bounded queue or a clamped parameter, and must be declared rather than assumed.

## 15. Mathematical representation
A cascade of n stages with y_0 = occ(c) and y_i = g_i(y_{i-1}), overall gain G = Π_i (dy_i/dy_{i-1}) evaluated at the operating point, with each stage saturating: y_i = y_i,max·y_{i-1}/(y_{i-1} + k_i). Response E = E_max·occ/(occ + occ_50) with occ_50 below 1 expresses receptor reserve: the half-maximal response occurs at fractional occupancy occ_50 < 0.5 [S2, high]. Latency is the sum of stage time constants.

## 16. Parameters and ranges
- cascade amplification per stage (G-protein and cyclase stages) | A_stage | one activated element activating many downstream elements, order 10 to 100 | dimensionless | [S2, moderate]
- overall occupancy-to-response gain | G | product of stage gains at the operating point | dimensionless | [authoring judgment]
- fractional occupancy giving half-maximal response under receptor reserve | occ_50 | below 0.5, sometimes far below | dimensionless | [S2, high]
- second-messenger cascade latency | tau_transduction | seconds | s | [S2, high]
- transcriptional transduction latency | tau_genomic | hours | h | [S1, high]

## 17. Computational realization
A `TransductionChain` `{receptor_ref, steps[], gain, latency, saturation, output_ref}`, evaluated as a composed function with per-stage saturation. RT03 resolves the pathway against the profile; RT05 refuses a response attributed to a receptor with no declared path to the named output state and refuses a gain asserted without an operating point (gain is a local derivative); RT07 uses the chain to enumerate candidate failure loci when a response is absent; RT11 records the exposure-response pair from which gain is estimated. [authoring judgment]

## 18. Predicate roles
No predicate names Signal transduction in its source basis. It is the mechanism step that P018 MechanismMatched requires between an intervention target and an outcome, and a transduction-level failure is one of the explanations P017 ReassessmentRequired opens after adequate exposure with nonresponse [S4, high]. [authoring judgment]

## 19. Executable check
`validate_transduction(t)` refuses a chain with no initiating detection event, refuses a chain whose last step is not a declared receiver state, refuses a gain given without the operating point at which it was evaluated, and refuses to propagate a stage output beyond its declared saturation limit.

## 20. Falsifier
If an agent acting downstream of the receptor (for example a phosphodiesterase inhibitor) produced no response in a preparation where receptor occupancy produced a full response, the cascade asserted to link them is not the path, and the record's chain for that case is wrong.

## 21. Competency questions
- From detection to state change, what are the steps and which is the slowest?
- What is the gain from occupancy to response at this operating point, and is it saturated?
- If the response is absent, is the fault at the receptor or downstream of it?

## 22. Axiom bindings
- A02 State-time binding: each step's state is time indexed, so latency is defined.
- A14 Causal-claim burden: asserting that the cascade mediates the response names the model and assumptions.
- A37 Multi-scale consistency: molecular steps and organ-level responses are linked only through an explicit chain.
- A39 Model-error allowance: cascades are incompletely known, so the representation carries a place for model inadequacy.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; vascular smooth muscle, cardiac muscle and endocrine signalling chapters; edition and page to confirm.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics (receptor theory, spare receptors) and therapy of heart failure chapters; edition and page to confirm.
- S3: Gillespie M et al., 2022, The Reactome pathway knowledgebase 2022, Nucleic Acids Research 50(D1):D687 to D692.
- S4: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P017 and P018.

## 24. Known gaps and limitations
"Typically with amplification and integration" is a tendency, not a necessary condition, so the definition mixes a defining conversion with a frequent property; a validator cannot test "typically". Signal transduction and Modulation BCSO:0525 overlap where an agent acts inside the cascade: the same process is transduction for the driver signal and the site of action for the modulator. Wanted links (Tier 2): BCSOR:001 has part BCSO:0650 Second messenger, BCSOR:117 has quality BCSO:0651 Signal amplification.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
