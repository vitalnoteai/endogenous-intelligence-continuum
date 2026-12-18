---
id: BCSO:0655
label: Signalling axis
module: M22
parent: BCSO:0002
constraints: A01, A02, A37
predicates: none
links:
  - BCSOR:001 BCSO:0642 | has part: each tier-to-tier link of the axis is an endocrine signalling process
  - BCSOR:001 BCSO:0035 | has part: the axis is closed by negative feedback from the output to the upper tiers
  - BCSOR:117 BCSO:0651 | has quality: each tier amplifies, so small top-tier signals produce large effector output
  - BCSOR:102 BCSO:0382 | indicator of: paired upstream and downstream levels localise the dysfunction to a tier
  - BCSOR:019 BCSO:0332 | perturbed by: an exogenous messenger engages axis feedback and suppresses endogenous tiers
---
# BCSO:0655 Signalling axis

## 1. Identity
ID BCSO:0655, label Signalling axis, module M22 Signalling & Neuromodulation, parent BCSO:0002 Subsystem (RC-3.0 draft addition, Tier 2).
Definition: "Subsystem of serially linked emitters in which each tier's messenger drives secretion at the next tier, ending at target effectors and closed by feedback."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A subsystem: a set of emitters with serial connections and a feedback loop. Parent Subsystem BCSO:0002 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the tiers, their messengers, the effector and the feedback path: hypothalamus (CRH), pituitary (ACTH), adrenal cortex (cortisol), with cortisol feeding back on both upper tiers; the thyroid axis (TRH, TSH, thyroid hormone); the renin-angiotensin-aldosterone system as a serially linked cascade.
- Endocrine signalling BCSO:0642: one emitter-to-receiver link; an axis is the chain.
- Cascade BCSO:0091: propagation of change or failure downstream, without the requirement of secretion tiers and feedback closure.
- Hierarchy level BCSO:0010: the organisational notion; the axis is a concrete subsystem.

## 4. Necessary conditions
- Two or more serially linked secreting tiers, each messenger driving the next tier's secretion.
- A terminal effector action.
- Feedback from downstream output to an upper tier. Without it, the chain is a cascade, not an axis.

## 5. Required attributes
- `tiers` in order with messenger per tier, `effector_ref`, `feedback targets`, `amplification per tier`, `latency per tier`, `time` (A02), `scale` (A37).

## 6. Connections
- is_a BCSO:0002 Subsystem (parent).
- has part (BCSOR:001) BCSO:0642 Endocrine signalling: each tier-to-tier link.
- has part (BCSOR:001) BCSO:0035 Negative feedback: cortisol suppressing CRH and ACTH.
- has quality (BCSOR:117) BCSO:0651 Signal amplification: picomolar releasing hormone produces micromolar effector output.
- indicator of (BCSOR:102) BCSO:0382 Axis-level localisation: paired upstream and downstream levels are the evidence that localises a lesion.
- perturbed by (BCSOR:019) BCSO:0332 Exogenous feedback suppression: administered glucocorticoid suppresses the axis.

## 7. Domain profile bindings
A clinical profile binds the paired measurements an axis assessment needs (for example serum ACTH and cortisol) to LOINC codes and the named deficiency states to SNOMED CT; the profile selects the codes [S4, moderate].

## 8. Physiological exemplar
In the hypothalamic-pituitary-adrenal axis, hypothalamic CRH drives pituitary ACTH, which drives adrenal cortisol, and cortisol feeds back negatively on hypothalamus and pituitary; in haemorrhage and sepsis the axis is activated and cortisol rises, supporting vascular responsiveness to catecholamines [S1, high] [S2, moderate]. Paired levels localise the fault: low cortisol with high ACTH indicates primary adrenal failure, while low cortisol with low or normal ACTH indicates a pituitary or hypothalamic cause [S3, high].

## 9. Failure and pathophysiology
Failure at the target tier (primary), the relay tier (secondary) or the top tier (tertiary); autonomous secretion escaping feedback; and suppression by exogenous messenger, where abrupt withdrawal leaves a deficient axis [S3, high]. Reasoning fails when a single level is interpreted without its pair, which cannot distinguish tiers [S3, high].

## 10. Observables and measurement
Paired upstream and downstream concentrations with timing, and dynamic tests (for example ACTH stimulation) that probe the tier in question [S3, high]. Diurnal variation and pulsatility require declared sampling times (A02) [S1, high].

## 11. Temporal behaviour
Tier latencies run from minutes (ACTH to cortisol) to hours (thyroid hormone effects); feedback loops have their own delays, which produce rhythms and pulsatility; recovery of a suppressed axis takes weeks to months [S1, moderate] [S3, moderate].

## 12. Clinical reasoning use
Question: which tier of the axis is at fault, and is the axis suppressed by treatment? Ignoring the structure produces replacement without localisation, and abrupt withdrawal of an exogenous messenger from a suppressed axis [S3, high].

## 13. Intervention and pharmacological evidence
Glucocorticoid replacement in adrenal insufficiency, with stress dosing for illness and surgery, is recommended by clinical practice guideline [Evidence: guideline] [S3, high]. Tapering rather than abrupt withdrawal after prolonged suppressive therapy is standard to allow axis recovery [Evidence: expert consensus] [S3, high].

## 14. Non-biological realization
A hierarchical control chain, planner to relay to executor, where each tier amplifies its input and the chain is regulated by feedback from the executor's output [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
For tiers i = 1..n with outputs y_i: dy_i/dt = f_i(y_{i−1}, y_n) − k_i·y_i, where dependence on y_n is the negative feedback term; overall open-loop amplification is the product of tier gains, and the feedback loop gain is that product times the feedback sensitivity. [authoring judgment]

## 16. Parameters and ranges
- number of secreting tiers in a classic endocrine axis | n_tiers | 3 | count | [S1, high]
- time to measurable cortisol rise after an ACTH stimulus | t_ACTH_cort | about 30 to 60 | min | [S3, moderate]

## 17. Computational realization
An axis object `{tiers[{emitter, messenger, level, sample_time}], effector, feedback_targets}` with a localisation function over paired levels. RT05 refuses a tier diagnosis from a single unpaired level; RT07 runs the localisation; RT11 flags exogenous messenger exposure that would suppress the axis. [authoring judgment]

## 18. Predicate roles
No predicate names Signalling axis in its source basis. Axis localisation supplies the mechanism identification that P018 MechanismMatched requires before replacement is called matched to the fault [S5, high]. [authoring judgment]

## 19. Executable check
`validate_axis(a)` refuses an axis with fewer than two tiers or no feedback path, refuses a tier-level diagnosis from an unpaired level, and refuses abrupt discontinuation of an exogenous messenger where declared exposure exceeds the suppression threshold.

## 20. Falsifier
If removing the declared upper tier left the next tier's secretion unchanged, the serial drive claimed for that link does not exist and the axis structure is wrong.

## 21. Competency questions
- Which tier of this axis is failing, given the paired levels?
- Is the axis currently suppressed by an administered messenger?

## 22. Axiom bindings
- A01 Contextualized identity: the axis is declared as a named subsystem with ordered tiers.
- A02 State-time binding: levels are time-indexed, including diurnal phase.
- A37 Multi-scale consistency: tier-level secretion and organism-level effect are linked through the declared chain.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; pituitary and adrenocortical hormone chapters; edition and page to confirm.
- S2: Annane D, Pastores SM et al., 2017, Guidelines for the diagnosis and management of critical illness-related corticosteroid insufficiency, Intensive Care Medicine 43(12):1751 to 1763.
- S3: Bornstein SR et al., 2016, Diagnosis and treatment of primary adrenal insufficiency: an Endocrine Society clinical practice guideline, Journal of Clinical Endocrinology and Metabolism 101(2):364 to 389.
- S4: LOINC, https://loinc.org, and SNOMED CT, https://www.snomed.org; specific codes to confirm per profile.
- S5: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P018.

## 24. Known gaps and limitations
The definition requires feedback closure, which excludes open serial chains that clinicians still call axes (for example parts of the brain-gut axis); those fall under Cascade BCSO:0091 instead. "Tier" is not a class in this release, so tier order is an attribute rather than a modelled relation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
