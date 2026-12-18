---
id: BCSO:0631
label: Gain modulation
module: M22
parent: BCSO:0525
constraints: A01, A02, A04, A14
predicates: none
links:
  - BCSOR:121 BCSO:0312 | modulates: gain modulation changes the gain of a receiver's input-output function
  - BCSOR:121 BCSO:0313 | modulates: changing component gain changes the loop gain of any loop that contains it
  - BCSOR:026 BCSO:0633 | mediated by: a modulatory signal is what carries the gain change
  - BCSOR:122 BCSO:0635 | acts at: gain modulation is initiated at receptors on the receiver
  - BCSOR:027 BCSO:0043 | moderated by: whether raised gain helps or destabilizes depends on the loop's stability margin
  - BCSOR:121 BCSO:0676 | modulates: changing gain on an input channel is one implementation of precision weighting
---
# BCSO:0631 Gain modulation

## 1. Identity
ID BCSO:0631, label Gain modulation, module M22 Signalling & Neuromodulation, parent BCSO:0525 Modulation (RC-3.0 draft addition, Tier 1).
Definition: "Neuromodulation that multiplicatively changes the slope of a receiver's input-output function without changing its selectivity."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process: the occurrence of a gain change in a receiver, caused by a modulatory signal. Parent Modulation BCSO:0525 fits; this is its multiplicative, selectivity-preserving special case. [authoring judgment]

## 3. Scope and distinctions
An instance has a receiver with a declared input-output function, a modulatory signal, and a measured change of slope with the selectivity direction unchanged. Noradrenergic enhancement of cortical responsiveness is the canonical neural case [S1, moderate]; in the periphery, cortisol raising the vasoconstrictor response to a fixed catecholamine concentration is the same multiplicative logic on a vascular receiver [S2, high].
- Modulatory reconfiguration BCSO:0646 (Tier 2): changes what the network computes. Test: did selectivity change?
- Learning-rate modulation BCSO:0632: changes update size per error, not the current input-output slope.
- Sensitization BCSO:0330 and Desensitization BCSO:0328: changes in responsiveness that arise from exposure history rather than from a concurrent modulatory signal.
- Gain BCSO:0312: the quality changed. This class is the process changing it.
- Permissive effect BCSO:0648 (Tier 2): a background signal required for another to act; often realized as gain modulation.

## 4. Necessary conditions
- A receiver with a measurable input-output function at a stated operating point.
- A modulatory signal whose level changes the slope of that function.
- Preserved selectivity: the receiver still responds to the same inputs, more or less strongly. Remove this and the process is reconfiguration, not gain modulation.

## 5. Required attributes
- `receiver_ref`, `input_channel`, `output_channel`, `operating_point`.
- `modulator_ref`, `gain_before`, `gain_after` with units, `selectivity_measure` showing it is unchanged, `time` (A02).

## 6. Connections
- is_a BCSO:0525 Modulation (parent).
- modulates (BCSOR:121) BCSO:0312 Gain: the slope of the receiver's input-output function is what changes.
- modulates (BCSOR:121) BCSO:0313 Loop gain: raising a component's gain raises the loop gain of loops containing it, with consequences for stability.
- mediated by (BCSOR:026) BCSO:0633 Modulatory signal: noradrenaline, acetylcholine or cortisol carries the change.
- acts at (BCSOR:122) BCSO:0635 Receptor: adrenergic and cholinergic receptors on the receiver.
- moderated by (BCSOR:027) BCSO:0043 Stability: the same gain increase improves tracking in one loop and destabilizes another.
- modulates (BCSOR:121) BCSO:0676 Precision weighting: raising the gain on one input channel is one way a system weights evidence by reliability.

## 7. Domain profile bindings
Not warranted: gain modulation is a functional relation measured per receiver and operating point, and no terminology has a code for it; the carrying substances and receptors carry the codes instead.

## 8. Physiological exemplar
Cortisol's permissive action is the clearest clinical instance: with glucocorticoid deficiency the vasoconstrictor response to a given noradrenaline concentration is reduced, and restoring glucocorticoid restores it, without changing which receptors the catecholamine acts on [S2, high] [S3, moderate]. In septic shock this appears as catecholamine-refractory hypotension that improves on hydrocortisone, which guidelines suggest for ongoing vasopressor requirement [S4, high]. Centrally, locus coeruleus noradrenaline raises the responsiveness of target neurons in the adaptive-gain account [S1, moderate].

## 9. Failure and pathophysiology
Gain too low: an unresponsive loop, seen as vasopressor refractoriness with adrenal insufficiency, or as a hypoactive, low-responsiveness mental state [S2, high] [S5, moderate]. Gain too high: oscillation and noise amplification, because raising the gain of a component inside a delayed negative-feedback loop reduces its stability margin [S6, high]. The reasoning error is treating gain as monotonically good: more gain gives tighter correction up to the point where it gives instability, which is the control-theoretic form of the inverted-U [S1, moderate] [S6, high].

## 10. Observables and measurement
Measured as a change in the slope of a response relation: the vasopressor dose needed for a given MAP (micrograms per kg per minute per mmHg, inverted) before and after hydrocortisone; experimentally, the slope of a neuron's firing-rate response to stimulus contrast [S1, moderate] [S2, high]. A slope is only defined with its operating point, so a gain claim without one is uninterpretable (A14). [authoring judgment]

## 11. Temporal behaviour
Receptor-mediated gain changes through second messengers appear within seconds to minutes; genomic gain changes such as glucocorticoid permissiveness take hours to develop and persist for hours after the signal falls [S2, high] [S3, moderate]. The modulation is slower than the signal it modulates, which is what makes the gain a parameter rather than a state. [authoring judgment]

## 12. Clinical reasoning use
Question: is the loop failing because the error signal is absent, or because the response per unit error has fallen? Ignoring the class leads to escalating the input (more vasopressor) when the fix is to restore the gain (glucocorticoid, correct acidosis, correct calcium), and to reading a high requirement as severity alone [S2, high] [S4, high].

## 13. Intervention and pharmacological evidence
Low-dose hydrocortisone is suggested for septic shock with ongoing vasopressor requirement; the mechanism is consistent with restoring adrenergic responsiveness rather than with direct vasoconstriction [Evidence: guideline] [S4, high] [Evidence: mechanistic] [S2, high]. Trials of hydrocortisone in septic shock show faster shock reversal with inconsistent mortality effects [Evidence: RCT] [S7, high]. Centrally, stimulants and alpha-2 agonists move cortical gain in opposite directions, with a dose-performance optimum rather than a monotonic benefit [Evidence: mechanistic] [S8, moderate].

## 14. Non-biological realization
Gain scheduling in a controller, or the inverse temperature of a softmax: a multiplicative factor applied to a module's input-output map while the weights that fix its selectivity are untouched [authoring judgment]. Mapping kind: control; TM0. The counterpart is well founded for a gain-scheduled loop (the same stability consequence follows from the same loop algebra) and weaker for softmax temperature, which changes a decision distribution's sharpness rather than a plant's response slope.

## 15. Mathematical representation
For a receiver y = f(w·x), gain modulation gives y = f(g(m)·w·x) with the direction w/|w| fixed and g(m) > 0 the multiplicative factor; the gain is G = ∂y/∂x evaluated at the operating point. For a negative-feedback loop with loop gain L = G_c·G_p, steady-state error falls as 1/(1 + L) while the phase margin falls with rising L, so the benefit of gain is bounded by stability [S6, high].

## 16. Parameters and ranges
- gain multiplier applied by the modulatory signal | g | 0.5 to 2 relative to baseline (illustrative modelling range) | dimensionless | [authoring judgment]
- residual steady-state error fraction at loop gain L | e_ss | 1/(1 + L) | dimensionless | [S6, high]
- hydrocortisone dose used in septic shock | D_HC | 200 | mg/day (infusion or divided doses) | [S4, high]
- time to onset of glucocorticoid permissive effect | tau_GC | hours | h | [S2, moderate]
- noradrenaline rate at which refractoriness prompts adjunct therapy | R_refractory | about 0.25 to 0.5 | microgram/kg/min | [S4, low]

## 17. Computational realization
A `GainModulation` operation `{receiver, channel, modulator, g, operating_point, selectivity_check}` applied to a module's transfer function rather than to its data. RT05 refuses a gain modulation whose declared effect changes the selectivity vector, and refuses a gain value given without an operating point; RT04 refuses a dimensionless multiplier applied to a signal whose units it would change; RT09 treats a gain increase inside a safety-relevant feedback loop as a change requiring the loop's stability margin to be re-evaluated; RT11 records the response slope before and after so the modulation can be verified rather than assumed. [authoring judgment]

## 18. Predicate roles
No predicate names Gain modulation in its source basis. Reduced gain is a mechanism for nonresponse after adequate exposure, which triggers P017 ReassessmentRequired, and restoring gain is an intervention whose rationale P018 MechanismMatched checks against a maintained mechanism [S9, high]. [authoring judgment]

## 19. Executable check
`validate_gain_modulation(gm)` refuses an instance where the declared selectivity measure changed, refuses a gain reported without an operating point, refuses a multiplicative factor with inconsistent units, and refuses raising loop gain in a declared safety-critical loop without a stability-margin check.

## 20. Falsifier
If the modulatory signal changed the receiver's output at zero driver input but left the input-output slope unchanged, the effect was additive (a threshold or offset shift) and not gain modulation.

## 21. Competency questions
- Did the response per unit input change, or only the input?
- At which operating point was the gain measured, and is the selectivity unchanged?
- Does raising this gain improve correction or threaten stability?

## 22. Axiom bindings
- A01 Contextualized identity: the receiver, channel and operating point are declared.
- A02 State-time binding: before and after gains are time indexed.
- A04 Targeted regulation: where the modulation also moves a set point, that target is declared separately.
- A14 Causal-claim burden: attributing a slope change to the modulatory signal names the model and the controls.

## 23. Source register
- S1: Aston-Jones G and Cohen JD, 2005, An integrative theory of locus coeruleus-norepinephrine function: adaptive gain and optimal performance, Annual Review of Neuroscience 28:403 to 450.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenocorticotropic hormone and adrenocortical steroids chapter; edition and page to confirm.
- S3: Annane D, Bellissant E and Cavaillon J-M, 2005, Septic shock, Lancet 365(9453):63 to 78.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Inouye SK, Westendorp RGJ and Saczynski JS, 2014, Delirium in elderly people, Lancet 383(9920):911 to 922.
- S6: Åström KJ and Murray RM, 2008, Feedback Systems: An Introduction for Scientists and Engineers, Princeton University Press; chapters on loop analysis and stability margins; edition and page to confirm.
- S7: Annane D et al., 2018, Hydrocortisone plus fludrocortisone for adults with septic shock (APROCCHSS), New England Journal of Medicine 378(9):809 to 818.
- S8: Arnsten AFT, 2009, Stress signalling pathways that impair prefrontal cortex structure and function, Nature Reviews Neuroscience 10(6):410 to 422.
- S9: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P017 and P018.

## 24. Known gaps and limitations
The definition says "neuromodulation", which excludes the clearest clinical instance, the permissive endocrine gain change of cortisol on vascular adrenergic responsiveness; the parent Modulation BCSO:0525 is not restricted to neural systems, so the restriction in the child looks accidental and should be widened to "modulation". "Without changing its selectivity" is the right test but is rarely measured, so most instances will assert it rather than show it. Wanted links (Tier 2): BCSOR:027 moderated by BCSO:0644 Inverted-U modulation; BCSOR:026 mediated by BCSO:0650 Second messenger.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
