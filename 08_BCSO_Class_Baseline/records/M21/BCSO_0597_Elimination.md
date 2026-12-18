---
id: BCSO:0597
label: Elimination
module: M21
parent: BCSO:0576
constraints: A02, A39, A53
predicates: none
links:
  - BCSOR:109 BCSO:0576 | phase of: elimination is the terminal phase of the agent disposition process
  - BCSOR:026 BCSO:0589 | elimination is mediated by biotransformation (COMT and MAO for noradrenaline)
  - BCSOR:026 BCSO:0598 | elimination is mediated by excretion of unchanged agent (renal, biliary)
  - BCSOR:027 BCSO:0016 | elimination is moderated by system state: hepatic and renal hypoperfusion in shock
  - BCSOR:027 BCSO:0408 | elimination is moderated by pharmacokinetic interactions that inhibit or induce eliminating pathways
  - BCSOR:044 BCSO:0612 | precedes: elimination after stopping determines the washout period
---
# BCSO:0597 Elimination

## 1. Identity
ID BCSO:0597, label Elimination, module M21 Pharmacokinetics & Exposure, parent BCSO:0576 Agent disposition process (RC-3.0 Tier 2 addition).
Definition: "Irreversible loss of an agent from the system by biotransformation and/or excretion."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A process (irreversible loss), quantified by clearance and half-life. Parent Agent disposition process (BCSO:0576) is the whole of which it is the terminal phase. [authoring judgment]

## 3. Scope and distinctions
An instance is the irreversible removal of one agent from one system over an interval: noradrenaline removed by uptake and enzymatic metabolism with a half-life of about 2.4 minutes.
- Clearance BCSO:0577: the proportionality constant summarizing elimination; elimination is the process.
- Distribution BCSO:0594: reversible; the agent can return to plasma. Test: irreversibility.
- Biotransformation BCSO:0589 and Excretion BCSO:0598: the two mechanisms of elimination; excretion is a child of this class.
- Regulated component elimination BCSO:0735 (Tier 2, M24): removal of the system's own components, not administered agents.
- Signal termination BCSO:0654 (Tier 2, M22): ending of a signalling event, which can involve elimination of a messenger but is defined by function.

## 4. Necessary conditions
- An administered agent present in the system.
- Irreversible loss of the parent agent by conversion or removal.
- At least one declared pathway.

## 5. Required attributes
- `agent_ref`, `pathways[]` (biotransformation or excretion, organ, fraction), `CL` or `Vmax`/`Km`, `kinetic_order`, `t_half`, `regime` (organ function, perfusion), `interval`.

## 6. Connections
- is_a BCSO:0576 Agent disposition process (parent), and phase of (BCSOR:109) BCSO:0576.
- mediated by (BCSOR:026) BCSO:0589 Biotransformation and (BCSOR:026) BCSO:0598 Excretion.
- moderated by (BCSOR:027) BCSO:0016 System state and (BCSOR:027) BCSO:0408 Pharmacokinetic interaction.
- precedes (BCSOR:044) BCSO:0612 Washout period.
- Incoming: Clearance BCSO:0577 and Elimination half-life BCSO:0578 summarize this process; their records name it as a wanted link.

## 7. Domain profile bindings
Not warranted: elimination is a process without a clean code; its summary parameters carry PK parameter codes in their own records.

## 8. Physiological exemplar
Noradrenaline: average metabolic clearance 3.1 L/min and mean half-life about 2.4 minutes; removed by neuronal and extraneuronal uptake and by COMT and MAO metabolism, with inactive metabolites excreted in urine [S1, high]. Esmolol: hydrolysed by red-cell esterases, half-life about 9 minutes, independent of hepatic and renal function [S2, moderate]. Metoprolol: hepatic metabolism, half-life about 3 to 7 hours [S3, moderate].

## 9. Failure and pathophysiology
Elimination falls with hepatic hypoperfusion (flow-limited drugs), liver failure, acute kidney injury and pathway inhibition; it can rise in early hyperdynamic sepsis (augmented renal clearance) [S4, high] [S5, moderate]. The reasoning failure is to expect a drug's effect to end on its healthy time course after stopping in a patient with organ failure, or to read a falling heart rate on a beta-blocker as recovery. [authoring judgment]

## 10. Observables and measurement
Terminal slope of log concentration against time (λz), clearance from AUC, urinary recovery of unchanged drug and metabolites, and offset of effect after stopping [S6, high].

## 11. Temporal behaviour
Elimination half-life sets the time to steady state and washout: about 4 to 5 half-lives for near-complete washout [S6, high]; minutes for noradrenaline and esmolol, hours for metoprolol [S1, high] [S2, moderate] [S3, moderate]. In capacity-limited elimination the half-life rises with concentration [S6, high].

## 12. Clinical reasoning use
Question: how fast is the agent leaving, by which route, and is that route working? Ignoring it leads to accumulation in organ failure and to wrong timing of offset after stopping (persisting beta-blockade masking tachycardia as a sign of compensation after metoprolol). [authoring judgment] Noradrenaline's rapid elimination is why its infusion cannot be interrupted without rapid loss of effect [S1, high].

## 13. Intervention and pharmacological evidence
Dose reduction for renally or hepatically eliminated drugs in organ impairment follows labelling [Evidence: guideline] [S6, high]. Choosing an agent with organ-independent elimination (esmolol) where offset must be fast is based on its disposition [Evidence: mechanistic] [S2, moderate].

## 14. Non-biological realization
Irreversible removal or decay of an input's influence in an AI system: eviction from a cache under a TTL policy, deletion from memory, or decay of a stored trace. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Elimination rate = CL·C for linear kinetics, giving dA/dt = −(CL/V)·A and C(t) = C0·e^(−k·t), k = CL/V, t1/2 = ln2/k. For saturable elimination, rate = Vmax·C/(Km + C). Total clearance is the sum of pathway clearances, CL = CL_metabolic + CL_renal + CL_other; fraction excreted unchanged fe = CL_renal/CL. [S6, high]

## 16. Parameters and ranges
- noradrenaline average metabolic clearance | CL_NE | 3.1 | L/min | [S1, high]
- noradrenaline mean half-life | t_half_NE | about 2.4 | min | [S1, high]
- esmolol elimination half-life | t_half_esmolol | about 9 | min | [S2, moderate]
- metoprolol elimination half-life | t_half_metoprolol | about 3 to 7 | h | [S3, moderate]
- elimination rate constant | k | CL/V | 1/min | [S6, high]
- fraction excreted unchanged | fe | CL_renal/CL | dimensionless | [S6, high]

## 17. Computational realization
An `EliminationProcess` within the disposition model: `{pathways[], CL or Vmax/Km, order, regime}`. RT07 (reasoning engine) predicts offset and washout; RT05 (semantic validator) flags an elimination parameter from a regime not matching the patient (renal failure, shock) (A39) and refuses an offset prediction that ignores a declared impaired pathway; RT06 (event-sourced state store) versions clearance as organ function changes. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Elimination sets how long a prior agent's effect persists, which P017 ReassessmentRequired and P018 MechanismMatched must allow for (a residual beta-blocker blunting compensation). [authoring judgment]

## 19. Executable check
`elimination(model, regime)` refuses a model with no pathway, refuses pathway fractions summing above 1, refuses a first-order half-life for an agent declared capacity-limited in the current range, and refuses a washout claim before about four half-lives under the patient's current clearance.

## 20. Falsifier
If plasma noradrenaline fell back to baseline over hours rather than minutes after stopping a steady infusion in patients with normal organ function, the elimination parameters in field 8 would be wrong.

## 21. Competency questions
- By which pathways is this agent eliminated, and are they impaired in this patient?
- How long after stopping will the effect have worn off?
- Does residual beta-blocker explain an absent tachycardic response?

## 22. Axiom bindings
- A02 State-time binding: elimination rate and parameters are time indexed and change with organ function.
- A39 Model-error allowance: healthy-population elimination parameters are out of distribution in shock and organ failure.
- A53 Scale binding: whole-body elimination and organ-level clearance are distinct claims.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, sections 2 and 12.3.
- S2: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (revision to confirm).
- S3: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology (revision to confirm).
- S4: Wilkinson GR and Shand DG, 1975, Commentary: a physiological approach to hepatic drug clearance, Clinical Pharmacology and Therapeutics 18(4):377 to 390.
- S5: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S6: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: parent is the whole disposition process (is_a plus BCSOR:109 phase of), as for the other phase classes. The definition's "and/or excretion" makes Excretion BCSO:0598 both a child (is_a) and a mechanism (mediated by); the release should say whether excretion is a kind of elimination or a part of it. Neuronal reuptake of noradrenaline is counted here as elimination when followed by metabolism, but it can also be storage and re-release. The relation set has no "quantified by" link from a process to its summary parameter, so links to Clearance and Half-life exist only in the incoming direction once the lead adds them from Tier 1 field 24.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
