---
id: BCSO:0645
label: Mobilization-restoration balance
module: M22
parent: System quality
constraints: A02, A03, A07, A53
predicates: none
links:
  - BCSOR:117 BCSO:0311 | quality of: the balance inheres in a two-branch counter-regulatory system such as the autonomic nervous system
  - BCSOR:019 BCSO:0062 | perturbed by: stressors such as haemorrhage shift the balance towards mobilization
  - BCSOR:025 BCSO:0070 | sustained mobilization dominance contributes to allostatic load
  - BCSOR:102 BCSO:0065 | indicator of: a measured shift towards sympathetic dominance during blood loss indicates compensation is active
---
# BCSO:0645 Mobilization-restoration balance

## 1. Identity
ID BCSO:0645, label Mobilization-restoration balance, module M22 Signalling & Neuromodulation, parent System quality (upper-level; RC-3.0 draft addition, Tier 2).
Definition: "Relative dominance of a resource-mobilising, action-preparing control branch over a conserving, restorative branch within a two-branch counter-regulatory system."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality of a system, time-indexed, inhering in a two-branch counter-regulatory arrangement. The upper-level parent System quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the system, its two branches and the measure of their relative dominance: sympathetic versus parasympathetic (vagal) control of the heart; catabolic versus anabolic hormonal balance.
- Counter-regulatory signalling BCSO:0311: the arrangement of opposing signals. This class is the quality describing which branch dominates.
- Arousal state BCSO:0630: global activation of processing systems; it correlates with, but is not the same as, autonomic balance.
- Compensation BCSO:0065: a process restoring a regulated variable; a mobilization shift is one of its signatures, not compensation itself.

## 4. Necessary conditions
- Two opposing branches act on shared targets, one mobilising and one restorative.
- Their relative influence can be compared on a stated measure. Without a measure, "balance" is a metaphor.

## 5. Required attributes
- `system_ref`, `branches` (mobilising, restorative), `measure` and its unit or index, `time` (A02), `scale` (A53), `context` (rest, exercise, haemorrhage).

## 6. Connections
- quality of (BCSOR:117) BCSO:0311 Counter-regulatory signalling: sympathetic and vagal effects on sinoatrial rate.
- perturbed by (BCSOR:019) BCSO:0062 Stressor: blood loss unloads baroreceptors, raising sympathetic and withdrawing vagal activity.
- contributes to (BCSOR:025) BCSO:0070 Allostatic load: chronic stress-axis and sympathetic activation.
- indicator of (BCSOR:102) BCSO:0065 Compensation: a sympathetic shift during haemorrhage indicates active compensation, with the caveat of A03.

## 7. Domain profile bindings
Not warranted: no clinical code names autonomic or catabolic balance as such; its measures (heart rate variability indices) would bind in a cardiology profile.

## 8. Physiological exemplar
In compensated haemorrhage, baroreceptor unloading increases sympathetic outflow and withdraws vagal tone, raising heart rate, contractility and vascular resistance; at larger losses (around 30 per cent) a sympathoinhibitory, vagally mediated phase can appear, with falling heart rate and blood pressure, so a slowing heart rate there is decompensation, not restored balance [S1, high] [S2, moderate].

## 9. Failure and pathophysiology
Sustained mobilization dominance (chronic stress, heart failure) is associated with adverse outcomes and allostatic load; failure of the mobilising branch (autonomic failure, beta-blockade) removes compensation for blood loss [S1, high] [S3, moderate]. Reasoning fails when a falling heart rate in severe haemorrhage is read as a return towards restorative balance [S2, moderate].

## 10. Observables and measurement
Heart rate variability: high-frequency power (0.15 to 0.4 Hz) reflects vagal modulation; low-frequency power (0.04 to 0.15 Hz) reflects mixed influences, and the LF/HF ratio is not a valid index of sympathovagal balance [S4, high] [S5, moderate]. Plasma noradrenaline, muscle sympathetic nerve activity and baroreflex sensitivity add evidence [S1, moderate].

## 11. Temporal behaviour
Vagal effects on heart rate act within a beat; sympathetic effects within seconds; hormonal catabolic shifts over hours [S1, high]. Balance can reverse abruptly at decompensation [S2, moderate].

## 12. Clinical reasoning use
Question: which branch dominates now, and is the shift appropriate to the challenge? The error from ignoring the class is reading heart rate alone as mobilization effort: a beta-blocked patient cannot raise rate, and a bleeding patient past phase II slows [S2, moderate]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Beta-blockers blunt the cardiac arm of mobilization, masking tachycardia and shock index as signs of compensation [Evidence: mechanistic] [S6, high]. Atropine removes vagal restraint of heart rate [Evidence: mechanistic] [S6, high].

## 14. Non-biological realization
Balance between a performance or exploit mode that spends compute and a maintenance mode for consolidation, repair and replay, expressed as the share of resources each receives [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
B(t) = (u_m(t) − u_r(t)) / (u_m(t) + u_r(t)) in [−1, 1], where u_m and u_r are normalised activities of the mobilising and restorative branches on a stated measure; the regulated output y = f(u_m, u_r) with ∂f/∂u_m and ∂f/∂u_r of opposite sign. [authoring judgment]

## 16. Parameters and ranges
- vagally mediated heart rate variability band | f_HF | 0.15 to 0.4 | Hz | [S4, high]
- low-frequency heart rate variability band | f_LF | 0.04 to 0.15 | Hz | [S4, high]
- normalised balance index | B_mr | −1 to 1 | dimensionless | [authoring judgment]

## 17. Computational realization
A time series `{system, measure, B(t), context}` derived from branch indicators. RT07 uses B with phase context to separate compensation from decompensation; RT05 refuses an LF/HF-only balance claim and refuses a balance claim without a declared measure. [authoring judgment]

## 18. Predicate roles
No predicate names Mobilization-restoration balance in its source basis. A mobilization shift is supporting evidence for CompensationActive in P002 Compensated, and an abrupt reversal during ongoing loss supports P004 Decompensated [S7, high]. [authoring judgment]

## 19. Executable check
`validate_balance(b)` refuses an instance with no declared measure or branches, refuses LF/HF ratio as sole evidence of sympathovagal balance, and refuses reading a falling heart rate during ongoing haemorrhage as restorative recovery.

## 20. Falsifier
If selective blockade of the declared mobilising branch left the measured balance index unchanged during the stressor, the index does not measure that branch's dominance.

## 21. Competency questions
- Which branch dominates, by what measure, and in which context?
- Does a falling heart rate here mean recovery or decompensation?

## 22. Axiom bindings
- A02 State-time binding: balance is a time-indexed quality.
- A03 Observation-state separation: HRV indices are evidence about branch activity, not the activity.
- A07 Compensation distinction: a mobilization shift is a signature of compensation, not compensation itself.
- A53 Scale binding: balance is declared for a named organ or system.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; autonomic nervous system and circulatory shock chapters; edition and page to confirm.
- S2: Schadt JC, Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318.
- S3: McEwen BS, 1998, Protective and damaging effects of stress mediators, New England Journal of Medicine 338(3):171 to 179.
- S4: Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology, 1996, Heart rate variability: standards of measurement, physiological interpretation and clinical use, Circulation 93(5):1043 to 1065.
- S5: Billman GE, 2013, The LF/HF ratio does not accurately measure cardiac sympatho-vagal balance, Frontiers in Physiology 4:26.
- S6: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenergic antagonist and muscarinic antagonist chapters; edition and page to confirm.
- S7: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P002 and P004.

## 24. Known gaps and limitations
The two branches are not simple opposites: sympathetic and vagal activity can rise together, so a single balance number loses information. The parent is an upper-level label rather than a BCSO class, so the graph reaches it only through links. The "indicator of" link is made from the quality, while strictly a measured index is the indicator.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
