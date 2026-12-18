---
id: BCSO:0426
label: Sub-additivity
module: M09
parent: BCSO:0146
constraints: A12, A14, A39
predicates: none
links:
  - BCSOR:107 BCSO:0414 | the observed joint effect violates the reference prediction by falling short of it beyond its uncertainty
  - BCSOR:030 BCSO:0140 | a sub-additive finding on the therapeutic endpoint is evidence against the rationale for combining the agents
  - BCSOR:032 BCSO:0104 | a sub-additivity call carries the uncertainty of the observed and predicted joint effects
  - BCSOR:094 BCSO:0276 | sub-additivity holds for one endpoint at one scale and is not projected to another
---
# BCSO:0426 Sub-additivity

## 1. Identity
ID BCSO:0426, label Sub-additivity, module M09 Intervention & Treatment Logic, release parent BCSO:0146 Interaction.
Release definition (RC-3.0 draft, Tier 2): "A combination effect smaller than that predicted by a declared reference model (combination antagonism)."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relational quality of a combination on a named endpoint: its members interact so that the joint effect is below the null prediction. Parent Interaction fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the agents and doses, endpoint, reference model, and the shortfall with its uncertainty. The classic clinical instance is a bacteriostatic agent combined with a bactericidal beta-lactam: in pneumococcal meningitis, penicillin plus chlortetracycline was associated with higher mortality than penicillin alone, attributed to the bacteriostatic drug impairing the growth-dependent killing by penicillin [S2, moderate] [S3, high]. The combination may still have an effect greater than either agent alone; what matters is the shortfall against the reference.
- Pharmacological antagonism BCSO:0551 and its subclasses (Competitive antagonism BCSO:0537): an agent reduces another's effect at a target or pathway. Sub-additivity is the combination-level outcome against a null, whatever the mechanism; the release label keeps them apart deliberately [S1, high].
- Additivity BCSO:0410 and Synergy BCSO:0427: equal to and above the reference.
- Pharmacokinetic interaction BCSO:0408: a drop in effect caused by a fall in exposure (an inducer lowering the victim's concentration) is not sub-additivity of effect unless the comparison is made at measured exposures.

## 4. Necessary conditions
- Two or more agents, each with a single-agent dose-response on the endpoint.
- A declared reference model.
- A joint effect below the prediction beyond a declared tolerance.
- Exposures measured or known unchanged, if the claim is pharmacodynamic.

## 5. Required attributes
- `agents[]` with doses and ratio, `endpoint`, `reference_model_ref`, `predicted_effect`, `observed_effect`, `shortfall` with interval, `combination_index`, `mechanism` if known, `exposure_check`, `management` (avoid, separate in time, choose another agent).

## 6. Connections
- is_a Interaction BCSO:0146 (release parent, M09).
- violates (BCSOR:107) BCSO:0414 Combination reference model: the joint effect falls short of the null.
- evidence against (BCSOR:030) BCSO:0140 Intervention rationale: the combination's justification is weakened.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the shortfall has an interval.
- valid at scale (BCSOR:094) BCSO:0276 Scale: in vitro antagonism need not translate to outcome antagonism, and the reverse.

## 7. Domain profile bindings
Not warranted: sub-additivity is an analytic classification of combination data without a terminology code of its own.

## 8. Physiological exemplar
The shock case offers a pharmacodynamic analogue: a patient on a beta-1 blocker given noradrenaline gets less heart-rate and inotropic response than noradrenaline alone would produce. That is receptor antagonism of one component of noradrenaline's action, recorded under Pharmacodynamic interaction BCSO:0407; it becomes a sub-additivity claim only if the joint effect on a named endpoint is compared with a declared null [authoring judgment]. The antimicrobial example in field 3 is the standard teaching case of combination antagonism [S3, high].

## 9. Failure and pathophysiology
Sub-additive combinations waste drug, add toxicity without benefit, and can be worse than monotherapy, as in the penicillin-chlortetracycline series [S2, moderate]. Reasoning fails when sub-additivity is confused with receptor antagonism, when a PK fall in exposure is misread as PD antagonism, and when a combination is kept because its effect exceeds either single agent though it falls short of the null [S4, high] [authoring judgment].

## 10. Observables and measurement
Combination index above 1 (Loewe) with interval, joint effect below the Bliss product, convex isobologram, or negative response-surface interaction parameter with interval excluding zero [S4, high] [S5, high] [S6, moderate].

## 11. Temporal behaviour
Indexed to time of measurement and to the order of administration: antagonism between bacteriostatic and bactericidal agents depends on growth phase, so separating them in time can change the finding [S3, high].

## 12. Clinical reasoning use
Question: is this combination doing less than its members would without interacting, so that one agent should be dropped or replaced? Ignoring the class keeps wasteful or harmful combinations because each drug is "indicated" on its own; the why_needed draft (flags wasteful or harmful combinations) holds [S1, high].

## 13. Intervention and pharmacological evidence
Avoid combining bacteriostatic and bactericidal agents where growth-dependent killing is required, notably in meningitis [Evidence: observational] [S2, moderate] [S3, high]. Detection of combination antagonism requires a declared null and single-agent curves [Evidence: mechanistic] [S4, high].

## 14. Non-biological realization
Two optimization changes that partly cancel: a learning-rate warm-up and an adaptive optimizer that both damp early updates, so that together they improve convergence less than the null from their separate effects predicts. The translation note names interventions that partly cancel each other [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Loewe: CI = d_A/D_A(x) + d_B/D_B(x) > 1 at effect level x. Bliss: f_AB,obs < f_A + f_B − f_A·f_B. Response surface: α < 0 with interval excluding 0. Shortfall Δ = E_AB,ref − E_AB,obs > δ [S4, high] [S5, high] [S6, moderate].

## 16. Parameters and ranges
- Loewe combination index indicating sub-additivity | CI | above 1 | dimensionless | [S6, moderate]
- Greco response-surface interaction parameter indicating antagonism | alpha_int | below 0 | dimensionless | [S5, high]
- sub-additivity tolerance on the joint effect | delta_sub | study-specific | endpoint unit | [authoring judgment]

## 17. Computational realization
A `SubAdditivityFinding` on a combination record. RT05 (semantic validator) refuses the label without reference, tolerance and endpoint, and refuses a pharmacodynamic sub-additivity claim when exposures were not checked; RT08 (planner) flags active combinations with a sub-additive finding on the therapeutic endpoint for review; RT11 (monitor) watches for loss of effect after a new agent is added. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names sub-additivity; a loss of effect it causes reaches P017 ReassessmentRequired only as nonresponse, through the response record.

## 19. Executable check
`classify_combination(obs, ref, tol)` returns sub-additive only when ref − obs > tol; it refuses the label when no reference is declared, when exposures changed and were not adjusted for, and when the claim is simply that one agent blocks another at a receptor without a joint-effect comparison (that is pharmacological antagonism).

## 20. Falsifier
If well-controlled data showed penicillin plus a bacteriostatic tetracycline killing pneumococci at the rate predicted by the reference from the single agents, the antagonism cited here would be false for that pair.

## 21. Competency questions
- Is the joint effect below the reference prediction, under which model and on which endpoint?
- Is the shortfall pharmacodynamic, or explained by a change in exposure?
- Should one agent be dropped, replaced or separated in time?

## 22. Axiom bindings
- A12 Uncertainty explicitness: the shortfall carries an interval.
- A14 Causal-claim burden: the claim names its reference model and whether exposure was checked.
- A39 Model-error allowance: a shortfall may reflect a wrong null.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0426.
- S2: Lepper MH and Dowling HF, 1951, Treatment of pneumococcic meningitis with penicillin compared with penicillin plus aureomycin: studies including observations on an apparent antagonism between penicillin and aureomycin, Archives of Internal Medicine 88(4):489 to 494; title wording to confirm.
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapter on general principles of antimicrobial therapy; edition and page to confirm.
- S4: Berenbaum MC, 1989, What is synergy?, Pharmacological Reviews 41(2):93 to 141.
- S5: Greco WR, Bravo G and Parsons JC, 1995, The search for synergy: a critical review from a response surface perspective, Pharmacological Reviews 47(2):331 to 385.
- S6: Chou TC and Talalay P, 1984, Quantitative analysis of dose-effect relationships: the combined effects of multiple drugs or enzyme inhibitors, Advances in Enzyme Regulation 22:27 to 55.

## 24. Known gaps and limitations
Release finding: the definition's gloss "(combination antagonism)" conflicts with the definition of Combination reference model BCSO:0414, which says "synergy or antagonism"; the two should use one term. The penicillin-chlortetracycline series is historical and non-randomized; its numbers are not given here. Relation wished for: "judged against / reference for" (BCSOR:107 violates is used).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
