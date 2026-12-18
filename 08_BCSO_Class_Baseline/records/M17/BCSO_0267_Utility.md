---
id: BCSO:0267
label: Utility
module: M17
parent: Information content entity
constraints: A34, A38, A52
predicates: none
links:
  - BCSOR:080 BCSO:0243 | has scale: a utility is declared on an ordinal or interval scale, which limits the arithmetic allowed
  - BCSOR:095 BCSO:0277 | aggregated by: a multi-attribute utility combines single-attribute utilities by a declared rule
  - BCSOR:032 BCSO:0104 | has uncertainty: elicited utilities vary with method and respondent
  - BCSOR:031 BCSO:0109 | has provenance: whose preferences were elicited, by which method, and when
  - BCSOR:064 BCSO:0268 | maps to: a utility can be restated as a loss by negation or regret under a declared mapping
---
# BCSO:0267 Utility

## 1. Identity
ID BCSO:0267, label Utility, module M17 Decision, Objective & Value Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A declared numerical or ordered representation of preference over outcomes or trajectories for a stated decision context."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a representation of preference, not the preference itself and not a property of the outcome. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance assigns numbers or ranks to outcomes or trajectories for a stated decision context, with a declared scale and source. A health-state utility of 0.7 for life after a major amputation, elicited by time trade-off, is one.
- Preference BCSO:0271: the ordering or choice itself. Utility represents it; a preference maps to a utility only when the representation axioms hold (completeness, transitivity and, for expected utility, continuity and independence).
- Loss BCSO:0268: the same kind of object oriented to undesirable consequence or decision error. Under a declared mapping, loss is negative utility or regret.
- Benefit BCSO:0269: an assessment of favorable consequence against a comparator; a benefit may be valued in utility units but is not a utility.
- Objective BCSO:0266: what is pursued. A utility is one way of making several objectives comparable, and is not value-neutral when it does so (A52).

## 4. Necessary conditions
- A set of outcomes or trajectories being valued.
- A declared scale: ordinal or interval (and its anchors).
- A stated decision context and source of the preferences represented. Without a source, the numbers are not utilities of anyone.

## 5. Required attributes
- `outcome_set_ref`, `values`, `scale` (ordinal or interval) and anchors, `elicitation_method`, `source` (person, population or policy), `context_ref`, `uncertainty`, `aggregation_rule_ref` when multi-attribute, `time`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has scale (BCSOR:080) BCSO:0243 Measurement scale: health-state utilities are on an interval scale anchored at dead = 0 and full health = 1; ordinal utilities allow only comparison.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: an additive or multiplicative multi-attribute utility function over survival, function and burden of treatment.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: standard gamble and time trade-off give different values for the same state.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: patient, proxy or population tariff, method, date.
- maps to (BCSOR:064) BCSO:0268 Loss: L(a, θ) = max U − U(a, θ) as regret, or L = −U.
- Incoming: Preference BCSO:0271 maps to it; Benefit BCSO:0269 and Value of information BCSO:0275 link here with has utility (BCSOR:089).

## 7. Domain profile bindings
Not warranted: no clinical terminology codes a utility representation as such; health-state valuation instruments are methods, not concept codes.

## 8. Physiological exemplar
After major haemorrhage, the outcomes being valued are death, survival with severe disability (for example hypoxic brain injury or limb loss), and survival with full function. Health-state utilities place death at 0 and full health at 1, and some states can be valued below 0, as worse than death [S1, high]. A patient who values independence highly may rank survival with severe disability near or below death; that ranking changes which resuscitation strategy has the highest expected utility. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning about utility fails in recognizable ways: treating ordinal ranks as interval numbers and averaging them; scaling one person's utilities to another's; treating a population tariff as the patient's own preference; and presenting a single expected-utility score as neutral when it encodes contested weights (A52) [S2, high] [S3, high]. Observed choices also depart from expected utility (loss aversion, probability weighting), so elicited utilities depend on framing [S4, high].

## 10. Observables and measurement
Utilities are elicited, not measured physically: standard gamble (indifference probability), time trade-off (indifferent years in full health), visual analogue scale, or a population tariff for a descriptive instrument [S1, high]. Units: dimensionless on a declared scale. Different methods give systematically different values for the same state [S1, high].

## 11. Temporal behaviour
Utilities drift: patients adapt to disability and often value a state more highly after living in it than they predicted beforehand [S4, moderate]. A utility therefore carries an elicitation time and should be refreshed when the decision context changes. [authoring judgment]

## 12. Clinical reasoning use
Question: how much does each possible outcome matter to the person or policy on whose behalf the decision is made? The error from ignoring the class is choosing the option with the best survival probability when the patient values function over length of life, or the reverse. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: utility is a representation of preference, and no drug or procedure acts on it directly.

## 14. Non-biological realization
The reward function of a reinforcement-learning agent, or the expected-revenue score used to rank offers in a recommender. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A function U: Ω → ℝ (interval) or a weak order ≽ on Ω (ordinal), with Ω the set of outcomes or trajectories. Under the von Neumann–Morgenstern axioms, preferences over lotteries are represented by expected utility E_p[U], and U is unique up to a positive affine transformation; an ordinal utility is unique only up to a strictly increasing transformation [S2, high]. A multi-attribute utility has the additive form U(x_1, …, x_n) = Σ w_i u_i(x_i) only under additive independence; mutual utility independence alone gives the multiplicative form [S3, high].

## 16. Parameters and ranges
- utility anchor for dead | U_dead | 0 | dimensionless | [S1, high]
- utility anchor for full health | U_full | 1 | dimensionless | [S1, high]
- admissible range for states worse than death | U_wtd | below 0 | dimensionless | [S1, high]

## 17. Computational realization
A `Utility` object: outcome set, value table or function, scale type, anchors, source and provenance, uncertainty. RT05 reads it when ranking options by expected utility; the runtime refuses interval arithmetic (means, expectations) on an ordinal utility, and refuses to combine utilities from different sources without a declared aggregation rule and authority (A52). RT12 stores the version used for each decision. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names utility in its source basis or takes it directly as an argument.

## 19. Executable check
`validate_utility(u)` confirms a scale type, anchors, source and context. It refuses expected-utility computation on an ordinal utility, refuses a utility with no declared source, and refuses a multi-attribute utility with no aggregation rule.

## 20. Falsifier
If, for a decision maker whose choices satisfy the representation axioms, the option with the highest elicited expected utility were repeatedly rejected on reflection with no change in information, the elicited utility would not represent that person's preference.

## 21. Competency questions
- Whose preferences does this utility represent, elicited how and when?
- Is the scale ordinal or interval, and is an expectation over it meaningful?
- Which aggregation rule combined the attributes, and who authorized its weights?

## 22. Axiom bindings
- A34 Semantic determinacy: a utility must declare its value domain and scale for deterministic validation.
- A38 Goal plurality: a utility over several objectives is one declared trade-off, not an assumed single objective.
- A52 Value plurality: a single utility score is not value-neutral unless the aggregation rule and authority are explicit.

## 23. Source register
- S1: Drummond MF, Sculpher MJ, Claxton K, Stoddart GL and Torrance GW, Methods for the Economic Evaluation of Health Care Programmes, 4th edition, 2015, Oxford University Press, chapter on measuring and valuing effects (chapter/page not verified); bibliographic details not web-verified on 2026-12-18 (search budget exhausted); flagged for a later check.
- S2: von Neumann J and Morgenstern O, Theory of Games and Economic Behavior, 2nd edition, 1947, Princeton University Press; 60th anniversary edition 2007, doi:10.1515/9781400829460 (page not verified; the 1947 date of the 2nd edition was not separately web-checked); verified 2026-12-18.
- S3: Keeney RL and Raiffa H, 1976, Decisions with Multiple Objectives: Preferences and Value Tradeoffs, Wiley, New York; reissued by Cambridge University Press, 1993, doi:10.1017/CBO9781139174084 (chapter/page not verified); verified 2026-12-18.
- S4: Kahneman D and Tversky A, 1979, Prospect theory: an analysis of decision under risk, Econometrica 47(2):263 to 291.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): there is no relation "represents" from a utility to the preference it represents; the link runs the other way, from Preference BCSO:0271 with maps to (BCSOR:064), a translation relation used here outside its translation family. BCSOR:089 has utility is restricted to outcomes and options, so a utility cannot point back to the decision context it was declared for except through attributes. Adaptation to disability is a known source of disagreement between predicted and experienced utility, and no field captures it beyond the time stamp.
Source check 2026-12-18: field 15 said the additive multi-attribute utility holds under mutual preferential and utility independence; in Keeney and Raiffa (S3) the additive form needs additive independence, and mutual utility independence gives the multiplicative form, so the sentence was corrected.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
