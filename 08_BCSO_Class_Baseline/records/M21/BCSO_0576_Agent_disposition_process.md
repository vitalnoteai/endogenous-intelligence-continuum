---
id: BCSO:0576
label: Agent disposition process
module: M21
parent: BCSO:0015
constraints: A02, A37, A39
predicates: none
links:
  - BCSOR:002 BCSO:0001 | process of: disposition occurs within the declared focal system
  - BCSOR:011 BCSO:0303 | disposition is estimated by a dynamical (compartmental) model
  - BCSOR:027 BCSO:0408 | a pharmacokinetic interaction changes the rate or extent of disposition
  - BCSOR:027 BCSO:0016 | disposition is moderated by system state: hepatic and renal perfusion in shock
  - BCSOR:025 BCSO:0579 | disposition shapes the exposure that results from each administration
---
# BCSO:0576 Agent disposition process

## 1. Identity
ID BCSO:0576, label Agent disposition process, module M21 Pharmacokinetics & Exposure, parent BCSO:0015 System process (RC-3.0 Tier 1 addition).
Definition: "Process comprising the release, absorption, distribution, biotransformation and elimination of an administered agent within a focal system."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A process with phases (release, absorption, distribution, biotransformation, elimination), the LADME sequence of pharmacokinetics. Parent System process (BCSO:0015) fits: disposition is something the focal system does to the agent. [authoring judgment]

## 3. Scope and distinctions
An instance is the whole lifecycle of one agent in one system over a declared interval: infused noradrenaline mixing in plasma, taken up by neuronal and extraneuronal transporters, metabolized by COMT and MAO, its metabolites excreted in urine.
- Exposure BCSO:0579: the contact that results at a site; disposition is what produces it.
- Kinetic parameter BCSO:0603, Clearance BCSO:0577, Volume of distribution BCSO:0583: quantities that summarize the process under a model. The process exists without the model.
- Pharmacodynamic processes (Binding BCSO:0519, Modulation BCSO:0525): what the agent does to the system. Disposition is what the system does to the agent.
- Regulated component elimination BCSO:0735 (Tier 2): elimination of endogenous components, not administered agents.

## 4. Necessary conditions
- An administered agent (BCSO:0574) inside a declared focal system.
- At least one disposition phase occurring (distribution or elimination). An agent with no fate in the system is not undergoing disposition.
- A time course (A02).

## 5. Required attributes
- `agent_ref`, `focal_system_ref`, `phases[]` (each optional: release, absorption, distribution, biotransformation, elimination), `model_ref` (compartmental structure), `parameters[]` (kinetic parameters), `regime` (healthy, shock, organ failure), `interval`.

## 6. Connections
- is_a BCSO:0015 System process (parent).
- process of (BCSOR:002) BCSO:0001 System: the patient as focal system.
- estimated by (BCSOR:011) BCSO:0303 Dynamical model: a one-compartment model for noradrenaline.
- moderated by (BCSOR:027) BCSO:0408 Pharmacokinetic interaction: MAO inhibitors slow noradrenaline metabolism.
- moderated by (BCSOR:027) BCSO:0016 System state: hypoperfusion of liver and kidney in shock lowers clearance of flow-dependent drugs.
- contributes to (BCSOR:025) BCSO:0579 Exposure.
- Incoming: BCSO:0574 participates in it; BCSO:0575 precedes it; BCSO:0603 is about it.
- Wanted: has phase (BCSOR:109) BCSO:0584 Absorption, BCSO:0594 Distribution, BCSO:0589 Biotransformation, BCSO:0597 Elimination, all Tier 2.

## 7. Domain profile bindings
Not warranted: disposition is a process class with no clean single code in SNOMED CT or LOINC; specific parameters carry CDISC codes in their own records.

## 8. Physiological exemplar
Noradrenaline infused IV: no absorption phase (IV, F = 1); distribution volume 8.8 L, about 25 percent protein bound; biotransformation in liver and other tissues by COMT and MAO to inactive normetanephrine and vanillylmandelic acid; mean half-life about 2.4 minutes; steady state within about 5 minutes [S1, high]. Kinetics in septic shock and trauma patients are described by a one-compartment model with an endogenous production term [S2, moderate]. Esmolol, by contrast, is hydrolysed by red blood cell esterases, half-life about 9 minutes [S3, moderate].

## 9. Failure and pathophysiology
Shock changes disposition. Hepatic clearance of high-extraction drugs follows hepatic blood flow, so splanchnic hypoperfusion reduces it [S4, high]; renal hypoperfusion and acute kidney injury reduce renal clearance; capillary leak and fluid resuscitation increase the volume of distribution of hydrophilic drugs; early hyperdynamic sepsis can instead augment renal clearance [S5, moderate]. The reasoning failure is using healthy-volunteer parameters in a shocked patient. [authoring judgment]

## 10. Observables and measurement
Disposition is observed through serial concentration samples (plasma, sometimes urine) fitted to a model; for vasopressors this is research-only, and in practice disposition is inferred from onset and offset of effect [S2, moderate]. [authoring judgment]

## 11. Temporal behaviour
Time scale set by the slowest relevant phase: minutes for noradrenaline and esmolol, hours for metoprolol [S1, high] [S3, moderate]. Disposition parameters drift over the course of shock as perfusion and organ function change. [authoring judgment]

## 12. Clinical reasoning use
Question: where is the agent going, how fast is it leaving, and has the patient's state changed that? Ignoring it means expecting a drug to behave in shock as in health: accumulating renally cleared drugs, or under-dosing hydrophilic antibiotics after large-volume resuscitation [S5, moderate].

## 13. Intervention and pharmacological evidence
Dose adjustment for organ dysfunction and critical illness is recommended from PK principles and observational PK studies, for example for antibiotics in the critically ill [Evidence: observational] [S5, moderate]. Titrating short half-life vasopressors to effect sidesteps uncertain disposition [Evidence: expert consensus] [authoring judgment].

## 14. Non-biological realization
The lifecycle of an injected input in a software system: ingestion, propagation into caches, transformation by preprocessing, eviction by a TTL policy. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A compartmental mass balance: for compartment i, dA_i/dt = u_i(t) + Σ_j k_ji A_j − Σ_j k_ij A_i − k_i0 A_i, with C_i = A_i / V_i. The one-compartment IV case is dA/dt = u(t) − (CL/V)·A, giving C(t) = (D/V)·e^(−k t) after a bolus with k = CL/V, and C_ss = R/CL under constant infusion R. With endogenous production R_endo, C_ss = (R + R_endo)/CL [S6, high] [S2, moderate].

## 16. Parameters and ranges
- noradrenaline volume of distribution | Vd_NE | 8.8 | L | [S1, high]
- noradrenaline average metabolic clearance | CL_NE | 3.1 | L/min | [S1, high]
- noradrenaline mean half-life | t_half_NE | about 2.4 | min | [S1, high]
- noradrenaline time to steady state after start of infusion | t_ss_NE | about 5 | min | [S1, high]
- esmolol elimination half-life | t_half_esmolol | about 9 | min | [S3, moderate]

## 17. Computational realization
A `DispositionModel` attached to an agent and patient: `{agent_ref, structure (compartments, flows), parameters[], regime, valid_interval}`. RT07 (reasoning engine) simulates C(t) from the administration event stream; RT05 (semantic validator) refuses parameters whose population or regime does not match the patient's declared regime (healthy-volunteer clearance in a shocked patient is flagged, A39); RT06 (event-sourced state store) versions the model when the regime changes. [authoring judgment]

## 18. Predicate roles
No predicate names this class. It feeds predicted exposure to the P017 ReassessmentRequired evaluator, which must know whether a response window was reached given disposition, and to P018 MechanismMatched through the exposure at the target. [authoring judgment]

## 19. Executable check
`simulate_disposition(model, events, interval)` refuses a model with no elimination pathway for an agent declared to be eliminated, refuses parameters without population and regime, refuses events in units the model does not accept, and refuses steady-state claims before about four half-lives have elapsed.

## 20. Falsifier
If plasma noradrenaline concentrations during constant infusion in shock patients failed to approach a plateau within several half-lives, or the plateau did not scale with infusion rate, the one-compartment linear representation in field 15 would be wrong for this agent.

## 21. Competency questions
- After a change in infusion rate, how long until exposure is at its new steady state?
- Has the patient's haemodynamic state changed the agent's clearance or volume?
- Which disposition phase limits this agent's offset after stopping?

## 22. Axiom bindings
- A02 State-time binding: concentrations and parameters are time indexed.
- A37 Multi-scale consistency: whole-body clearance is not projected to organ or receptor-site concentration without a model.
- A39 Model-error allowance: healthy-population parameters are out of distribution in shock and must be flagged.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Beloeil H, Mazoit JX, Benhamou D and Duranteau J, 2005, Norepinephrine kinetics and dynamics in septic shock and trauma patients, British Journal of Anaesthesia 95(6):782 to 788.
- S3: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (revision to confirm).
- S4: Wilkinson GR and Shand DG, 1975, Commentary: a physiological approach to hepatic drug clearance, Clinical Pharmacology and Therapeutics 18(4):377 to 390.
- S5: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S6: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Phases are listed in the definition but the classes for them are Tier 2; wanted links BCSOR:109 to BCSO:0584, 0594, 0589 and 0597. "Release" applies only to formulations and is absent for IV agents; the definition should say "comprising, as applicable". Beloeil 2005 parameter values are not reproduced here because they were not verified; only the model structure is cited.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
