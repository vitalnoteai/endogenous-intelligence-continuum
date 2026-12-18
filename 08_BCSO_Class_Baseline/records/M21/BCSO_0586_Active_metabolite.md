---
id: BCSO:0586
label: Active metabolite
module: M21
parent: BCSO:0610
constraints: A12, A21, A39
predicates: none
links:
  - BCSOR:124 BCSO:0574 | formed from: the active metabolite is formed from its parent administered agent
  - BCSOR:003 BCSO:0589 | the metabolite participates in biotransformation as its product, and may be transformed further
  - BCSOR:122 BCSO:0529 | acts at: the metabolite initiates effect at a pharmacological target (morphine-6-glucuronide at the mu-opioid receptor)
  - BCSOR:025 BCSO:0585 | a metabolite with slower elimination than its parent contributes to accumulation in organ impairment
  - BCSOR:027 BCSO:0016 | the metabolite's exposure is moderated by system state: renal failure slows excretion of polar metabolites
  - BCSOR:098 BCSO:0288 | an active metabolite can carry its own hazard (sedation, respiratory depression, seizures)
---
# BCSO:0586 Active metabolite

## 1. Identity
ID BCSO:0586, label Active metabolite, module M21 Pharmacokinetics & Exposure, parent BCSO:0610 Transformation product (RC-3.0 Tier 2 addition).
Definition: "Transformation product possessing pharmacological or toxicological activity at the system's targets."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A material entity (a chemical species, or in other domains a derived artifact) produced by biotransformation. Parent Transformation product (BCSO:0610) fits; activity is a disposition the product bears. [authoring judgment]

## 3. Scope and distinctions
An instance is one metabolite species of one parent agent with demonstrated activity at a declared target: morphine-6-glucuronide formed from morphine.
- Transformation product BCSO:0610 (parent): includes inactive products (normetanephrine, vanillylmandelic acid from noradrenaline). Test: measurable activity at a target.
- Prodrug BCSO:0608: the parent is inactive and the metabolite carries the intended effect (codeine to morphine); an active metabolite may add to an already active parent. Test: does the parent itself act?
- Administered agent BCSO:0574: given from outside; an active metabolite is formed inside the system.
- Endogenous ligand BCSO:0522: produced by the system's own synthesis, not from an administered agent.

## 4. Necessary conditions
- Formed from an administered agent by biotransformation (A metabolite of an endogenous compound is out of scope).
- Activity at one or more targets of the system, pharmacological or toxicological.
- Present at a concentration where that activity can matter; a trace product with nominal activity does not change reasoning. [authoring judgment]

## 5. Required attributes
- `parent_agent_ref`, `pathway` (enzyme or process), `fraction_formed` (fm), `target_refs[]`, `relative_potency` (versus parent), `elimination_route`, `t_half`, `assay_available` (yes or no).

## 6. Connections
- is_a BCSO:0610 Transformation product (parent).
- formed from (BCSOR:124) BCSO:0574 Administered agent: morphine-6-glucuronide formed from morphine.
- participates in (BCSOR:003) BCSO:0589 Biotransformation: as product, and as substrate of further steps.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the mu-opioid receptor.
- contributes to (BCSOR:025) BCSO:0585 Accumulation: renally excreted metabolites build up in kidney failure.
- moderated by (BCSOR:027) BCSO:0016 System state: renal function.
- has hazard (BCSOR:098) BCSO:0288 Hazard.

## 7. Domain profile bindings
Not warranted: active metabolites are specific chemical substances coded individually (for example in substance registries), and the class itself has no clean code.

## 8. Physiological exemplar
Morphine is glucuronidated to morphine-3-glucuronide and morphine-6-glucuronide; morphine-6-glucuronide is an opioid agonist, is excreted by the kidney and accumulates in kidney failure, prolonging opioid effect [S1, moderate] [S2, moderate]. In the shock case the counter-example matters: noradrenaline's metabolites (normetanephrine, vanillylmandelic acid) are inactive at adrenoceptors [S3, high], and esmolol's acid metabolite has about 1/1500 of esmolol's beta-blocking activity, so its accumulation in renal impairment is pharmacologically minor [S4, moderate].

## 9. Failure and pathophysiology
An active metabolite with slower elimination than its parent sustains effect after the parent has gone, especially in kidney failure: prolonged sedation or respiratory depression after morphine in renal failure [S1, moderate]. Genetic or interaction-driven changes in the forming pathway change metabolite exposure. The reasoning failure is to follow the parent drug's level or half-life and miss the metabolite carrying the effect. [authoring judgment]

## 10. Observables and measurement
Metabolite concentrations measured by specific assays (LC-MS/MS) where available; metabolite-to-parent AUC ratios; effect persisting beyond what parent kinetics predict [S1, moderate] [S5, high].

## 11. Temporal behaviour
Formation lags the parent; when the metabolite's elimination is slower than its formation, its decline is set by its own half-life, which can be longer than the parent's, especially in renal impairment [S5, high]. The esmolol acid metabolite half-life is about 3.7 hours against about 9 minutes for esmolol [S4, moderate].

## 12. Clinical reasoning use
Question: does any product of this drug act at the target, and could it be building up? Ignoring it leads to unexplained prolonged effect (opioid narcosis in renal failure), wrong attribution of toxicity, and a washout period computed from the parent's half-life only. [authoring judgment]

## 13. Intervention and pharmacological evidence
Choosing an opioid without renally cleared active metabolites, or reducing morphine dose, in kidney failure is based on PK studies of glucuronide accumulation [Evidence: observational] [S1, moderate]. Esmolol use in renal impairment is not limited by its acid metabolite's activity, per label [Evidence: guideline] [S4, moderate].

## 14. Non-biological realization
A derived representation that keeps steering a system after its source is gone: a summary or embedding generated from an injected prompt and stored in long-term memory, which shapes later outputs although the original prompt has left the context. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Parent P and metabolite M: dA_P/dt = input − k_P·A_P; dA_M/dt = fm·k_P·A_P − k_M·A_M, with C_M = A_M/V_M. Metabolite AUC_M = fm·AUC_P·CL_P/CL_M (formation-rate-limited when k_M > k_P). Joint effect E = f(C_P/EC50_P + C_M/EC50_M) under an additive model. [S5, high]

## 16. Parameters and ranges
- fraction of parent converted to the metabolite | fm | agent-specific, 0 to 1 | dimensionless | [S5, high]
- metabolite-to-parent AUC ratio | AUC_ratio_M | fm·CL_P/CL_M | dimensionless | [S5, high]
- esmolol acid metabolite activity relative to esmolol | rel_act_esmolol_acid | about 0.0007 (1/1500) | dimensionless | [S4, moderate]
- esmolol acid metabolite elimination half-life | t_half_esmolol_acid | about 3.7 | h | [S4, moderate]

## 17. Computational realization
A `MetaboliteSpecies` linked to its parent: `{parent_ref, pathway, fm, targets[], relative_potency, t_half, elimination_route}`. RT07 (reasoning engine) simulates parent and metabolite together and sums effect; RT05 (semantic validator) refuses a washout or offset prediction that ignores a declared active metabolite, and flags metabolites with renal elimination when renal function is impaired (A39, A21). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Active metabolites matter to P018 MechanismMatched (the effect may be carried by the metabolite at the target, not the parent) and to P017 ReassessmentRequired. [authoring judgment]

## 19. Executable check
`register_metabolite(m)` refuses a metabolite with no parent agent, refuses "active" without at least one target, refuses fm outside 0 to 1, and refuses an offset prediction for the parent when an active metabolite with a longer half-life is declared but not simulated.

## 20. Falsifier
If morphine-6-glucuronide concentrations in patients with kidney failure did not exceed those in patients with normal renal function on comparable dosing, or if its accumulation were not followed by prolonged opioid effect, the accumulation and hazard links of this record would be wrong for that exemplar.

## 21. Competency questions
- Does this drug have an active metabolite, and how is it eliminated?
- Could prolonged effect after stopping be explained by metabolite accumulation?
- Should the washout period be based on the metabolite's half-life?

## 22. Axiom bindings
- A12 Uncertainty explicitness: metabolite levels are often unmeasured, and the unknown must stay explicit.
- A21 Adverse response monitoring: metabolite toxicity can arise while the parent appears well tolerated.
- A39 Model-error allowance: metabolite kinetics in renal failure differ from healthy values.

## 23. Source register
- S1: Osborne R, Joel S, Grebenik K, Trew D and Slevin M, 1993, The pharmacokinetics of morphine and morphine glucuronides in kidney failure, Clinical Pharmacology and Therapeutics 54(2):158 to 167.
- S2: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; opioid chapter (edition and page to confirm).
- S3: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S4: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (revision to confirm).
- S5: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
The definition ties activity to "the system's targets"; a toxic metabolite acting off-target (normeperidine seizures) fits only if "targets" includes off-target sites (BCSO:0527). There is no relation from a metabolite to its forming pathway or enzyme, so the link to Biotransformation uses BCSOR:003 participates in; a "produced by / produces" relation would be cleaner. BCSOR:126 counteracts was not used: a metabolite is not chosen to oppose a mechanism. The shared vasopressor exemplar offers no clinically important active metabolite; the morphine exemplar is from outside the shock case.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
