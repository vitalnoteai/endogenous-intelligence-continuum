---
id: BCSO:0624
label: Presystemic elimination
module: M21
parent: BCSO:0584
constraints: A45, A53, A39
predicates: none
links:
  - BCSOR:025 BCSO:0588 | contributes to: presystemic loss lowers oral bioavailability (F = fa x F_G x F_H)
  - BCSOR:026 BCSO:0589 | mediated by: gut-wall and hepatic biotransformation remove the agent before it reaches the systemic circulation
  - BCSOR:027 BCSO:0619 | moderated by: the hepatic part is set by the hepatic extraction ratio
  - BCSOR:027 BCSO:0587 | moderated by: the route decides whether the agent passes through gut wall and liver first (oral yes; sublingual, IV no)
  - BCSOR:027 BCSO:0606 | moderated by: inhibition of gut or hepatic pathways raises the fraction escaping first pass
---
# BCSO:0624 Presystemic elimination

## 1. Identity
ID BCSO:0624, label Presystemic elimination, module M21 Pharmacokinetics & Exposure, parent BCSO:0584 Absorption (RC-3.0 Tier 3 addition).
Definition: "Loss of an agent by transformation or removal between its site of administration and the reference compartment."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A process (first-pass loss) occurring during the absorption phase. The parent Absorption is a transfer into the central compartment; presystemic elimination is a loss during that transfer, so it reads better as part of absorption than as a kind of it (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is the first-pass loss of one agent by one route in one patient or population: oral metoprolol, about half the dose lost before reaching the systemic circulation [S2, moderate].
- Absorption BCSO:0584 (parent): transfer into the reference compartment; fa is the fraction absorbed from the lumen.
- Elimination BCSO:0597: loss from the systemic circulation after entry.
- Extraction ratio BCSO:0619: quantifies the hepatic component.
- Bioavailability BCSO:0588: the resulting fraction reaching the reference compartment.

## 4. Necessary conditions
- A route with tissue or organ between administration site and reference compartment.
- Removal or transformation in that path.

## 5. Required attributes
- `agent_ref`, `route_ref`, `components` (gut lumen, gut wall F_G, liver F_H, lung), `fraction_lost`, `population_ref`, `interacting_agents`.

## 6. Connections
- is_a BCSO:0584 Absorption (parent).
- contributes to (BCSOR:025) BCSO:0588 Bioavailability.
- mediated by (BCSOR:026) BCSO:0589 Biotransformation.
- moderated by (BCSOR:027) BCSO:0619 Extraction ratio, (BCSOR:027) BCSO:0587 Administration route and (BCSOR:027) BCSO:0606 Pathway inhibition.

## 7. Domain profile bindings
Not warranted: first-pass loss is a pharmacokinetic process with no clean code in clinical or anatomical terminologies.

## 8. Physiological exemplar
Metoprolol tartrate oral availability about 50 percent because of extensive first-pass hepatic metabolism, against 100 percent IV; the oral dose to match IV exposure is correspondingly larger [S2, moderate]. Glyceryl trinitrate is given sublingually to bypass extensive first-pass metabolism [S1, high]. Noradrenaline is given IV, so F = 1 and no presystemic loss applies; oral catecholamines are inactivated before reaching the circulation [S3, moderate].

## 9. Failure and pathophysiology
Portosystemic shunting or cirrhosis reduces first pass and raises oral exposure of high-extraction drugs; inhibitors of gut-wall CYP3A (grapefruit juice) raise oral exposure of CYP3A substrates [S1, high]. Switching IV to oral with a 1:1 dose underestimates the oral dose needed. [authoring judgment]

## 10. Observables and measurement
Inferred from oral versus IV AUC (absolute bioavailability) and decomposition into fa, F_G and F_H [S1, high].

## 11. Temporal behaviour
Occurs during each absorption episode; its extent changes with induction or inhibition over days. [authoring judgment]

## 12. Clinical reasoning use
Question: why is the oral dose so much larger than the IV dose, and what changes it? Ignoring it misdoses route switches and misses interaction risk. [authoring judgment]

## 13. Intervention and pharmacological evidence
Route choice to bypass first pass (sublingual nitrates) is standard [Evidence: guideline] [S1, high]. Label IV-to-oral conversion for metoprolol reflects first-pass loss [Evidence: guideline] [S2, moderate].

## 14. Non-biological realization
An input sanitization or summarization layer that degrades a signal before it reaches the core model, so the core receives a fraction of the input. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
F = fa·F_G·F_H, with F_H = 1 − E_H; presystemic loss fraction = fa − F (of the absorbed dose, 1 − F_G·F_H). [S1, high]

## 16. Parameters and ranges
- oral bioavailability decomposed | F_po | fa·F_G·(1 − E_H) | dimensionless | [S1, high]
- metoprolol tartrate oral systemic availability | F_metoprolol_po | about 50 | percent | [S2, moderate]
- IV bioavailability | F_iv | 1 | dimensionless | [S1, high]

## 17. Computational realization
A `PresystemicLoss{agent, route, F_G, F_H, total}` attached to a route-specific disposition model. RT07 converts doses between routes; RT05 refuses a 1:1 IV-to-oral conversion for agents with declared presystemic loss and flags interacting inhibitors (A45). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It informs P007 ActionAdmissible for route switches. [authoring judgment]

## 19. Executable check
`convert_dose(dose, from_route, to_route)` refuses conversion without F for both routes, refuses F outside 0 to 1, and refuses applying healthy-population F_H in declared cirrhosis or portosystemic shunt.

## 20. Falsifier
If oral and IV AUC per unit dose were equal for metoprolol in healthy adults, the presystemic loss attributed to it would be wrong.

## 21. Competency questions
- How much of an oral dose is lost before reaching the circulation, and where?
- Will an inhibitor or liver disease raise oral exposure of this agent?

## 22. Axiom bindings
- A45 Reference contextuality: route and population named.
- A53 Scale binding: gut wall and liver components are distinguished from whole-body elimination.
- A39 Model-error allowance: F decomposition is model-based.

## 23. Source register
- S1: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S2: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology and dosage sections (revision to confirm).
- S3: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; adrenergic agonists chapter (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: the parent Absorption is "transfer ... into the reference compartment"; presystemic elimination is loss that prevents transfer, so is_a is not true. It is better modelled as part of Agent disposition process (BCSO:0576) or a sibling of Elimination (BCSO:0597) with a presystemic qualifier. Relation wished for: "part of" across processes is available (BCSOR:002 has process) but would need the parent fixed first.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
