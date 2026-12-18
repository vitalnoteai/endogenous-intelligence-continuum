---
id: BCSO:0429
label: Bliss independence
module: M09
parent: BCSO:0414
constraints: A14, A31, A34, A43
predicates: none
links:
  - BCSOR:103 BCSO:0407 | is about: it is the null against which a pharmacodynamic interaction between agents with distinct mechanisms is judged
  - BCSOR:101 BCSO:0520 | derived from: the predicted joint effect is computed from each agent's own concentration-response relationship on the same endpoint
  - BCSOR:066 BCSO:0213 | has boundary condition: it requires effects expressed as fractions or probabilities in the interval 0 to 1 and probabilistically independent action
  - BCSOR:033 BCSO:0434 | the two standard nulls can classify the same data differently, so the choice between them must be made from mechanism before the data are seen
  - BCSOR:112 BCSO:0113 | tests: it operationalizes the hypothesis that the members of a combination do not interact
---
# BCSO:0429 Bliss independence

## 1. Identity
ID BCSO:0429, label Bliss independence, module M09 Intervention & Treatment Logic, release parent BCSO:0414 Combination reference model, tier 3.
Release definition (RC-3.0 draft): "A reference model assuming agents act independently, so expected fractional effect is EA + EB - EA x EB."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: one named combination reference model, with a formula, assumptions and an effect scale. The parent Combination reference model BCSO:0414 fits; Bliss independence is a value of that parent's `model_name` attribute raised to a class of its own because its assumptions differ materially from those of Loewe additivity BCSO:0434. [authoring judgment]

## 3. Scope and distinctions
An instance names the agents, the endpoint, the fractional effects of each agent alone at the doses used, and the predicted joint fraction E_AB = E_A + E_B − E_A·E_B, equivalently 1 − E_AB = (1 − E_A)(1 − E_B): the probability of escaping both agents is the product of the probabilities of escaping each [S2, high] [S3, high].
- Combination reference model BCSO:0414: the parent class covering any null. This class is the independent-action null specifically.
- Loewe additivity BCSO:0434: the shared-mechanism null, built on dose equivalence rather than on probabilistic independence. The two are not special cases of each other and can disagree on the same dataset, a discrepancy known since Berenbaum's review [S3, high] [S5, moderate].
- Additivity BCSO:0410, Synergy BCSO:0427 and Sub-additivity BCSO:0426: findings measured against a null, not nulls themselves.
- "Highest single agent": a weaker null that labels nearly every effective combination as more than expected; it is not Bliss independence and should not be substituted for it [S3, high].
- A combination whose members share a target: Bliss is the wrong null, since independent action is false by construction. A Bliss prediction for two full alpha-1 agonists gives a sub-maximal prediction that no interaction explains [S3, high].

## 4. Necessary conditions
- Two or more agents, each with a measured effect alone on the same endpoint at the doses combined.
- An effect scale bounded 0 to 1 (a fraction affected, a probability, or a fractional inhibition), since the product term is only interpretable on such a scale.
- An assumption of probabilistically independent action, defended from mechanism, not from convenience.
- A stated comparison rule and tolerance against which the observed joint effect is judged.

## 5. Required attributes
- `agents[]` with doses, `endpoint`, `scale` (declared bounded fraction or probability), `E_single[]` with uncertainty, `E_predicted`, `E_observed` with uncertainty, `excess` with interval, `independence_justification`, `version`.

## 6. Connections
- is_a BCSO:0414 Combination reference model (release parent, M09).
- is about (BCSOR:103) BCSO:0407 Pharmacodynamic interaction: this is the null for agents whose mechanisms are distinct.
- derived from (BCSOR:101) BCSO:0520 Concentration-response relationship: single-agent fractional effects come from fitted curves at the doses used.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: a bounded effect scale and independent action; on an unbounded scale such as mmHg or litres per minute the formula has no meaning.
- conflicts with (BCSOR:033) BCSO:0434 Loewe additivity: the two nulls can return different verdicts on one dataset.
- tests (BCSOR:112) BCSO:0113 Hypothesis: it makes the non-interaction hypothesis quantitative and refutable.
- Incoming: Synergy BCSO:0427 and Sub-additivity BCSO:0426 are departures from a declared null, of which this is one; Combination reference model BCSO:0414 names it as an instance.

## 7. Domain profile bindings
Not warranted: a null model is an analytic method of pharmacology and toxicology with no terminology code; a domain profile records only which model a combination claim was judged against.

## 8. Physiological exemplar
Antimicrobial and antiviral combinations where the agents hit unrelated targets are the natural Bliss case: with a fractional kill of 0.6 for one agent and 0.5 for the other, independence predicts 0.6 + 0.5 − 0.30 = 0.80 [S2, high] [authoring judgment]. Bliss independence is the usual null in large-scale drug-combination screening, where the endpoint is a fractional growth inhibition bounded 0 to 1 [S5, moderate]. In the shock case it is the right null for noradrenaline combined with vasopressin, because alpha-1 adrenoceptor and V1 receptor pathways are distinct; but the endpoint usually reported, mean arterial pressure in mmHg, is unbounded, so the formula cannot be applied to it without first converting to a fraction of a declared maximal response [S4, moderate] [authoring judgment].

## 9. Failure and pathophysiology
The model fails when independence is false (shared target, shared downstream limiting step, or one agent altering the other's exposure, which is a pharmacokinetic interaction BCSO:0408 and not a pharmacodynamic one) [S3, high]. It fails numerically when applied to an unbounded scale, where E_A + E_B − E_A·E_B can exceed the attainable maximum [S5, moderate]. Reasoning fails when the null is chosen after the data to produce the desired verdict, and when a Bliss excess from in vitro screening is read as clinical benefit [S3, high] [authoring judgment].

## 10. Observables and measurement
The inputs are fractional effects, measured as proportion of a maximal response, proportion of subjects responding, or fractional growth inhibition; the output is a predicted fraction. The comparison is the Bliss excess, observed minus predicted, with a confidence interval from the uncertainty of all three quantities [S2, high] [S5, moderate].

## 11. Temporal behaviour
The prediction holds at the time point at which the single-agent fractions were measured. Agents with different onsets or half-lives must be compared time-matched or at matched effect-site exposure, otherwise an apparent excess reflects only the overlap of two time courses [authoring judgment].

## 12. Clinical reasoning use
Question: for two agents acting by unrelated mechanisms, what joint effect would we expect if they did not interact at all? The error from ignoring the class is accepting "better than either alone" as evidence of interaction, which independence already predicts; the release row's why_needed, that this is the standard null for agents with distinct mechanisms, holds [S1, high].

## 13. Intervention and pharmacological evidence
The choice of null should follow mechanism, independence for distinct targets and dose equivalence for a shared target, and the two can disagree [Evidence: mechanistic] [S3, high]. Bliss independence is the dominant null in high-throughput combination screening and in the synergy scores derived from it [Evidence: observational] [S5, moderate]. Combining noradrenaline with vasopressin in septic shock is a guideline-supported strategy whose purpose is noradrenaline dose sparing, not a demonstrated supra-independent effect on mean arterial pressure [Evidence: guideline] [S4, moderate] [S6, high].

## 14. Non-biological realization
Two independent checks in a verification pipeline: if one catches 60 percent of defects and the other 50 percent, independence predicts 80 percent caught jointly, and the release row's translation note names exactly this reading of independent success or failure probabilities of two modules [S1, high]. The prediction fails in the same way as in pharmacology when the checks share a blind spot, which is the common case. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With fractional effects f_A, f_B in [0, 1] on one endpoint, the null prediction is f_AB = f_A + f_B − f_A·f_B, equivalently (1 − f_AB) = (1 − f_A)(1 − f_B). The Bliss excess is Δ_Bliss = f_AB,obs − f_AB,pred, with Δ > 0 read as synergy and Δ < 0 as sub-additivity only when the interval of Δ excludes zero [S2, high] [S5, moderate]. For n agents, 1 − f = Π_i (1 − f_i).

## 16. Parameters and ranges
- Bliss predicted joint fractional effect | E_AB_bliss | E_A + E_B − E_A·E_B | dimensionless | [S2, high]
- predicted joint fraction for two agents at fractional effects 0.6 and 0.5 | E_AB_bliss_ex | 0.80 | dimensionless | [authoring judgment]
- Bliss excess under exact independence | delta_bliss | 0 | dimensionless | [S2, high]
- admissible range of each single-agent fractional effect | f_i | 0 to 1 | dimensionless | [S2, high]

## 17. Computational realization
A `BlissIndependence` implementation of the `CombinationReferenceModel` interface with `predict(f_A, f_B)` and `excess(observed)`. RT04 (type and unit checker) refuses inputs that are not dimensionless fractions in [0, 1] (A43); RT05 (semantic validator) refuses an interaction verdict whose declared null is Bliss when the agents are recorded as sharing a target, and refuses a verdict whose excess interval includes zero; RT12 (provenance and replay) pins the model and the single-agent curves used in a combination decision. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, and its output reaches the predicates only through the interaction findings and regimen safety terms that cite it.

## 19. Executable check
`bliss_predict(f_A, f_B)` returns the predicted fraction and refuses to compute when either input lies outside [0, 1], when the endpoint is declared on an unbounded scale such as mmHg, when the two single-agent effects were measured on different endpoints or at different times, and when the combination record declares a shared pharmacological target, for which Loewe additivity BCSO:0434 is the appropriate null.

## 20. Falsifier
If two agents with demonstrably independent targets and no exposure interaction departed systematically from the Bliss prediction on a bounded endpoint, with adequate single-agent curves and no mechanistic coupling identifiable, the independence assumption would be refuted for that endpoint, and this record's use of the model there would be wrong.

## 21. Competency questions
- What joint fractional effect does independence predict for these agents at these doses?
- Is the endpoint on a scale for which the Bliss formula is defined?
- Do the agents' mechanisms justify independence rather than dose equivalence as the null?

## 22. Axiom bindings
- A14 Causal-claim burden: a claim of non-interaction names its model and the independence assumption it rests on.
- A31 Boundary-condition obligation: the bounded-scale and independent-action limits are declared with the model.
- A34 Semantic determinacy: endpoint, scale, formula and comparison rule are typed so a prediction is reproducible.
- A43 Unit compatibility: inputs must be dimensionless fractions of the same quantity kind before the product term is formed.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0429.
- S2: Bliss CI, 1939, The toxicity of poisons applied jointly, Annals of Applied Biology 26(3):585 to 615.
- S3: Berenbaum MC, 1989, What is synergy?, Pharmacological Reviews 41(2):93 to 141.
- S4: Levy B, Fritz C, Tahon E, Jacquot A, Auchet T and Kimmoun A, 2018, Vasoplegia treatments: the past, the present, and the future, Critical Care 22(1):52, doi:10.1186/s13054-018-1967-3.
- S5: Foucquier J and Guedj M, 2015, Analysis of drug combinations: current methodological landscape, Pharmacology Research and Perspectives 3(3):e00149, doi:10.1002/prp2.149.
- S6: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.

## 24. Known gaps and limitations
Release finding: the definition writes the formula with the agents' effects as "EA" and "EB" without stating that these must be fractions or probabilities on a bounded scale, which is the model's one critical assumption; the definition would be safer as "expected fractional effect, for effects expressed in [0, 1], is EA + EB − EA x EB". Release finding: Bliss independence and Loewe additivity are siblings under BCSO:0414, but nothing in the release records that they are mutually exclusive choices for one claim, and no relation expresses "alternative null to"; BCSOR:033 conflicts with is used here as the nearest fit. No relation exists for "judged against / reference for" between a finding and its null, noted also in the BCSO:0414 record. The worked numeric row in field 16 is arithmetic from the formula, not an observation, and is marked as authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
