---
id: BCSO:0584
label: Absorption
module: M21
parent: BCSO:0576
constraints: A02, A37, A39
predicates: none
links:
  - BCSOR:109 BCSO:0576 | phase of: absorption is the input phase of the agent disposition process
  - BCSOR:027 BCSO:0587 | absorption is moderated by the administration route (absent for IV, first-pass loss for oral)
  - BCSOR:027 BCSO:0593 | absorption is moderated by the delivery formulation (immediate versus extended release)
  - BCSOR:027 BCSO:0016 | absorption is moderated by system state: subcutaneous and enteral uptake fall with peripheral and splanchnic hypoperfusion in shock
  - BCSOR:071 BCSO:0227 | absorption has a latency (lag time) between administration and appearance in the reference compartment
  - BCSOR:026 BCSO:0741 | absorption is mediated by transport across the absorbing epithelium or capillary wall
  - BCSOR:025 BCSO:0579 | absorption contributes to reference-compartment exposure, setting peak level and time to peak
---
# BCSO:0584 Absorption

## 1. Identity
ID BCSO:0584, label Absorption, module M21 Pharmacokinetics & Exposure, parent BCSO:0576 Agent disposition process (RC-3.0 Tier 2 addition).
Definition: "Transfer of an administered agent from its site of administration into the system's reference (central) compartment."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A process: one phase of disposition, with a rate (ka) and an extent (F). The parent Agent disposition process (BCSO:0576) is the whole of which absorption is a phase, not strictly a superclass; is_a is acceptable only if "a disposition subprocess" is read into the parent. [authoring judgment]

## 3. Scope and distinctions
An instance is the uptake of one administered dose from one site (gut lumen, subcutaneous depot, muscle, airway) into plasma: oral metoprolol tartrate passing the gut wall and liver into the systemic circulation.
- Bioavailability BCSO:0588: the fraction and rate that arrive unchanged; absorption is the transfer process, bioavailability its summary quantity. Test: process versus quantity.
- Distribution BCSO:0594: reversible transfer out of the reference compartment; absorption is one-way transfer into it. Test: direction relative to the central compartment.
- Presystemic elimination BCSO:0624 (Tier 3): loss during absorption; it reduces F but is elimination, not absorption.
- Administration event BCSO:0575: the act of delivery; absorption begins after it, and is absent when the agent is placed directly into the reference compartment (IV).

## 4. Necessary conditions
- An administration site outside the reference compartment. An IV dose has no absorption phase.
- Net transfer from that site into the reference compartment over time (A02).
- An administered agent (BCSO:0574) as the transferred entity.

## 5. Required attributes
- `agent_ref`, `administration_event_ref`, `route`, `formulation_ref`, `ka` (with unit 1/h or 1/min), `tlag`, `F` (extent), `kinetic_order` (first or zero order), `regime` (healthy, shock), `interval`.

## 6. Connections
- is_a BCSO:0576 Agent disposition process (parent), and phase of (BCSOR:109) BCSO:0576: absorption is the first phase after release.
- moderated by (BCSOR:027) BCSO:0587 Administration route: oral absorption passes gut wall and liver; IV has none.
- moderated by (BCSOR:027) BCSO:0593 Delivery formulation: an extended-release tablet slows input.
- moderated by (BCSOR:027) BCSO:0016 System state: hypoperfusion slows uptake from subcutaneous and enteral sites.
- has latency (BCSOR:071) BCSO:0227 Latency: the lag time before the agent appears in plasma.
- mediated by (BCSOR:026) BCSO:0741 Transport: passive diffusion and carrier-mediated transfer across membranes.
- contributes to (BCSOR:025) BCSO:0579 Exposure: absorption rate shapes peak and time to peak.

## 7. Domain profile bindings
In a CDISC SDTM PP profile, absorption is summarized by the PK parameter test codes TLAG (lag time) and TMAX (time of maximum concentration) [S5, moderate].

## 8. Physiological exemplar
Noradrenaline is given by IV infusion, so it has no absorption phase and F = 1 [S1, high] [S2, high]; oral catecholamines are largely inactivated before reaching the systemic circulation [S3, moderate]. Oral metoprolol tartrate is absorbed rapidly and almost completely from the gut, but only about 50 percent reaches the systemic circulation because of first-pass hepatic metabolism [S4, moderate]. In critically ill patients on vasopressors, anti-Xa activity after subcutaneous low-molecular-weight heparin was lower than in patients not on vasopressors, consistent with impaired subcutaneous absorption [S6, low].

## 9. Failure and pathophysiology
In shock, blood flow is diverted from skin, muscle and splanchnic bed, so subcutaneous, intramuscular and enteral absorption becomes slow and erratic [S6, low]; when perfusion recovers, depots may be absorbed at once ("dumping"), a recognized concern with repeated subcutaneous insulin or opioids given during hypoperfusion [authoring judgment]. Gut oedema and ileus delay enteral uptake. The reasoning failure is assuming the oral or subcutaneous F of a healthy population in a shocked patient. [authoring judgment]

## 10. Observables and measurement
Absorption is not observed directly; it is inferred from early plasma concentrations (tlag, Tmax, Cmax) fitted with ka, or by deconvolution against an IV reference dose [S2, high].

## 11. Temporal behaviour
Minutes for intramuscular and inhaled routes, about one to two hours to peak for immediate-release oral tablets, many hours for extended-release forms and depots [S2, moderate]. When ka is smaller than the elimination rate constant, the terminal decline reflects absorption, not elimination (flip-flop kinetics) [S2, high].

## 12. Clinical reasoning use
Question: when, and how much of, this dose will reach the circulation by this route in this patient now? Ignoring it leads to giving oral or subcutaneous drugs in shock and expecting effect, then stacking doses that are absorbed together when perfusion returns. [authoring judgment] The IV route is used for vasopressors and for drugs needed urgently in shock because absorption is bypassed [S1, high].

## 13. Intervention and pharmacological evidence
Vasopressors in shock are given by continuous IV infusion [Evidence: guideline] [S7, high]. Switching from IV to oral metoprolol requires a higher oral dose to allow for first-pass loss, as in the label's IV-then-oral sequence after myocardial infarction [Evidence: guideline] [S4, moderate]. Reduced subcutaneous LMWH bioavailability on vasopressors comes from a small observational study [Evidence: observational] [S6, low].

## 14. Non-biological realization
Ingestion of external input into a running model's active state: a retrieved document parsed and truncated into the context window, with a lag (retrieval latency) and loss (truncation) before it is operative. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
First-order absorption into a one-compartment model: dA_a/dt = −ka·A_a, A_a(0) = F·D; dA/dt = ka·A_a − k·A, with k = CL/V. Solution (Bateman): C(t) = F·D·ka / (V·(ka − k)) · (e^(−k·(t−tlag)) − e^(−ka·(t−tlag))) for t > tlag; tmax = ln(ka/k)/(ka − k). Zero-order absorption is a constant input rate over a duration. [S2, high]

## 16. Parameters and ranges
- IV bioavailability | F_iv | 1 | dimensionless | [S2, high]
- metoprolol tartrate oral systemic availability | F_metoprolol_po | about 50 | percent | [S4, moderate]
- first-order absorption rate constant | ka | agent-, route- and formulation-specific | 1/h | [S2, high]
- absorption lag time | tlag | agent-, route- and formulation-specific | h | [S2, high]
- time of peak concentration after first-order absorption | tmax | ln(ka/k)/(ka − k) | h | [S2, high]

## 17. Computational realization
An `AbsorptionProcess` attached to an administration event: `{event_ref, route, formulation_ref, ka, tlag, F, regime}`. RT07 (reasoning engine) adds the input term to the disposition simulation; RT05 (semantic validator) refuses absorption parameters for an IV event and flags healthy-population ka or F applied to a patient whose declared state is shock (A39); RT06 (event-sourced state store) versions ka when the regime changes. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Its predicted input timing feeds P017 ReassessmentRequired: nonresponse cannot be declared before the absorbed dose has reached the circulation. [authoring judgment]

## 19. Executable check
`absorption(event, ka, tlag, F)` refuses an absorption phase for an IV or intra-arterial event, refuses F outside 0 to 1, refuses ka without a time unit, and refuses a Tmax prediction when ka equals k (use the limiting form).

## 20. Falsifier
If plasma concentrations after an oral dose rose instantly to their peak with no lag and no rising phase, or if subcutaneous drug levels in patients on vasopressors matched those of well-perfused patients across studies, the first-order absorption model and the shock moderation in field 6 would be wrong for those agents.

## 21. Competency questions
- How long after this oral or subcutaneous dose will plasma concentration peak, and how high?
- Is absorption likely to be impaired in this patient's current haemodynamic state?
- Does the terminal decline reflect elimination or a slow absorption (flip-flop)?

## 22. Axiom bindings
- A02 State-time binding: absorption has a time course (tlag, ka, Tmax).
- A37 Multi-scale consistency: uptake at a local site is not projected to plasma exposure without the absorption model.
- A39 Model-error allowance: healthy-population ka and F are out of distribution in shock.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, sections 2 and 12.3.
- S2: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S3: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; adrenergic agonists chapter (edition and page to confirm).
- S4: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology and dosage sections (revision to confirm).
- S5: CDISC, SDTM Controlled Terminology, PK Parameters Test Code (PKPARMCD) codelist (version to confirm).
- S6: Dörffler-Melly J, de Jonge E, Pont AC et al., 2002, Bioavailability of subcutaneous low-molecular-weight heparin to patients on vasopressors, Lancet 359:849 to 850 (author list, volume and pages to confirm).
- S7: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Intensive Care Medicine 47(11):1181 to 1247, doi:10.1007/s00134-021-06506-y.

## 24. Known gaps and limitations
Release finding: the parent BCSO:0576 is the whole process of which absorption is a phase; is_a plus BCSOR:109 phase of states both readings, and the release should choose one (a "Disposition subprocess" parent would fix it). The definition places loss before the reference compartment outside absorption only by implication; presystemic elimination BCSO:0624 is a Tier 3 child of this class, which makes elimination a kind of absorption, an awkward parent. Wanted links: BCSOR:027 BCSO:0625 Release profile and BCSO:0624 Presystemic elimination (both Tier 3). The S6 citation was not opened in this session; author list and pages to confirm.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
