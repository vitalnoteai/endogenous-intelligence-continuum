---
id: BCSO:0547
label: Non-monotonic dose-response
module: M20
parent: BCSO:0520
constraints: A01, A31, A42, A45, A56
predicates: none
links:
  - BCSOR:101 BCSO:0097 | derived from: the curve is fitted from measurement records spanning a range wide enough to show the sign change
  - BCSOR:103 BCSO:0148 | is about: it describes the observed response of one system across that whole range
  - BCSOR:066 BCSO:0213 | has boundary condition: a monotonic reading holds only inside a declared sub-range, which must be stated
  - BCSOR:025 BCSO:0152 | contributes to: the descending limb gives the therapeutic window an upper edge of lost benefit, not only of toxicity
  - BCSOR:018 BCSO:0409 | constrained by: a titration rule that assumes more is more cannot be used on a curve whose slope changes sign
---
# BCSO:0547 Non-monotonic dose-response

## 1. Identity
ID BCSO:0547, label Non-monotonic dose-response, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0520 Concentration-response relationship.
Frozen definition: "A concentration-response relationship whose slope changes sign within the studied range, giving U-shaped, inverted-U or biphasic curves."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
An information content entity: a fitted or asserted function, a subclass of Concentration-response relationship BCSO:0520 individuated by a property of its shape. The property is relative to a range, which is why the definition says "within the studied range"; a curve is not non-monotonic in itself, it is non-monotonic over an interval that was actually examined. [authoring judgment]

## 3. Scope and distinctions
An instance is one curve with a turning point: the inverted-U relation between noradrenergic or dopaminergic tone and working memory or attentional performance [S1, moderate]; hormesis, in which a low dose of a stressor improves a function that a high dose impairs [S2, moderate]; a biphasic vascular response where an agonist recruits opposing receptor populations with different affinities at different concentrations [S3, high].
- Concentration-response relationship BCSO:0520: the parent and the monotonic sigmoid default. The subclass exists because the default is an assumption, and a record that does not state the range over which it was checked is asserting monotonicity without evidence.
- Hormesis BCSO:0334 and Inverted-U modulation BCSO:0644: subclasses in this release, in M05 and M22. Hormesis is the biphasic response to a stressor; inverted-U modulation is the neuromodulatory case. Both inherit this class's requirements and add their own mechanism.
- Quantal dose-response relationship BCSO:0556: the proportion of a population responding. A quantal curve is cumulative and therefore monotonic by construction, so a non-monotonic quantal curve is evidence of a mixture of populations or endpoints rather than of a non-monotonic mechanism.
- Therapeutic window BCSO:0152: the range of acceptable benefit against harm. A non-monotonic curve puts an upper edge on the window that is not a toxicity edge: above the optimum, benefit itself falls.
- Saturation BCSO:0072: a plateau, not a reversal. A flat ceiling is monotonic; the distinction matters because the response to overshoot differs, with no cost on a plateau and a real cost beyond a peak.
- Partial agonism BCSO:0528: a lower ceiling, still monotonic for that agent. A partial agonist can make a mixture non-monotonic in the presence of a full agonist, which is one mechanism for a biphasic curve rather than an instance of this class.

## 4. Necessary conditions
- Concentrations or doses on both sides of a turning point, measured rather than inferred. With no observations beyond the peak, non-monotonicity is a hypothesis.
- One declared response measure throughout. A curve that is non-monotonic only because the endpoint changed across the range is an artefact (A42).
- One system and one time point or a declared time structure, since a curve assembled from different latencies can turn for temporal reasons alone.
- A stated range, because the property is range-relative (A31: the boundary condition must be declared).

## 5. Required attributes
- `agent_ref`, `response_measure` with unit, `system_ref`, `range_tested` with the number of points on each limb, `turning_point` with uncertainty, `shape` (U, inverted-U, biphasic, more complex), `candidate_mechanism` for the sign change, `time` structure of the observations, `model` used for fitting, `monotonic_subrange` if a monotonic approximation is to be used.

## 6. Connections
- is_a BCSO:0520 Concentration-response relationship (frozen parent).
- derived from (BCSOR:101) BCSO:0097 Measurement record: the sign change is an empirical claim, so the record must carry the measurements on both limbs rather than a fitted curve alone.
- is about (BCSOR:103) BCSO:0148 Observed response: what the function describes is the response actually observed in the declared system.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: a monotonic reading, including every EC50 and E_max taken from the ascending limb, is valid only inside a declared sub-range, and this link is where that limit lives.
- contributes to (BCSOR:025) BCSO:0152 Therapeutic window: the optimum is the window's upper edge where benefit falls before harm rises, which is a different kind of edge from a toxicity threshold.
- constrained by (BCSOR:018) BCSO:0409 Titration rule: a rule that increases intensity while the response is below target is unsafe on a curve past its peak, because the rule's own feedback drives it further from the optimum.
- Incoming: Concentration-response relationship BCSO:0520 names it as the case it does not cover; Hormesis BCSO:0334 and Inverted-U modulation BCSO:0644 are subclasses; Non-monotonicity is the reason Optimization process BCSO:0494 cannot assume a monotone objective in dose space.

## 7. Domain profile bindings
Not warranted: a curve shape is a property of a fitted model rather than a coded clinical observable, and no domain profile in this release carries model-shape vocabulary. [authoring judgment]

## 8. Physiological exemplar
Noradrenergic modulation of prefrontal function is the clearest biological inverted-U: too little and too much noradrenergic tone both impair working memory and attentional control, with best performance at an intermediate level, a relationship characterised across animal and human work on catecholamine modulation [S1, moderate]. The shared shock case contains an instructive near-case rather than a true one, and the record states it as such. Vasopressor titration itself is monotonic in vascular tone over the clinical range: more noradrenaline gives more vasoconstriction until the response saturates, which is a plateau and not a turn [S4, high] [S3, high]. What is non-monotonic in shock is the relationship between mean arterial pressure target and outcome, where both inadequate and excessive pressure targets carry harm, and guideline practice names an initial target of 65 mmHg rather than "as high as possible" precisely because the benefit does not rise without limit [S4, high]. That is a dose-outcome relation rather than a concentration-effect relation, a distinction this record keeps rather than blurs [authoring judgment].

## 9. Failure and pathophysiology
The characteristic failure is a control failure, not a measurement failure. A feedback rule that raises intensity while the response is below target behaves correctly on a monotone curve and pathologically past a peak, since each increment moves the system further from the optimum while the rule reads the worsening response as a reason to increase again [S5, moderate] [authoring judgment]. The second failure is inferential: parameters estimated on the ascending limb, EC50 and E_max, are meaningless beyond the turning point, so a record that reports them without the range invites extrapolation into the descending limb [S6, moderate]. The third is evidential: detecting a sign change requires points on both limbs, and standard designs with few doses, chosen on the assumption of monotonicity, cannot find one, so absence of evidence accumulates systematically [S2, moderate] [S6, moderate].

## 10. Observables and measurement
The observable is the same as for any concentration-response curve, the declared response in its own units against concentration or dose, usually on a log axis. What distinguishes this class is the design requirement: enough doses, spanning enough range, to place points on both limbs, with the turning point and its uncertainty reported [S6, moderate]. Model fitting uses a biphasic or two-component form rather than a single Hill function; reporting a single Hill fit for a non-monotonic dataset will silently discard the descending limb [S2, moderate] [S3, high]. Limits: a sign change can be produced by a mixture of two monotone mechanisms, by a change of endpoint, by toxicity to the measuring system, or by a time-course artefact, and none of these is distinguishable from the curve alone; the mechanism must be argued separately [S6, moderate] [S3, high].

## 11. Temporal behaviour
A turning point can move with time, since the two limbs often have different mechanisms with different kinetics: the descending limb of a hormetic response may reflect damage accumulating over hours while the ascending limb reflects an adaptive response within minutes [S2, moderate]. A curve is therefore a statement about one time point, and a dose that is optimal at one hour may be past the peak at six; this is the reason field 5 requires a declared time structure [S2, moderate] [authoring judgment].

## 12. Clinical reasoning use
Question: is more of this agent better, and over what range has that been checked? Where the answer is unknown, the honest record says so; where the curve turns, the decision object is an optimum rather than a maximum, and the monitoring plan must be able to detect overshoot as well as undershoot. Ignoring the class produces escalation past an optimum driven by the response itself, which is the most dangerous pattern because it is self-reinforcing [S5, moderate]. It also produces a specific documentation failure: recording a potency parameter without the range over which the relation was monotone, so that a later reader extrapolates [S6, moderate].

## 13. Intervention and pharmacological evidence
Inverted-U relationships between catecholaminergic tone and cognitive performance are supported by experimental and pharmacological work across species and are the standard account of why stimulant dose-response for cognition is not monotone [Evidence: mechanistic] [S1, moderate]. Hormetic biphasic responses are reported across a large toxicological literature, with continuing debate about their generality and about publication and design biases, so the claim is graded as observational and contested rather than as established for any given agent [Evidence: observational] [S2, moderate]. In septic shock, targeting a higher mean arterial pressure than 65 mmHg did not improve mortality in a randomised comparison and increased some harms, which is the clinical counterpart of a non-monotone dose-benefit relation at the level of a target rather than a concentration [Evidence: RCT] [S7, moderate]. Guideline practice adopts an initial target of 65 mmHg accordingly [Evidence: guideline] [S4, high].

## 14. Non-biological realization
Inverted-U regimes in training and inference: learning rate, sampling temperature, regularisation strength and context length all have an interior optimum, beyond which more of the same setting degrades the behaviour it was improving. The control lesson transfers exactly: a tuner that increases a setting while performance is below target will run away past the optimum, which is why such settings are swept rather than hill-climbed from one side. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Formally, a response function E(C) on a range [C_lo, C_hi] is non-monotonic when there exist concentrations with dE/dC of opposite sign, so there is at least one interior turning point C* with dE/dC = 0 and a sign change across it. Two standard parameterisations: a two-component additive form E(C) = E1·C^n1/(C^n1 + K1^n1) - E2·C^n2/(C^n2 + K2^n2), with the turning point arising when the opposing component has lower potency but enough magnitude, which gives the biphasic case; and a quadratic-in-log form E = a + b·logC - c·(logC)^2 with c > 0, whose optimum is at logC* = b/(2c), used as a descriptive fit for inverted-U data. The decision-relevant quantity is C* with its uncertainty, and the decision-relevant failure is that any single-component Hill fit forces c = 0 and therefore cannot represent the class at all [S3, high] [S6, moderate].

## 16. Parameters and ranges
- concentration or dose at the turning point | C_opt | agent-, response- and system-specific; must be reported with uncertainty | mol/L or dose units of the declared regimen | [S6, moderate]
- sign of the second-order term in a quadratic-in-log fit | c | positive for an inverted-U, negative for a U | dimensionless | [S6, moderate]
- half-maximal effective concentration of the ascending limb, valid only below the turning point | EC50 | fitted on the ascending limb only | mol/L | [S3, high]
- maximum of the ascending limb, which is the value at the turning point and not an asymptote | E_max | the response at C_opt | response units of the declared measure | [S3, high]
- number of dose levels needed on each limb before a sign change may be asserted | n_limb | at least 2 on each side of the turning point | count | [authoring judgment]
- initial mean arterial pressure target in septic shock, chosen because benefit does not rise without limit | MAP_target | 65 | mmHg | [S4, high]
- higher mean arterial pressure target tested against it in a randomised comparison | MAP_high | 80 to 85 | mmHg | [S7, moderate]

## 17. Computational realization
A `ConcentrationResponse` record with `shape = non_monotonic`, `{agent_ref, response_measure, system_ref, range_tested, points_per_limb, C_opt, uncertainty, model, candidate_mechanism, t}`. RT04 (type and unit checker) enforces one response measure and one unit across the whole range; RT05 (semantic validator) refuses a non-monotonic assertion with fewer than two points beyond the turning point and refuses a monotone parameter such as EC50 without its validity sub-range (A31); RT07 optimises rather than maximises in dose space, returning C_opt with uncertainty instead of a ceiling; RT10 (controller) refuses to drive a titration loop on a response channel whose curve is declared non-monotonic unless the loop has an explicit overshoot detector, since the naive rule is unstable past the peak; RT11 (monitor) watches for the overshoot signature, a worsening response following an increase in intensity. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. A declared non-monotonic curve is a boundary-condition input to P012 MappingEntitled and P015 NoSilentSemanticLoss in the translation direction, since carrying a potency parameter from the ascending limb into a target domain without its range is exactly a silent loss of a validity condition [S8, high]. It also bears on P007 ActionAdmissible, because an escalation on the descending limb is not a supportable action, and on P017 ReassessmentRequired, because a response that worsens after an increase in intensity is the signal that the operating point has crossed the optimum.

## 19. Executable check
`fit_response(points, model)` returns the shape, the turning point and the valid sub-ranges. It refuses to report a single-component Hill fit for a dataset whose residuals show a sign change, because that fit cannot represent the class; refuses to assert non-monotonicity with no points beyond the putative turning point; refuses to export EC50 or E_max from a non-monotonic curve without the sub-range in which they hold; refuses to run a monotone titration rule against a curve declared non-monotonic; and refuses to treat a plateau as a turning point.

## 20. Falsifier
If, for a curve recorded as non-monotonic, extending the measurements with the same response measure, system and time point showed a monotone relation with the apparent turn explained by measurement error, the record is wrong. At class level: if every reported sign change resolved, on investigation, into a change of endpoint, a mixture of populations or a time-course artefact, the class would describe artefacts rather than relationships, and its subclasses would need to be re-grounded. The concrete instance-level falsifier is a replication at doses above the optimum showing continued improvement.

## 21. Competency questions
- Over what range has this agent's dose-response relation been checked, and does it turn inside that range?
- Is the current operating point below or above the optimum, and what observation would distinguish the two?
- Can the titration rule in use detect overshoot, or does it increase intensity whenever the response is below target?

## 22. Axiom bindings
- A01 Contextualized identity: the shape claim holds for one agent, response, system and time point.
- A31 Boundary-condition obligation: the sub-range over which a monotone reading is valid must be declared, which is what the BCSOR:066 link carries.
- A42 Measurement determinacy: one response measure and one unit must hold across the whole range, or a sign change is an artefact of the endpoint.
- A45 Reference contextuality: the turning point is reported against the named response and preparation and does not transport by itself.
- A56 Regime awareness: the two limbs are often different regimes with different mechanisms, so behaviour must be read per regime rather than from one fitted law.

## 23. Source register
- S1: Arnsten AFT, 2009, Stress signalling pathways that impair prefrontal cortex structure and function, Nature Reviews Neuroscience 10(6):410 to 422; inverted-U relation between catecholamine tone and prefrontal function, details not re-extracted for this record.
- S2: Calabrese EJ and Baldwin LA, 2003, Toxicology rethinks its central belief, Nature 421(6924):691 to 692; hormesis as a biphasic dose-response pattern, with the generality of the claim contested.
- S3: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: BCSO-UBSRL development baseline, haemorrhage case run lesson: a control signal that behaves correctly in one regime can mislead in another, recorded for heart rate in AUTHORING_BRIEF.md and applied here by analogy to a response channel past its optimum.
- S6: Vandenberg LN et al., 2012, Hormones and endocrine-disrupting chemicals: low-dose effects and nonmonotonic dose responses, Endocrine Reviews 33(3):378 to 455; design and detection requirements for non-monotonic curves, details not re-extracted for this record.
- S7: Asfar P et al., 2014, High versus low blood-pressure target in patients with septic shock, New England Journal of Medicine 370(17):1583 to 1593 (SEPSISPAM); trial arms and outcomes not re-extracted for this record.
- S8: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P007, P012, P015 and P017.

## 24. Known gaps and limitations
Release finding: the label says "dose-response" while the definition says "concentration-response relationship" and the parent BCSO:0520 is explicitly a within-one-system graded relation. Dose-response at the level of a target or a regimen, which is where most clinical non-monotonicity appears, including the mean arterial pressure target case used in field 8, belongs to Exposure-response relationship BCSO:0582 or to an outcome relation rather than here; the record keeps that distinction and does not claim the pressure-target evidence as an instance of this class. Second finding: non-monotonicity is range-relative, which the definition states, but nothing in the release requires a curve to record the range over which it was examined, so a monotone curve and an unexamined curve are indistinguishable in the data model; field 5 and the BCSOR:066 link carry that requirement for this subclass only, and it should arguably sit on the parent. Third: the two limbs usually have different mechanisms, and the release has no way to attach a mechanism per limb; `candidate_mechanism` is a single attribute. Fourth: the self-reinforcing control failure that non-monotonicity causes is a property of the loop rather than of the curve, and the link to Titration rule BCSO:0409 is the only place it is recorded. Wanted links: a per-limb mechanism relation, which does not exist; BCSOR:001 BCSO:0334 Hormesis and BCSO:0644 Inverted-U modulation as subclasses, which the mereological relation does not express and which the parent declaration in their own rows already carries.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
