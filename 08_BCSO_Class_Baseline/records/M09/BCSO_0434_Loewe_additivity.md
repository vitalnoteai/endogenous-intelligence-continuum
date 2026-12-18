---
id: BCSO:0434
label: Loewe additivity
module: M09
parent: BCSO:0414
constraints: A14, A31, A34, A43
predicates: none
links:
  - BCSOR:103 BCSO:0407 | is about: it is the null against which a pharmacodynamic interaction between agents sharing a mechanism is judged
  - BCSOR:101 BCSO:0520 | derived from: the equi-effective doses it needs are read off each agent's own concentration-response relationship
  - BCSOR:066 BCSO:0213 | has boundary condition: dose equivalence requires a shared mechanism and a common attainable maximal effect
  - BCSOR:033 BCSO:0429 | the two standard nulls can classify the same data differently, so the choice between them must be made from mechanism before the data are seen
  - BCSOR:103 BCSO:0410 | is about: the finding of additivity is defined as agreement with this prediction within a declared tolerance
---
# BCSO:0434 Loewe additivity

## 1. Identity
ID BCSO:0434, label Loewe additivity, module M09 Intervention & Treatment Logic, release parent BCSO:0414 Combination reference model, tier 3.
Release definition (RC-3.0 draft): "A reference model assuming agents act as dilutions of one another, so summed dose fractions relative to equi-effective doses equal one."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a named combination reference model with a formula, assumptions and a geometric representation, the isobologram. The parent Combination reference model BCSO:0414 fits. The sham-combination requirement, that an agent combined with a dilution of itself must come out exactly additive, is the self-consistency property that makes this the reference null rather than one option among many [S3, high]. [authoring judgment]

## 3. Scope and distinctions
An instance names the agents, the effect level x at which the comparison is made, the equi-effective doses D_A(x) and D_B(x) of each agent alone, the doses combined, and the resulting combination index CI = d_A/D_A(x) + d_B/D_B(x), which equals 1 under the null [S2, high] [S3, high] [S6, moderate].
- Combination reference model BCSO:0414: the parent class. This is the dose-equivalence null specifically.
- Bliss independence BCSO:0429: the independent-action null, on a bounded fractional scale. It asks a different question and can disagree.
- Additivity BCSO:0410: the finding that a combination matches the null within tolerance; this class is the yardstick.
- Synergy BCSO:0427 (CI below 1) and Sub-additivity BCSO:0426 (CI above 1): departures.
- Pharmacological antagonism BCSO:0551: a receptor-level mechanism. A combination index above 1 is a measurement against a null, not a receptor mechanism, and the two must not be conflated.
- Potentiation BCSO:0423: one agent has no effect alone, so it has no equi-effective dose and the isobole is undefined. Loewe cannot be applied to a potentiation claim.

## 4. Necessary conditions
- Two or more agents, each with a measurable effect on the same endpoint alone, so an equi-effective dose exists for each at the chosen effect level.
- An effect level attainable by every member: a partial agonist cannot reach a full agonist's effect level, and above its maximum the isobole does not exist [S3, high].
- A monotone dose-effect relationship for each agent over the range used.
- A declared tolerance or interval on the combination index, since CI is an estimate.

## 5. Required attributes
- `agents[]` with doses and dose ratio, `endpoint`, `effect_level` x, `D_equieffective[]` with uncertainty, `CI` with interval, `isobole_points[]`, `mechanism_shared_justification`, `hill_parameters[]`, `version`.

## 6. Connections
- is_a BCSO:0414 Combination reference model (release parent, M09).
- is about (BCSOR:103) BCSO:0407 Pharmacodynamic interaction: this is the null for agents sharing a mechanism.
- derived from (BCSOR:101) BCSO:0520 Concentration-response relationship: equi-effective doses are inverted from the single-agent curves.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: a shared mechanism, a common attainable maximum, and monotone curves.
- conflicts with (BCSOR:033) BCSO:0429 Bliss independence: the two nulls can return different verdicts on one dataset.
- is about (BCSOR:103) BCSO:0410 Additivity: the finding of additivity is agreement with this prediction.
- Incoming: Synergy BCSO:0427 and Sub-additivity BCSO:0426 are departures from a declared null, of which this is one; Combination reference model BCSO:0414 names it as an instance.

## 7. Domain profile bindings
Not warranted: an isobolographic null is an analytic method of pharmacology with no terminology code; a profile records only which null a combination claim cites.

## 8. Physiological exemplar
Two agents acting at the same receptor are the natural Loewe case. Noradrenaline and phenylephrine both raise vascular tone through alpha-1 adrenoceptor agonism, so each can be treated as a dilution of the other on the vasoconstriction endpoint and the expected combination is additive by dose equivalence, not supra-additive [S5, high] [authoring judgment]. The sham combination makes the requirement concrete: half of a noradrenaline dose that raises mean arterial pressure to a target, plus half again, must be read as additive by any admissible null, and a model that calls it synergistic is thereby refuted [S3, high]. Isobolographic analysis is standard in analgesia research, where opioid and non-opioid pairs are compared against the additive isobole at the 50 percent effect level [S4, moderate].

## 9. Failure and pathophysiology
The model fails when the agents' maxima differ, when either acts by an unrelated mechanism, and when a curve is non-monotone, as with the non-monotonic dose-response BCSO:0547, since the inverse D(x) is then not unique [S3, high]. It fails in practice when the combination index is reported without an interval, because CI is a ratio of fitted quantities with substantial uncertainty [S6, moderate]. Reasoning fails when a combination index below 1 on a toxic endpoint is reported as a benefit, and when an index measured at one dose ratio is generalized to another [S3, high] [authoring judgment].

## 10. Observables and measurement
Inputs are equi-effective doses at a declared effect level, read from fitted single-agent curves; the output is the additive isobole, a straight line between D_A(x) and D_B(x) on dose axes, and the combination index of the observed combination, with points below the line read as more than additive [S2, high] [S3, high] [S6, moderate].

## 11. Temporal behaviour
The isobole is defined at the time point and exposure duration at which the single-agent doses were equi-effective. For agents with different time courses, dose equivalence must be established at matched effect-site exposure, otherwise the index measures the overlap of two time courses rather than an interaction [authoring judgment].

## 12. Clinical reasoning use
Question: for two agents working on the same lever, what joint effect follows from dose equivalence alone? The error from ignoring the class is treating a combination of two agents with the same mechanism as a new mechanism, which licenses an unjustified claim of synergy and an unjustified dose; the release row's why_needed, that this is the standard null for agents sharing a mechanism and the basis of isoboles, holds [S1, high].

## 13. Intervention and pharmacological evidence
Dose equivalence is the self-consistent null because it alone satisfies the sham-combination requirement, and a null that fails that requirement cannot be used to claim synergy [Evidence: mechanistic] [S3, high]. Isobolographic and combination-index methods are the established analytic tools for shared-mechanism combinations in analgesia and oncology pharmacology [Evidence: observational] [S4, moderate] [S6, moderate]. In shock, adding a second alpha-1 agonist to noradrenaline has no mechanistic rationale beyond dose equivalence; a second receptor system, such as vasopressin V1, is preferred when noradrenaline requirements are high [Evidence: guideline] [S7, high].

## 14. Non-biological realization
Two interventions acting on the same lever of a system, substitutable in intensity, as the release row's translation note puts it: adding a second cache in front of an existing one, or two rate limits on the same queue. The expected joint effect follows from the summed fraction of each one's equi-effective setting, and a claim that the pair does more than that needs a mechanism [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
At effect level x, with single-agent dose-effect inverses D_A(x) and D_B(x), the additive isobole is the set {(d_A, d_B) : d_A/D_A(x) + d_B/D_B(x) = 1}; the combination index is CI = d_A/D_A(x) + d_B/D_B(x), equal to 1 under the null [S2, high] [S3, high] [S6, moderate]. For Hill curves, D_i(x) = EC50_i·(x/(E_max,i − x))^(1/n_i), which is defined only for x below E_max,i [S3, high]. For n agents, Σ_i d_i/D_i(x) = 1.

## 16. Parameters and ranges
- combination index under exact dose-equivalence additivity | CI | 1 | dimensionless | [S6, moderate]
- summed dose fraction defining the additive isobole | sum_dose_fraction | 1 | dimensionless | [S2, high]
- equi-effective dose of each agent at the declared effect level | D_i_x | EC50_i·(x/(E_max,i − x))^(1/n_i) | dose unit | [S3, high]
- effect level at which the isobole is commonly constructed | x_iso | 50 | percent of maximal effect | [S4, moderate]

## 17. Computational realization
A `LoeweAdditivity` implementation of the `CombinationReferenceModel` interface: stored single-agent curves, an `equieffective_dose(level)` inverse, an `isobole(level)` generator and a `combination_index(doses)` method with an interval. RT04 (type and unit checker) refuses doses in incompatible units across agents (A43); RT05 (semantic validator) refuses an isobole at an effect level above the maximum of any member, and refuses a Loewe verdict on a pair whose agents are recorded as acting at unrelated targets; RT08 (planner) may use a sub-unity combination index to lower a dose only at the dose ratio at which it was measured. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, and its output reaches the predicates only through the interaction findings and regimen safety terms that cite it.

## 19. Executable check
`loewe_isobole(curves, level)` refuses to construct an isobole when the requested effect level exceeds the maximal effect of any member, refuses when either agent has no measurable effect alone at the endpoint, which is potentiation BCSO:0423 rather than an additive combination, refuses non-monotone single-agent curves because the dose inverse is not unique, and refuses to report a combination index without an uncertainty interval.

## 20. Falsifier
If a sham combination, an agent combined with a dilution of itself under well-measured curves, yielded a combination index systematically different from 1, the implementation here would be wrong; and if two agents demonstrably sharing one target and one maximum departed systematically from the additive isobole with no second mechanism identifiable, dose equivalence would be refuted for that pair.

## 21. Competency questions
- At this effect level, what combinations of the two doses are predicted to be equi-effective?
- Is the combination index different from 1 by more than its interval, and at which dose ratio?
- Do the two agents share a mechanism and a maximum, so that dose equivalence is the right null?

## 22. Axiom bindings
- A14 Causal-claim burden: an additivity claim names the model, the effect level and the shared-mechanism assumption.
- A31 Boundary-condition obligation: unequal maxima, non-monotone curves and absent single-agent effects are declared limits.
- A34 Semantic determinacy: endpoint, effect level, doses and comparison rule are typed so an isobole is reproducible.
- A43 Unit compatibility: dose fractions are formed only from doses of compatible quantity kind and unit.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0434.
- S2: Loewe S and Muischnek H, 1926, Über Kombinationswirkungen. I. Mitteilung: Hilfsmittel der Fragestellung, Naunyn-Schmiedebergs Archiv für experimentelle Pathologie und Pharmakologie 114:313 to 326; title wording to confirm.
- S3: Berenbaum MC, 1989, What is synergy?, Pharmacological Reviews 41(2):93 to 141.
- S4: Tallarida RJ, 2001, Drug synergism: its detection and applications, Journal of Pharmacology and Experimental Therapeutics 298(3):865 to 872.
- S5: Brunton LL and Knollmann BC (editors), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapter on adrenergic agonists; edition and page to confirm.
- S6: Chou TC and Talalay P, 1984, Quantitative analysis of dose-effect relationships: the combined effects of multiple drugs or enzyme inhibitors, Advances in Enzyme Regulation 22:27 to 55.
- S7: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.

## 24. Known gaps and limitations
Release finding: the definition states the summed-dose-fraction condition but not the two conditions that make it applicable, a shared mechanism and an effect level attainable by every member; without them the isobole is undefined rather than merely approximate. Release finding: Loewe additivity and Bliss independence BCSO:0429 are siblings under BCSO:0414 with no release statement that they are mutually exclusive choices for one claim, and no relation expresses "alternative null to"; BCSOR:033 conflicts with is used as the nearest fit. The 50 percent effect level in field 16 is the conventional level at which isoboles are drawn, not a property of the model. The Chou-Talalay median-effect form of the combination index carries assumptions beyond Loewe's and is cited here only for the index itself.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
