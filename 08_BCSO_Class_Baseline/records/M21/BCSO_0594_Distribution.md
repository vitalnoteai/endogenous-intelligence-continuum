---
id: BCSO:0594
label: Distribution
module: M21
parent: BCSO:0576
constraints: A02, A37, A53
predicates: none
links:
  - BCSOR:109 BCSO:0576 | phase of: distribution is one phase of the agent disposition process
  - BCSOR:027 BCSO:0595 | distribution is moderated by distribution barriers (blood-brain barrier, placenta)
  - BCSOR:027 BCSO:0611 | distribution is moderated by the unbound fraction, since only unbound agent crosses membranes
  - BCSOR:027 BCSO:0016 | distribution is moderated by system state: capillary leak and resuscitation fluid expand the volume of hydrophilic agents in shock
  - BCSOR:026 BCSO:0741 | distribution is mediated by transport across capillary and cell membranes, passive and carrier-mediated
  - BCSOR:025 BCSO:0609 | distribution contributes to target-site exposure, which may lag and differ from plasma exposure
---
# BCSO:0594 Distribution

## 1. Identity
ID BCSO:0594, label Distribution, module M21 Pharmacokinetics & Exposure, parent BCSO:0576 Agent disposition process (RC-3.0 Tier 2 addition).
Definition: "Reversible transfer of an agent between the reference compartment and other compartments or tissues of a system."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A process (reversible mass transfer), summarized by volume of distribution and inter-compartmental clearance. Parent Agent disposition process (BCSO:0576) is the whole of which it is a phase. [authoring judgment]

## 3. Scope and distinctions
An instance is the reversible movement of one agent between plasma and other spaces in one system: esmolol equilibrating from plasma into tissues with a half-life of about 2 minutes.
- Volume of distribution BCSO:0583: the summary proportionality constant; distribution is the process behind it.
- Absorption BCSO:0584: one-way transfer into the reference compartment from the site of administration.
- Elimination BCSO:0597: irreversible loss; distribution is reversible. Test: can the agent return to plasma?
- Neuronal reuptake of noradrenaline: transport into neurons followed by metabolism or storage; uptake that ends in metabolism is elimination. [authoring judgment]

## 4. Necessary conditions
- At least two compartments or spaces, one being the reference compartment.
- Bidirectional transfer of the agent between them.
- A time course of approach to distribution equilibrium (A02).

## 5. Required attributes
- `agent_ref`, `compartments[]`, `V1`, `Vss`, `Q` or `k12`, `k21` (inter-compartmental), `fu` (unbound fraction in plasma), `barriers[]`, `regime` (capillary leak, fluid balance), `interval`.

## 6. Connections
- is_a BCSO:0576 Agent disposition process (parent), and phase of (BCSOR:109) BCSO:0576.
- moderated by (BCSOR:027) BCSO:0595 Distribution barrier.
- moderated by (BCSOR:027) BCSO:0611 Unbound fraction.
- moderated by (BCSOR:027) BCSO:0016 System state: capillary leak.
- mediated by (BCSOR:026) BCSO:0741 Transport.
- contributes to (BCSOR:025) BCSO:0609 Target-site exposure.

## 7. Domain profile bindings
Not warranted: distribution is a process without a clean code; its summary parameters (volumes) carry PK parameter codes in their own record.

## 8. Physiological exemplar
Noradrenaline has a volume of distribution of 8.8 L and is about 25 percent bound to plasma proteins [S1, high]; it does not cross the blood-brain barrier appreciably, so its central effects at pressor doses are small [S2, moderate]. Esmolol distributes with a half-life of about 2 minutes before its elimination phase (half-life about 9 minutes) [S3, moderate]. In septic shock, capillary leak and large-volume resuscitation increase the volume of distribution of hydrophilic drugs such as beta-lactams and aminoglycosides [S4, moderate].

## 9. Failure and pathophysiology
An expanded volume (capillary leak, fluid overload, hypoalbuminaemia for highly bound drugs) lowers peak concentrations after a standard loading dose; redistribution from tissue reservoirs prolongs effect after long infusions of lipophilic drugs [S4, moderate] [S5, high]. The reasoning failure is using a healthy loading dose in a resuscitated septic patient. [authoring judgment]

## 10. Observables and measurement
Inferred from the early (distribution) phase of the concentration-time curve and from V1, Vss and inter-compartmental clearance; tissue concentrations from microdialysis or imaging in research settings [S5, high].

## 11. Temporal behaviour
Minutes for well-perfused tissues, hours for poorly perfused or lipid-rich tissues [S5, high]; about 2 minutes for esmolol [S3, moderate]. Distribution parameters change over the course of shock with fluid balance and capillary integrity [S4, moderate].

## 12. Clinical reasoning use
Question: where does the agent go, how much of it is in plasma, and how long until tissue levels follow plasma? Ignoring it leads to underdosed loading doses in septic shock and to unexpected prolonged effect after stopping long infusions. [authoring judgment]

## 13. Intervention and pharmacological evidence
Higher loading doses of hydrophilic antibiotics in septic shock are recommended on PK grounds because of expanded volume [Evidence: observational] [S4, moderate]. Loading doses are scaled to volume of distribution [Evidence: expert consensus] [S5, high].

## 14. Non-biological realization
Spread of an input's influence from the working context into caches, retrieval stores or deeper layers, from which it can return; the apparent volume is how much stored influence exists per unit visible in the measured channel. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Two-compartment form: dA1/dt = u(t) − (k10 + k12)·A1 + k21·A2; dA2/dt = k12·A1 − k21·A2, C1 = A1/V1. Vss = V1·(1 + k12/k21); inter-compartmental clearance Q = k12·V1. Only unbound concentration equilibrates across membranes: at equilibrium C_u,tissue = C_u,plasma for passive diffusion. [S5, high]

## 16. Parameters and ranges
- noradrenaline volume of distribution | Vd_NE | 8.8 | L | [S1, high]
- noradrenaline plasma protein binding | fu_bound_NE | about 25 | percent | [S1, high]
- esmolol distribution half-life | t_half_alpha_esmolol | about 2 | min | [S3, moderate]
- volume at steady state, two-compartment | Vss | V1·(1 + k12/k21) | L | [S5, high]

## 17. Computational realization
A `DistributionProcess` within a disposition model: `{compartments, V1, Vss, Q, fu, barriers, regime}`. RT07 (reasoning engine) simulates distribution phases and target-site lag; RT05 (semantic validator) refuses a loading dose computed from a volume whose regime does not match the patient (A37) and refuses tissue concentration claims from plasma without a declared model (A53). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Distribution timing affects P017 ReassessmentRequired: effect at a tissue target lags plasma exposure. [authoring judgment]

## 19. Executable check
`distribution(model)` refuses negative or zero volumes, refuses Vss smaller than V1, refuses inter-compartmental rates without time units, and refuses a target-site concentration inferred from plasma with no declared distribution model.

## 20. Falsifier
If noradrenaline produced marked central nervous system effects at standard pressor doses through direct action in the brain, the claim in field 8 that it does not cross the blood-brain barrier appreciably would be wrong.

## 21. Competency questions
- Has capillary leak or fluid loading expanded this drug's volume, so that the loading dose needs raising?
- How long after a plasma change will tissue or target-site exposure follow?
- Does this agent reach the brain or fetus?

## 22. Axiom bindings
- A02 State-time binding: distribution has phases and time constants.
- A37 Multi-scale consistency: plasma concentration is not projected to tissue concentration without a distribution model.
- A53 Scale binding: whole-body volume and tissue partitioning are distinct claims.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; adrenergic agonists chapter (edition and page to confirm).
- S3: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (revision to confirm).
- S4: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S5: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: as for the other phase classes, the parent is the whole of which this is a phase (is_a plus BCSOR:109 phase of). The definition's "reversible" excludes uptake that ends in sequestration or metabolism (neuronal reuptake of noradrenaline), which is ambiguous between distribution and elimination. Field 16 symbol fu_bound_NE (bound percent, from BCSO:0574) is named "fu" but holds the bound fraction; the unbound fraction would be about 75 percent, which the owner of BCSO:0611 should reconcile.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
