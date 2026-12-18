---
id: BCSO:0427
label: Synergy
module: M09
parent: BCSO:0146
constraints: A12, A14, A21, A39
predicates: none
links:
  - BCSOR:107 BCSO:0414 | the observed joint effect violates the reference prediction by exceeding it beyond its uncertainty
  - BCSOR:029 BCSO:0140 | a demonstrated synergy on the therapeutic endpoint is evidence for the rationale of a combination regimen and of dose reduction
  - BCSOR:098 BCSO:0289 | synergy on a toxic endpoint creates a hazardous state, such as respiratory depression with opioid plus sedative
  - BCSOR:032 BCSO:0104 | a synergy call carries the uncertainty of the observed and predicted joint effects
  - BCSOR:094 BCSO:0276 | synergy holds for one endpoint at one scale and is not projected to another
---
# BCSO:0427 Synergy

## 1. Identity
ID BCSO:0427, label Synergy, module M09 Intervention & Treatment Logic, release parent BCSO:0146 Interaction.
Release definition (RC-3.0 draft, Tier 2): "A combination effect greater than that predicted by a declared reference model."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relational quality of a combination of two or more active agents or interventions on a named endpoint. Parent Interaction fits: unlike additivity, synergy asserts that the members do interact. [authoring judgment]

## 3. Scope and distinctions
An instance names the agents and doses, the endpoint, the reference model, and the size of the excess with its uncertainty. Trimethoprim with sulfamethoxazole is the textbook therapeutic instance: sequential blockade of two steps of bacterial folate synthesis gives greater antibacterial activity than either alone [S2, high]. Ampicillin with gentamicin against Enterococcus faecalis is another: the cell-wall agent increases aminoglycoside uptake, and the combination is bactericidal where either alone is not [S3, high].
- Additivity BCSO:0410: joint effect equal to the reference. Test: does the excess exceed the declared tolerance?
- Potentiation BCSO:0423: the second agent has little or no effect alone. Synergy is between two agents that each have an effect on the endpoint.
- Sub-additivity BCSO:0426: joint effect below the reference.
- "Better than either alone": not synergy. Exceeding the larger single effect is expected of additive combinations [S4, high].

## 4. Necessary conditions
- Two or more agents, each with a measurable effect on the endpoint alone.
- A declared reference model.
- A joint effect exceeding the reference prediction beyond a declared tolerance.
- The endpoint, scale and dose levels at which this holds. Synergy at one dose ratio need not hold at another.

## 5. Required attributes
- `agents[]` with doses and dose ratio, `endpoint` (therapeutic or toxic), `reference_model_ref`, `predicted_effect`, `observed_effect`, `excess` with interval, `combination_index` or `alpha_int`, `mechanism` if known, `scale`, `evidence_ref`.

## 6. Connections
- is_a Interaction BCSO:0146 (release parent, M09).
- violates (BCSOR:107) BCSO:0414 Combination reference model: the joint effect exceeds the null prediction.
- evidence for (BCSOR:029) BCSO:0140 Intervention rationale: synergy on a therapeutic endpoint supports combining agents or lowering each dose.
- has hazard (BCSOR:098) BCSO:0289 Hazardous state: synergy on a toxic endpoint is a hazard.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the excess has an interval.
- valid at scale (BCSOR:094) BCSO:0276 Scale: in vitro synergy does not license a claim of outcome synergy in patients.

## 7. Domain profile bindings
Not warranted: synergy is an analytic classification without its own terminology code; drug interaction databases code specific pairs, not the class.

## 8. Physiological exemplar
Opioid and hypnotic combinations in anaesthesia: response-surface modelling of clinical data found synergy between opioids and propofol or midazolam on loss-of-response endpoints, so lower doses of each produce the target effect [S5, moderate]. The same pharmacology appears on the toxic endpoint: combined opioid and benzodiazepine use carries a risk of profound sedation, respiratory depression and death, for which the US FDA required boxed warnings [S6, high]. In shock, the pressor case has no established synergy claim; a combination of vasopressors is chosen to limit the dose of each, not because synergy on MAP is shown [authoring judgment].

## 9. Failure and pathophysiology
Synergy fails patients when it is on the toxic endpoint (opioid plus sedative, two QT-prolonging drugs) and unrecognized [S6, high]. Reasoning about synergy fails when no reference is declared, when in vitro checkerboard synergy is taken as clinical benefit, and when a synergistic dose ratio is changed without re-checking [S4, high] [authoring judgment].

## 10. Observables and measurement
Combination index below 1 (Loewe) with interval, effect above the Bliss product, a concave isobologram, or a positive response-surface interaction parameter with interval excluding zero [S4, high] [S7, high] [S8, moderate]. For antimicrobials, the checkerboard fractional inhibitory concentration index is a Loewe-type measure; conventions for its cut-points vary by laboratory [S2, high].

## 11. Temporal behaviour
Synergy is indexed to the time of measurement and the dose ratio. A combination that is synergistic during co-exposure ends when one agent's exposure falls; for drugs with different half-lives the synergistic window is the overlap of their exposures [authoring judgment].

## 12. Clinical reasoning use
Question: does this combination produce more than its members would without interacting, on the benefit endpoint, the harm endpoint, or both? Ignoring the class misses synergistic toxicity and over-credits combinations whose excess benefit was never shown against a null; the why_needed draft (rationale for combination therapy and dose reduction) holds [S1, high].

## 13. Intervention and pharmacological evidence
Trimethoprim-sulfamethoxazole sequential blockade [Evidence: mechanistic] [S2, high]. Ampicillin plus gentamicin, or ampicillin plus ceftriaxone, for Enterococcus faecalis endocarditis [Evidence: guideline] [S3, high]. Opioid-hypnotic synergy on anaesthetic endpoints [Evidence: observational] [S5, moderate]. Boxed warning on combined opioid and benzodiazepine use [Evidence: guideline] [S6, high].

## 14. Non-biological realization
A retrieval tool and a fine-tuned model whose joint accuracy exceeds the Bliss prediction from their separate gains, because retrieval supplies facts the fine-tune taught the model to use. The translation note in the release row names super-additive combinations of tools and models [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Loewe: CI = d_A/D_A(x) + d_B/D_B(x) < 1 at effect level x. Bliss: f_AB,obs > f_A + f_B − f_A·f_B. Response surface: interaction parameter α > 0 with interval excluding 0. The excess is Δ = E_AB,obs − E_AB,ref with Δ > δ for the declared tolerance δ [S4, high] [S7, high] [S8, moderate].

## 16. Parameters and ranges
- Loewe combination index indicating synergy | CI | below 1 | dimensionless | [S8, moderate]
- Greco response-surface interaction parameter indicating synergy | alpha_int | above 0 | dimensionless | [S7, high]
- synergy tolerance on the joint effect | delta_syn | study-specific | endpoint unit | [authoring judgment]

## 17. Computational realization
A `SynergyFinding` on a combination record (agents, endpoint, reference, excess with interval). RT05 (semantic validator) refuses the label without reference model, tolerance and endpoint; RT09 (assurance kernel) treats synergy on a toxic endpoint as a hazard requiring monitoring or dose reduction before P007 can pass; RT08 (planner) may reduce doses only when synergy on the therapeutic endpoint is shown at the dose ratio used. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names synergy; a toxic-endpoint synergy reaches P007 ActionAdmissible only through its safety term, like any other hazard.

## 19. Executable check
`classify_combination(obs, ref, tol)` returns synergy only when obs − ref > tol; it refuses the label when either agent lacks a single-agent effect on the endpoint (that is potentiation), when no reference is declared, when the reference is "highest single agent", and when the dose ratio of the claim differs from the ratio being used.

## 20. Falsifier
If, for trimethoprim-sulfamethoxazole against a susceptible organism, the combination's activity matched the Loewe prediction from the single agents at every dose ratio, the synergy this record cites would be false.

## 21. Competency questions
- Against which reference model, at which dose ratio and on which endpoint, is this combination synergistic?
- Is the synergy on the benefit endpoint, the harm endpoint, or both?
- Does the synergy justify lowering either dose?

## 22. Axiom bindings
- A12 Uncertainty explicitness: the excess carries an interval and an underpowered excess is not synergy.
- A14 Causal-claim burden: the claim names the reference model and, where known, the mechanism.
- A21 Adverse response monitoring: synergy on toxic endpoints must be watched while benefit is pursued.
- A39 Model-error allowance: an apparent excess may be reference inadequacy.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0427.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapters on antimicrobial principles and sulfonamides/trimethoprim; edition and page to confirm.
- S3: Baddour LM, Wilson WR, Bayer AS et al., 2015, Infective endocarditis in adults: diagnosis, antimicrobial therapy, and management of complications: a scientific statement for healthcare professionals from the American Heart Association, Circulation 132(15):1435 to 1486.
- S4: Berenbaum MC, 1989, What is synergy?, Pharmacological Reviews 41(2):93 to 141.
- S5: Minto CF, Schnider TW, Short TG, Gregg KM, Gentilini A and Shafer SL, 2000, Response surface model for anesthetic drug interactions, Anesthesiology 92(6):1603 to 1616.
- S6: US Food and Drug Administration, 2016, FDA Drug Safety Communication: FDA warns about serious risks and death when combining opioid pain or cough medicines with benzodiazepines; requires its strongest warning (31 August 2016); page to confirm.
- S7: Greco WR, Bravo G and Parsons JC, 1995, The search for synergy: a critical review from a response surface perspective, Pharmacological Reviews 47(2):331 to 385.
- S8: Chou TC and Talalay P, 1984, Quantitative analysis of dose-effect relationships: the combined effects of multiple drugs or enzyme inhibitors, Advances in Enzyme Regulation 22:27 to 55.

## 24. Known gaps and limitations
Release finding: the definition is right but should require that each member has an effect alone, which is what separates synergy from Potentiation BCSO:0423. The FDA communication supports combined harm, not synergy against a declared null; the record uses it for the hazard only. No relation exists for "judged against"; BCSOR:107 violates is used. No vasopressor synergy on MAP is claimed. The enterococcal regimen is cited from the 2015 AHA statement; newer European guidance was not checked.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
