---
id: BCSO:0619
label: Extraction ratio
module: M21
parent: BCSO:0603
constraints: A43, A45, A53, A39
predicates: none
links:
  - BCSOR:101 BCSO:0577 | derived from: organ extraction ratio equals organ clearance divided by organ blood flow
  - BCSOR:101 BCSO:0611 | derived from: in the well-stirred model the unbound fraction enters the extraction ratio for low-extraction agents
  - BCSOR:025 BCSO:0588 | contributes to: hepatic availability F_H = 1 − E_H sets the ceiling on oral bioavailability
  - BCSOR:027 BCSO:0016 | moderated by: organ blood flow and binding change with system state; in shock high-extraction clearance falls with hepatic flow
  - BCSOR:077 BCSO:0240 | the quantity kind is a dimensionless fraction between 0 and 1
---
# BCSO:0619 Extraction ratio

## 1. Identity
ID BCSO:0619, label Extraction ratio, module M21 Pharmacokinetics & Exposure, parent BCSO:0603 Kinetic parameter (RC-3.0 Tier 3 addition).
Definition: "Fraction of agent entering an eliminating organ that is removed in a single pass."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A dimensionless kinetic parameter of one organ and agent. Parent Kinetic parameter fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the extraction ratio of one agent by one organ in one population: hepatic E_H of a high-extraction drug about 0.7 or more [S1, high].
- Clearance BCSO:0577: CL_organ = Q·E; extraction ratio is clearance normalized to flow.
- Bioavailability BCSO:0588: oral F includes 1 − E_H but also absorption and gut-wall loss.
- Presystemic elimination BCSO:0624: the process; extraction ratio quantifies the hepatic part.
- Unbound fraction BCSO:0611: an input to E under the well-stirred model.

## 4. Necessary conditions
- One eliminating organ with defined inflow.
- Single-pass removal expressed as (C_in − C_out)/C_in at steady state.

## 5. Required attributes
- `agent_ref`, `organ`, `value`, `blood_or_plasma_basis`, `flow_ref`, `population_ref`, `model` (well-stirred, parallel-tube).

## 6. Connections
- is_a BCSO:0603 Kinetic parameter (parent).
- derived from (BCSOR:101) BCSO:0577 Clearance and (BCSOR:101) BCSO:0611 Unbound fraction.
- contributes to (BCSOR:025) BCSO:0588 Bioavailability.
- moderated by (BCSOR:027) BCSO:0016 System state.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: dimensionless fraction.

## 7. Domain profile bindings
Not warranted: organ extraction ratio has no clean code in CDISC PK parameter or clinical terminologies.

## 8. Physiological exemplar
High hepatic extraction (E_H above about 0.7: lidocaine, propranolol) makes clearance flow-limited and oral bioavailability low; low extraction (below about 0.3: warfarin, phenytoin) makes clearance depend on unbound fraction and enzyme activity [S1, high] [S2, high]. Metoprolol's oral availability of about 50 percent is mostly first-pass hepatic loss, implying E_H near 0.5 if absorption is complete [S3, moderate] [authoring judgment]. In shock, falling hepatic flow lowers clearance of high-extraction drugs roughly in proportion [S2, high].

## 9. Failure and pathophysiology
Treating a high-extraction drug as capacity-limited predicts no change when liver blood flow falls; in shock or heart failure its clearance falls with flow. For low-extraction drugs, changes in binding alter total but not unbound steady-state levels, misleading total-level monitoring. [S2, high] [authoring judgment]

## 10. Observables and measurement
Directly from arterial and venous organ concentrations (rarely clinically), or computed as CL_organ/Q_organ; hepatic flow about 1.5 L/min in adults at rest [S4, moderate].

## 11. Temporal behaviour
Changes over minutes to hours with organ blood flow, and over days with enzyme induction or inhibition. [authoring judgment]

## 12. Clinical reasoning use
Question: will a change in liver flow, binding or enzyme activity change this drug's clearance? The extraction ratio decides which [S2, high].

## 13. Intervention and pharmacological evidence
Dose reduction of high-extraction drugs in low-output states is supported by the flow-limited clearance model [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
Single-pass filter efficiency: fraction of contaminant or spam removed in one pass through a filter stage. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
E = (C_in − C_out)/C_in; CL_organ = Q·E. Well-stirred liver: E_H = fu·CL_int/(Q_H + fu·CL_int); F_H = 1 − E_H. [S2, high]

## 16. Parameters and ranges
- adult hepatic blood flow, resting | Q_H | about 1.5 | L/min | [S4, moderate]
- high hepatic extraction threshold | E_H_high | above 0.7 | dimensionless | [S1, high]
- low hepatic extraction threshold | E_H_low | below 0.3 | dimensionless | [S1, high]
- hepatic extraction, well-stirred | E_H | fu·CL_int/(Q_H + fu·CL_int) | dimensionless | [S2, high]

## 17. Computational realization
A `KineticParameter(kind=extraction_ratio){organ, value, basis}`. RT07 classifies clearance as flow-limited or capacity-limited and predicts the effect of flow, binding and enzyme changes; RT05 refuses an E outside 0 to 1 and refuses blood-based E combined with plasma flow without conversion (A43). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It sharpens P017 ReassessmentRequired by explaining exposure changes during hypoperfusion. [authoring judgment]

## 19. Executable check
`extraction(CL_organ, Q)` returns E. It refuses E greater than 1 (blood-plasma mismatch or non-hepatic clearance attributed to the liver), refuses unit-mismatched inputs, and refuses flow-limited predictions for an agent with E below 0.3.

## 20. Falsifier
If clearance of a drug classed as high extraction did not fall when hepatic blood flow fell (for example with reduced cardiac output) in a controlled study, its classification would be wrong.

## 21. Competency questions
- Is this drug's hepatic clearance limited by flow or by enzyme capacity?
- How much of an oral dose is lost on first pass through the liver?

## 22. Axiom bindings
- A43 Unit compatibility: blood and plasma bases are not mixed.
- A45 Reference contextuality: organ and population are named.
- A53 Scale binding: an organ property, distinct from whole-body clearance.
- A39 Model-error allowance: well-stirred and parallel-tube models differ.

## 23. Source register
- S1: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S2: Wilkinson GR and Shand DG, 1975, Commentary: a physiological approach to hepatic drug clearance, Clinical Pharmacology and Therapeutics 18(4):377 to 390.
- S3: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology (revision to confirm).
- S4: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; hepatic circulation (chapter/page to confirm).

## 24. Known gaps and limitations
The release has no class for organ blood flow, so Q appears only as a symbol; a wanted class would be organ perfusion flow. Noradrenaline's whole-body clearance exceeds hepatic flow because it is removed at many sites, so an organ extraction ratio is not a useful summary for it. Release finding: the definition says "agent entering an eliminating organ" without blood or plasma basis, which changes the value; the record requires it in field 5.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
