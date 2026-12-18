---
id: BCSO:0589
label: Biotransformation
module: M21
parent: BCSO:0576
constraints: A02, A39, A53
predicates: none
links:
  - BCSOR:109 BCSO:0576 | phase of: biotransformation is one phase of the agent disposition process
  - BCSOR:024 BCSO:0610 | biotransformation causes the formation of transformation products
  - BCSOR:026 BCSO:0857 | biotransformation is mediated by enzymatic catalysis (COMT, MAO, esterases, cytochrome P450)
  - BCSOR:025 BCSO:0597 | biotransformation contributes to elimination when its products are inactive and excreted
  - BCSOR:027 BCSO:0408 | biotransformation is moderated by pharmacokinetic interactions (MAO inhibitors slow noradrenaline metabolism)
  - BCSOR:027 BCSO:0606 | biotransformation is moderated by pathway inhibition (CYP2D6 inhibitors raise metoprolol exposure)
  - BCSOR:027 BCSO:0016 | biotransformation is moderated by system state: hepatic hypoperfusion in shock slows flow-limited metabolism
---
# BCSO:0589 Biotransformation

## 1. Identity
ID BCSO:0589, label Biotransformation, module M21 Pharmacokinetics & Exposure, parent BCSO:0576 Agent disposition process (RC-3.0 Tier 2 addition).
Definition: "Process by which a system chemically or structurally converts an administered agent into one or more transformation products."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A process (metabolism of a xenobiotic), mostly enzyme-catalysed. Parent Agent disposition process (BCSO:0576) is the whole of which it is a phase; the is_a reading holds if the parent is read as "disposition process or subprocess". [authoring judgment]

## 3. Scope and distinctions
An instance is the conversion of one agent by one or more pathways in one system: noradrenaline methylated by COMT and deaminated by MAO to normetanephrine and vanillylmandelic acid.
- Elimination BCSO:0597: irreversible loss from the system; biotransformation is one route to it, but a product may be active (BCSO:0586) or the conversion reversible. Test: is the parent agent lost, or only converted?
- Excretion BCSO:0598: removal unchanged; biotransformation changes the molecule.
- Metabolism BCSO:0734 (Tier 2, M24): the system's own chemical processes; biotransformation is limited to administered agents.
- Neuronal reuptake of noradrenaline: transport, not transformation, though it feeds MAO metabolism.

## 4. Necessary conditions
- An administered agent as substrate.
- A chemical or structural change producing at least one transformation product.
- A pathway (enzyme, chemical hydrolysis) at a declared site.

## 5. Required attributes
- `agent_ref`, `pathways[]` (enzyme, site, fraction metabolized fm), `products[]`, `CL_int` per pathway, `kinetic_order`, `phenotype` (for polymorphic enzymes), `regime`, `interval`.

## 6. Connections
- is_a BCSO:0576 Agent disposition process (parent), and phase of (BCSOR:109) BCSO:0576.
- causes (BCSOR:024) BCSO:0610 Transformation product.
- mediated by (BCSOR:026) BCSO:0857 Catalysis: enzymes.
- contributes to (BCSOR:025) BCSO:0597 Elimination.
- moderated by (BCSOR:027) BCSO:0408 Pharmacokinetic interaction and (BCSOR:027) BCSO:0606 Pathway inhibition.
- moderated by (BCSOR:027) BCSO:0016 System state: liver perfusion and function.

## 7. Domain profile bindings
Not warranted: biotransformation pathways are coded per enzyme or reaction in pharmacogenomic resources, and the general process has no clean code.

## 8. Physiological exemplar
Noradrenaline is metabolized in the liver and other tissues by COMT and MAO; the main end products, normetanephrine and vanillylmandelic acid, are inactive and excreted in urine [S1, high]. Esmolol is hydrolysed by esterases in the cytosol of red blood cells to an acid metabolite and methanol, so its metabolism does not depend on liver or kidney function [S2, moderate]. Metoprolol is metabolized mainly by CYP2D6; poor metabolizers and patients on CYP2D6 inhibitors have higher concentrations [S3, moderate].

## 9. Failure and pathophysiology
Flow-limited hepatic metabolism falls with hepatic blood flow in shock and low output states [S4, high]; enzyme capacity falls in liver failure and can be suppressed by inflammation; inhibitors and inducers change pathway capacity [S5, high]. Genetic variants (CYP2D6 poor or ultrarapid metabolizers) change exposure and prodrug activation [S3, moderate]. The reasoning failure is assuming a drug's metabolism is intact in a patient with hepatic hypoperfusion. [authoring judgment]

## 10. Observables and measurement
Metabolite-to-parent ratios in plasma or urine, intrinsic clearance from in-vitro systems, genotype or phenotype tests for polymorphic enzymes, and changes in parent clearance under interaction [S5, high].

## 11. Temporal behaviour
Each pathway works on the time scale of its clearance: minutes for noradrenaline and esmolol [S1, high] [S2, moderate], hours for metoprolol [S3, moderate]. Induction develops over days and regresses over days; reversible inhibition is immediate [S5, high].

## 12. Clinical reasoning use
Question: which pathway converts this drug, are its products active, and is that pathway working in this patient now? Ignoring it leads to accumulation under inhibition or hepatic failure, failed prodrug activation, and missed active metabolites. [authoring judgment] Esmolol is chosen in unstable patients partly because its metabolism is independent of liver and kidney [S2, moderate].

## 13. Intervention and pharmacological evidence
Dose reduction or agent choice under strong enzyme inhibitors and in hepatic impairment follows labels and interaction studies [Evidence: guideline] [S3, moderate] [S5, high]. Monoamine oxidase inhibitors potentiate the pressor effect of catecholamines per label warnings [Evidence: guideline] [S1, high].

## 14. Non-biological realization
A system rewriting an input into derived representations: a prompt summarized, embedded or compiled into rules, after which the raw input is discarded. Like metabolism, the products may be inert or may keep steering behaviour. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Pathway rate v = Vmax·C_u/(Km + C_u), linear when C_u is much less than Km with CL_int = Vmax/Km. Hepatic clearance (well-stirred) CL_H = Q_H·f_u·CL_int/(Q_H + f_u·CL_int). Metabolic clearance is the sum over pathways; fraction metabolized by pathway i is fm_i = CL_i / CL. [S4, high] [S5, high]

## 16. Parameters and ranges
- noradrenaline average metabolic clearance | CL_NE | 3.1 | L/min | [S1, high]
- esmolol elimination half-life | t_half_esmolol | about 9 | min | [S2, moderate]
- intrinsic clearance of a pathway | CL_int | Vmax/Km (agent- and enzyme-specific) | L/min | [S5, high]
- fraction of clearance by pathway i | fm_i | CL_i/CL | dimensionless | [S5, high]

## 17. Computational realization
A `BiotransformationPathway` list per agent: `{enzyme, site, fm, CL_int, products[], phenotype_dependency}`. RT07 (reasoning engine) recomputes clearance when a pathway is inhibited, induced or impaired; RT05 (semantic validator) refuses an interaction check that ignores a declared major pathway (fm above about 0.5) and flags hepatic-flow-dependent agents in declared low-flow states (A39). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It supplies the clearance and metabolite information that P018 MechanismMatched and P017 ReassessmentRequired depend on when exposure, not mechanism, explains nonresponse. [authoring judgment]

## 19. Executable check
`register_pathway(agent, pathway)` refuses a pathway without a product, refuses fm values that sum above 1 across pathways, refuses a pathway for an agent declared not metabolized (excreted unchanged), and refuses a linear CL_int at concentrations declared above Km.

## 20. Falsifier
If noradrenaline clearance were unchanged in the presence of combined COMT and MAO inhibition, or esmolol clearance fell in severe liver failure despite intact red-cell esterases, the pathway assignments in field 8 would be wrong.

## 21. Competency questions
- Which enzyme pathways convert this drug, and what fraction goes by each?
- Will an interacting drug or liver hypoperfusion change this drug's exposure?
- Are any products active, so that their own disposition must be followed?

## 22. Axiom bindings
- A02 State-time binding: pathway capacity is time indexed (induction, inhibition, regime change).
- A39 Model-error allowance: in-vitro or healthy-population metabolic parameters may not hold in shock or hepatic failure.
- A53 Scale binding: enzyme kinetics at the cellular scale and organ clearance at the whole-body scale are distinct.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, sections 7 and 12.3.
- S2: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (revision to confirm).
- S3: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology and drug interactions (revision to confirm).
- S4: Wilkinson GR and Shand DG, 1975, Commentary: a physiological approach to hepatic drug clearance, Clinical Pharmacology and Therapeutics 18(4):377 to 390.
- S5: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: as with BCSO:0584, the parent is the whole of which this is a phase; is_a plus BCSOR:109 phase of states both readings. The relation set has no "produces / produced by" relation from a process to its product; BCSOR:024 causes is used for biotransformation to transformation product, and BCSOR:124 transformed into cannot be used because its domain is the agent, not the process. The MAO-inhibitor label interaction for noradrenaline is cited at label level; its exact section number is to confirm.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
