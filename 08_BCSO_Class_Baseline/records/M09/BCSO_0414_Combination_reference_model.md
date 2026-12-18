---
id: BCSO:0414
label: Combination reference model
module: M09
parent: Information content entity
constraints: A14, A31, A34, A39
predicates: none
links:
  - BCSOR:103 BCSO:0146 | is about: the model predicts what a combination would do if its members did not interact
  - BCSOR:103 BCSO:0407 | is about: in pharmacology the reference is the yardstick for pharmacodynamic interactions at unchanged exposure
  - BCSOR:101 BCSO:0520 | derived from: the prediction is computed from each agent's own concentration-response relationship on the same endpoint
  - BCSOR:066 BCSO:0213 | each reference holds only under its assumptions (Loewe: shared mechanism, constant potency ratio; Bliss: independent action on a probability scale)
---
# BCSO:0414 Combination reference model

## 1. Identity
ID BCSO:0414, label Combination reference model, module M09 Intervention & Treatment Logic, release parent Information content entity.
Release definition (RC-3.0 draft, Tier 2): "A null model predicting the joint effect of non-interacting agents, against which synergy or antagonism is judged."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a model that maps single-agent dose-response data to a predicted joint effect. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
Instances are named null models with their assumptions: Loewe additivity (dose equivalence: each agent behaves as a dilution of the other) [S2, high] [S3, high]; Bliss independence (independent probabilistic action: E_AB = E_A + E_B − E_A·E_B) [S4, high]; and response-surface models in which the null is an interaction parameter of zero [S5, high].
- Additivity BCSO:0410: the finding that a combination matches the model. The model is the yardstick; additivity is a result of measuring against it.
- Synergy BCSO:0427 and Sub-additivity BCSO:0426: departures from the model's prediction.
- Concentration-response relationship BCSO:0520: the single-agent input from which the model computes its prediction.
- Exposure-response relationship BCSO:0582: describes one agent's effect over exposure; it is not a null for combinations.
- Causal model BCSO:0117: a reference model is a causal claim of non-interaction, but a narrow one stated on one endpoint and scale.

## 4. Necessary conditions
- A named model with its formula.
- Single-agent dose-response data or fitted curves for each member, on the same endpoint and scale.
- Stated assumptions (shared versus independent mechanism, same maximal effect, effect scale bounded 0 to 1 for Bliss).
- A rule for comparing observed with predicted joint effects (tolerance, index, or interaction parameter with interval).

## 5. Required attributes
- `model_name` (Loewe, Bliss, highest single agent, response surface), `formula`, `assumptions[]`, `single_agent_curves[]` with parameters (EC50, E_max, Hill), `endpoint` and `scale`, `effect_level` for isobolograms, `comparison_rule`, `version` and source.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0146 Interaction: the model says what non-interaction would look like.
- is about (BCSOR:103) BCSO:0407 Pharmacodynamic interaction: the main pharmacological use.
- derived from (BCSOR:101) BCSO:0520 Concentration-response relationship: its prediction is computed from single-agent curves.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: Loewe needs a meaningful dose equivalence, Bliss needs independent action on a bounded probability scale.
- Incoming: Additivity BCSO:0410 satisfies it; Synergy BCSO:0427 and Sub-additivity BCSO:0426 violate it.

## 7. Domain profile bindings
Not warranted: reference models are analytic methods of pharmacology and toxicology without terminology codes; a profile only names which model it uses.

## 8. Physiological exemplar
For the shock case, two vasopressors acting through different receptors (noradrenaline at alpha-1 adrenoceptors, vasopressin at V1 receptors) would be judged under Bliss independence, while two alpha-1 agonists (noradrenaline and phenylephrine) would be judged under Loewe, because they share a mechanism and one can be treated as a dose-equivalent of the other [S3, high] [authoring judgment]. In anaesthesia, the response-surface model of Minto and colleagues fitted opioid-hypnotic pairs with an interaction term and found synergy for several pairs, showing a reference model used on clinical endpoints [S6, moderate].

## 9. Failure and pathophysiology
Reference models fail when their assumptions are false: Loewe with agents of different maximal effect (the partial agonist cannot reach the full agonist's effect level, so the isobole is undefined above it) [S3, high]; Bliss on an unbounded effect scale such as mmHg [S5, high]; and the "highest single agent" null, which labels nearly every combination synergistic [S2, high]. Reasoning fails when the model is chosen after seeing the data to obtain a synergy claim [authoring judgment].

## 10. Observables and measurement
The model consumes single-agent curves (EC50 or ED50, E_max, Hill slope) and produces predicted joint effects or an isobole; comparison uses the combination index, the isobologram or a response-surface interaction parameter with its confidence interval [S3, high] [S7, moderate] [S8, moderate].

## 11. Temporal behaviour
A reference prediction is valid at the time point at which the single-agent curves were measured. If agents have different onset times, predictions must be time-matched or built on effect-compartment concentrations [authoring judgment].

## 12. Clinical reasoning use
Question: against what null is this combination claimed to be synergistic or antagonistic? A claim with no reference cannot be checked and should not justify combination therapy or dose reduction; the why_needed draft states this well [S1, high].

## 13. Intervention and pharmacological evidence
Loewe and Bliss are the two dominant nulls; they can disagree on the same data, and the choice should follow the mechanism (shared versus independent) [Evidence: mechanistic] [S2, high] [S3, high]. Response-surface interaction models have been fitted to clinical anaesthetic drug pairs [Evidence: observational] [S6, moderate].

## 14. Non-biological realization
The baseline for judging whether two interventions on a machine-learning system interact: if a fine-tune raises task accuracy from 60 to 70 percent and a retrieval tool raises it from 60 to 75, a Bliss-style null on error rates (0.4 × 0.75 × 0.625 → expected error 0.1875, accuracy about 81 percent) is the prediction for the pair; the translation note in the release row names this use [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Loewe: for effect level x with single-agent dose-effect inverses D_A(x), D_B(x), the additive isobole is {(d_A, d_B): d_A/D_A(x) + d_B/D_B(x) = 1}; for Hill curves D_i(x) = EC50_i·(x/(E_max,i − x))^(1/n_i) [S2, high] [S3, high]. Bliss: with fractional effects f_i in [0, 1], f_AB = f_A + f_B − f_A·f_B, equivalently (1 − f_AB) = (1 − f_A)(1 − f_B) [S4, high]. Response surface (Greco): an interaction parameter α in a joint equation, α = 0 under Loewe additivity, α > 0 synergy, α < 0 antagonism [S5, high].

## 16. Parameters and ranges
- Loewe combination index under the null | CI | 1 | dimensionless | [S8, moderate]
- Bliss predicted joint fractional effect | E_AB_ref | E_A + E_B − E_A·E_B | dimensionless | [S4, high]
- Greco response-surface interaction parameter under the null | alpha_int | 0 | dimensionless | [S5, high]
- single-agent half-maximal concentration used by the model | EC50_i | agent-specific | concentration unit | [S3, high]

## 17. Computational realization
A `CombinationReferenceModel` object with name, formula, assumptions and a `predict(doses)` method over stored single-agent curves. RT05 (semantic validator) refuses a synergy or antagonism label that cites no reference model, and refuses Bliss on an unbounded scale; RT04 (type and unit checker) refuses single-agent curves on different endpoints or units (A43); RT12 (provenance and replay) pins the model version used in a combination decision. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names the combination reference model; it supplies the comparison standard for interaction findings, which reach predicates only through regimen safety terms.

## 19. Executable check
`predict_joint(model, curves, doses)` refuses Loewe when the requested effect level exceeds the maximal effect of either agent, refuses Bliss when the endpoint is not a fraction or probability in [0, 1], refuses curves measured on different endpoints, and refuses "highest single agent" as a null for a synergy claim.

## 20. Falsifier
If a sham combination (an agent with a dilution of itself) showed a systematic departure from the Loewe prediction under well-measured curves, Loewe as implemented here would be wrong; if two agents with demonstrably independent mechanisms on a probability endpoint departed systematically from Bliss with no interaction mechanism found, the independence assumption would be refuted for that endpoint.

## 21. Competency questions
- Which null model is this combination judged against, and do its assumptions hold for these agents?
- What joint effect does the model predict at the doses given?
- Would the synergy or antagonism call change under the other standard null?

## 22. Axiom bindings
- A14 Causal-claim burden: a non-interaction claim names its model and assumptions.
- A31 Boundary-condition obligation: each null states where it is invalid (unequal maxima, unbounded scale).
- A34 Semantic determinacy: formula, endpoint, scale and comparison rule are typed so predictions are reproducible.
- A39 Model-error allowance: departures can be model inadequacy rather than interaction.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0414.
- S2: Loewe S and Muischnek H, 1926, Über Kombinationswirkungen. I. Mitteilung: Hilfsmittel der Fragestellung, Naunyn-Schmiedebergs Archiv für experimentelle Pathologie und Pharmakologie 114:313 to 326; title wording to confirm.
- S3: Berenbaum MC, 1989, What is synergy?, Pharmacological Reviews 41(2):93 to 141.
- S4: Bliss CI, 1939, The toxicity of poisons applied jointly, Annals of Applied Biology 26(3):585 to 615.
- S5: Greco WR, Bravo G and Parsons JC, 1995, The search for synergy: a critical review from a response surface perspective, Pharmacological Reviews 47(2):331 to 385.
- S6: Minto CF, Schnider TW, Short TG, Gregg KM, Gentilini A and Shafer SL, 2000, Response surface model for anesthetic drug interactions, Anesthesiology 92(6):1603 to 1616.
- S7: Tallarida RJ, 2001, Drug synergism: its detection and applications, Journal of Pharmacology and Experimental Therapeutics 298(3):865 to 872.
- S8: Chou TC and Talalay P, 1984, Quantitative analysis of dose-effect relationships: the combined effects of multiple drugs or enzyme inhibitors, Advances in Enzyme Regulation 22:27 to 55.

## 24. Known gaps and limitations
Release finding: the definition says synergy "or antagonism", while the release names the antagonistic case Sub-additivity BCSO:0426 to keep it apart from receptor antagonism; the definition should say "synergy or sub-additivity". There is no relation for "judged against / reference for" between a finding and its null; Additivity, Synergy and Sub-additivity use BCSOR:106 satisfies and BCSOR:107 violates instead. The Bliss null for ML accuracy in field 14 assumes independent errors, which is rarely true. Per-model subclasses (Loewe additivity, Bliss independence) are not release classes; they are carried as attribute values here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
