---
id: BCSO:0644
label: Inverted-U modulation
module: M22
parent: BCSO:0547
constraints: A02, A39, A56
predicates: none
links:
  - BCSOR:007 BCSO:0025 | the ordinate of the relation is a declared functional performance measure
  - BCSOR:007 BCSO:0630 | arousal level is the classical abscissa of the relation
  - BCSOR:026 BCSO:0633 | the level-to-performance effect is mediated by a modulatory signal at its receivers
  - BCSOR:025 BCSO:0152 | the descending limb contributes an upper bound to a modulator's therapeutic window
---
# BCSO:0644 Inverted-U modulation

## 1. Identity
ID BCSO:0644, label Inverted-U modulation, module M22 Signalling & Neuromodulation, parent BCSO:0547 Non-monotonic dose-response (RC-3.0 draft addition, Tier 2).
Definition: "Non-monotonic relation in which performance rises then falls as modulatory signal level increases beyond an optimum."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a declared relation between a modulator level and a performance measure, with one interior maximum. Parent BCSO:0547 fits where the abscissa is a dose or concentration; where it is an endogenous level the parent fits by extension. [authoring judgment]

## 3. Scope and distinctions
An instance names modulator, receiver system, performance measure and the estimated optimum, for example working-memory accuracy as a function of prefrontal catecholamine signalling.
- Non-monotonic dose-response BCSO:0547 (parent): any sign change of slope, U-shaped included. This class requires rise then fall of performance.
- Hormesis BCSO:0334: low-dose benefit of an agent harmful at high dose, framed through adaptive stress responses.
- Gain modulation BCSO:0631: a mechanism that can generate the shape, not the shape itself.

## 4. Necessary conditions
- Performance rises with level below an optimum and falls above it.
- A stated performance measure and a stated modulator variable; without both, the shape is untestable.

## 5. Required attributes
- `modulator_ref`, `performance_measure`, `optimum` with uncertainty, `individual baseline position`, `task demand`, `time` (A02).

## 6. Connections
- is_a BCSO:0547 Non-monotonic dose-response (parent).
- has state variable (BCSOR:007) BCSO:0025 Functional performance: the measured output.
- has state variable (BCSOR:007) BCSO:0630 Arousal state: the Yerkes-Dodson abscissa.
- mediated by (BCSOR:026) BCSO:0633 Modulatory signal: the signal whose level moves along the curve.
- contributes to (BCSOR:025) BCSO:0152 Therapeutic window: beyond the optimum, more modulator worsens the targeted function.

## 7. Domain profile bindings
Not warranted: the class is a curve shape shared across modulators and tasks, and no clinical terminology codes curve shapes.

## 8. Physiological exemplar
Prefrontal cortical function depends non-monotonically on catecholamine signalling: moderate noradrenergic alpha-2A and dopaminergic D1 stimulation supports working memory, whereas the high catecholamine release of acute stress impairs it [S1, high]. In humans, dopaminergic drug effects on working memory depend on baseline: low performers improve and high performers may worsen [S2, moderate]. The original experiments related stimulus strength to habit formation in mice [S3, moderate].

## 9. Failure and pathophysiology
Below the optimum, processing is noisy and inattentive; above it, performance degrades despite a stronger signal [S1, high]. Reasoning fails when worsening performance prompts further escalation of the modulator, or when a group-average optimum is applied to an individual of unknown baseline [S2, moderate].

## 10. Observables and measurement
Performance (accuracy, reaction time, error rate) sampled at three or more modulator levels, preferably within individual, with the optimum fitted and reported with uncertainty [S2, moderate].

## 11. Temporal behaviour
The optimum is not fixed: task difficulty, fatigue, time of day and chronic exposure shift it, so position on the curve must be re-estimated rather than assumed [S1, moderate].

## 12. Clinical reasoning use
Question: is this patient below or above the optimum for the function being treated? Ignoring the shape converts a dose increase into a predictable harm, and converts an apparent treatment failure into a stop rather than a reduction [S2, moderate]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Baseline-dependent effects of dopaminergic agents on human working memory are reported in controlled studies [Evidence: RCT] [S2, moderate]. Alpha-2A agonism improving prefrontal function in animal work supports a mechanistic account of the ascending limb [Evidence: mechanistic] [S1, moderate].

## 14. Non-biological realization
A hyperparameter optimum: performance falls off on both sides of the best softmax temperature or learning rate, found by sweep rather than by monotone search [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
P(m) with P'(m) greater than 0 for m below m*, P'(m) less than 0 for m above m*, and P''(m*) less than 0. Two usable forms: a quadratic P = P_max − k(m − m*)^2, or a difference of saturating terms P = E1·m/(m + K1) − E2·m^n/(m^n + K2^n) with K2 greater than K1.

## 16. Parameters and ranges
- modulator level at peak performance | m_opt | task-, agent- and individual-specific | modulator-specific unit | [authoring judgment]
- quadratic curvature of the descending and ascending limbs | k_IU | above 0 | performance unit per squared modulator unit | [authoring judgment]

## 17. Computational realization
A curve object `{modulator, measure, m_opt, k, baseline_position}` attached to a modulatory channel, read before any dose change. RT07 predicts the sign of the next dose step from the stored position; RT05 refuses a monotone extrapolation past the declared optimum. [authoring judgment]

## 18. Predicate roles
No predicate names Inverted-U modulation in its source basis. Deterioration after escalation past the optimum is a reason for P017 ReassessmentRequired [S4, high]. [authoring judgment]

## 19. Executable check
`validate_inverted_u(curve)` refuses a curve with no interior maximum in the sampled range, refuses the shape claim from only two levels, and refuses an individual prediction with no declared baseline position.

## 20. Falsifier
If performance rose monotonically across the whole tolerated range of the declared modulator in the declared task, with no decline at the top, the inverted-U claim for that pairing is wrong.

## 21. Competency questions
- Where on the curve is this individual now?
- Will the next increase in modulator level help or harm the measured function?

## 22. Axiom bindings
- A02 State-time binding: position on the curve is time- and state-dependent.
- A39 Model-error allowance: the optimum is an estimate, and the quadratic form may misstate the true shape.
- A56 Regime awareness: the sign of the dose effect differs on either side of the optimum.

## 23. Source register
- S1: Arnsten AFT, 2009, Stress signalling pathways that impair prefrontal cortex structure and function, Nature Reviews Neuroscience 10(6):410 to 422.
- S2: Cools R, D'Esposito M, 2011, Inverted-U-shaped dopamine actions on human working memory and cognitive control, Biological Psychiatry 69(12):e113 to e125.
- S3: Yerkes RM, Dodson JD, 1908, The relation of strength of stimulus to rapidity of habit-formation, Journal of Comparative Neurology and Psychology 18:459 to 482.
- S4: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P017.

## 24. Known gaps and limitations
The parent is a dose-response class while the definition's abscissa is a modulatory signal level, which is often endogenous and not a dose; the subsumption is by extension. Human evidence for the shape is mixed and partly post hoc, so the record grades it moderate. A relation "has optimum at" would let the optimum be an explicit node rather than an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
