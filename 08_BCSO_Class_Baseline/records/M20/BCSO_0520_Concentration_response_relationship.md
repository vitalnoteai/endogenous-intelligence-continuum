---
id: BCSO:0520
label: Concentration-response relationship
module: M20
parent: BCSO:0314
constraints: A01, A34, A42, A43, A45
predicates: none
links:
  - BCSOR:101 BCSO:0097 | derived from: the curve is fitted from measurement records of concentration and response
  - BCSOR:103 BCSO:0148 | is about: the relationship describes the observed response of one system to an agent
  - BCSOR:117 BCSO:0530 | has quality: potency is the curve's position on the concentration axis
  - BCSOR:018 BCSO:0521 | constrained by: efficacy, filtered through system gain, bounds the curve's upper asymptote
  - BCSOR:097 BCSO:0582 | coupled to: site concentration-response and systemic exposure-response are two views of the same chain
---
# BCSO:0520 Concentration-response relationship

## 1. Identity
ID BCSO:0520, label Concentration-response relationship, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0314 Response function.
Frozen definition: "The graded relationship between the concentration or dose of an agent and the magnitude of an effect in one system, typically sigmoid on a log scale."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
An information content entity: a fitted or asserted function, with parameters, a declared response measure and a validity range. Parent Response function BCSO:0314 fits, since that class is the general input-magnitude to output-magnitude relation. [authoring judgment]

## 3. Scope and distinctions
An instance is one curve: noradrenaline concentration against systemic vascular resistance in one patient or one preparation; esmolol concentration against heart rate; agonist concentration against inositol phosphate accumulation in a cell line.
- Quantal dose-response relationship (BCSO:0556, Tier 2): the proportion of a population showing an all-or-none response. This class is graded and within one system, which the definition states twice ("magnitude", "in one system"); mixing the two is the commonest error with dose-response curves [S1, high].
- Exposure-response relationship BCSO:0582: the same logic with a systemic exposure metric (AUC, Cmax, time above threshold) in place of site concentration, usually across a population.
- Potency BCSO:0530 and Maximal effect (BCSO:0543, Tier 2): parameters read off the curve, not the curve.
- Non-monotonic dose-response (BCSO:0547, Tier 2): a curve whose slope changes sign; this class as defined covers the monotonic sigmoid case and should not be assumed for every agent.
- Titration rule BCSO:0409: the clinical procedure that walks along a curve; the curve is the model it assumes.

## 4. Necessary conditions
- A declared agent and a declared, graded response measure with units. Remove either and no curve exists (A42).
- One system, declared: a patient, a tissue, a preparation. The curve is not transportable without a transport assumption (A45, A53-adjacent).
- At least enough points to constrain the parameters claimed; a two-point curve cannot support a Hill slope.
- A declared concentration range of validity; extrapolation beyond it is a separate claim (A31-adjacent, stated in field 24).

## 5. Required attributes
- `agent_ref`, `response_measure` with unit, `system_ref`, `model` (Hill, operational, linear-in-range), parameters `E0`, `Emax`, `EC50`, `nH` with uncertainty, `concentration_range`, `n_points`, `conditions`, `time` of each observation (A02), and whether concentration is measured or modelled.

## 6. Connections
- is_a BCSO:0314 Response function (frozen parent).
- derived from (BCSOR:101) BCSO:0097 Measurement record: the curve is a derived artifact whose provenance is the paired concentration and response measurements.
- is about (BCSOR:103) BCSO:0148 Observed response: what the function describes is the response actually observed in this system.
- has quality (BCSOR:117) BCSO:0530 Potency: EC50 locates the curve on the concentration axis.
- constrained by (BCSOR:018) BCSO:0521 Efficacy: the asymptote cannot exceed what the agent's efficacy and the system's amplification allow.
- coupled to (BCSOR:097) BCSO:0582 Exposure-response relationship: the site-level and systemic views connect through a disposition model and should not be conflated.
- Incoming: Non-monotonic dose-response BCSO:0547 is a subclass; Potency BCSO:0530 is derived from it; Partial agonist BCSO:0528 is recognised by its depressed asymptote.

## 7. Domain profile bindings
Not warranted: a fitted curve is a study- or patient-specific artifact rather than a terminology concept, and no external code system enumerates concentration-response relationships. [authoring judgment]

## 8. Physiological exemplar
Titration of a noradrenaline infusion in septic shock. Over an infusion range of about 0.01 to 1 microgram/kg/min [authoring judgment], mean arterial pressure rises steeply at first and then flattens, so the bedside titration to a target of 65 mmHg [S3, high] is a walk up a graded curve whose upper region is flat. The flattening is why further escalation past a point adds vasoconstrictive harm without pressure benefit, and why guidelines add vasopressin rather than only raising the catecholamine dose [S3, high] [S1, high]. In a beta-blocked patient the heart-rate limb of the same infusion's curve is shifted rightward and flattened while the resistance limb is not [S4, high].

## 9. Failure and pathophysiology
The curve moves. Desensitization shifts it rightward and lowers its asymptote within hours of sustained agonist exposure [S1, high]; acidosis and hypoxia lower the asymptote without moving the midpoint much [S5, moderate]; receptor loss or irreversible blockade first shifts the curve rightward while spare receptors absorb the loss, and only then depresses the maximum, which is the signature of receptor reserve [S6, high]. Reasoning failures: fitting a sigmoid to data that do not span the asymptote and reporting an EC50 that the data cannot support; treating a population curve as an individual one; and assuming monotonicity for an agent whose response is biphasic.

## 10. Observables and measurement
Observables: paired concentration (mol/L, or an infusion rate in microgram/kg/min as a dose surrogate) and response in the declared unit. Procedure: stepwise administration with steady-state waiting at each step, or cumulative concentration-response in vitro; fitting by nonlinear regression of the Hill equation. Limits: at the bedside the x-axis is usually an infusion rate rather than a site concentration, which embeds the whole kinetic model as an unstated assumption; steps shorter than four to five half-lives do not reach steady state, biasing the curve [S1, high] [authoring judgment].

## 11. Temporal behaviour
Each point requires the response to settle: for noradrenaline the haemodynamic response follows within minutes of a rate change, so a bedside curve can be walked in tens of minutes [S2, moderate]. Hysteresis is common: the response at a given concentration differs going up and coming down, from effect-site distribution delay, desensitization or counter-regulation, which means a single curve is only valid for the direction and time scale over which it was obtained [S1, high].

## 12. Clinical reasoning use
Question: where on the curve is this patient, and what will the next dose step buy? That question separates a patient who is under-dosed from one who is at the ceiling, and it is the reason for an explicit stopping point in a titration rule. The error from ignoring the class is open-ended escalation on a flat curve, where added dose adds only harm, and its mirror, abandoning an agent that was never given to a concentration near its EC50 [S1, high] [S3, high].

## 13. Intervention and pharmacological evidence
The practice of titrating vasopressors to a declared pressure target rather than to a fixed dose is guideline-based and presumes a graded concentration-response relation [Evidence: guideline] [S3, high]. Randomised comparison of a higher versus lower mean arterial pressure target in septic shock found no mortality difference and more atrial fibrillation with the higher target, an empirical statement about the harm limb of the same curve [Evidence: RCT] [S7, moderate]. Adding a second vasopressor with a different mechanism, rather than escalating one agent indefinitely, is a guideline recommendation grounded in the flat upper region [Evidence: guideline] [S3, high].

## 14. Non-biological realization
A curve of intervention intensity against behavioural effect size: steering-coefficient strength against the rate of the steered behaviour, or sampling temperature against output diversity, each with its own threshold, slope and ceiling. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
The Hill (Hill-Langmuir) form: E(C) = E0 + (Emax - E0)·C^nH/(EC50^nH + C^nH), with E0 the baseline, Emax the upper asymptote, EC50 the half-maximal concentration and nH the slope factor; on a log-concentration axis this is sigmoid with its steepest point at EC50, where dE/dlogC = (Emax - E0)·nH·ln10/4. The operational form E = Emax·tau·[A]/(KA + [A](1 + tau)) derives the same shape from binding plus efficacy, and reduces to the Hill form with nH = 1 [S6, high] [S8, high]. For an inhibitory curve the same equation is written with IC50 and a descending asymptote [S1, high].

## 16. Parameters and ranges
- baseline response with no agent | E0 | system-specific; must be measured, not assumed zero | response units of the declared measure | [S6, high]
- upper asymptote of the curve | E_max | system- and agent-specific | response units of the declared measure | [S6, high]
- half-maximal effective concentration | EC50 | agent- and system-specific, in concentration units | mol/L | [S6, high]
- Hill slope factor | nH | about 1 for simple mass action; above 1 with cooperativity or amplification; below 1 with heterogeneous sites | dimensionless | [S6, high]
- maximum slope on a log axis at EC50 | dE/dlogC | (E_max - E0)·nH·ln10/4 | response units per log10 concentration | [S6, high]
- noradrenaline infusion range used as the x-axis at the bedside (weight-based bedside range from common practice, not stated on the US label, which doses 8 to 12 then 2 to 4 microgram/min) | D_NA | 0.01 to 1 | microgram/kg/min | [authoring judgment]
- mean arterial pressure target that fixes the operating point on the curve | MAP_target | 65 | mmHg | [S3, high]

## 17. Computational realization
A `ConcentrationResponse` model object `{agent_ref, system_ref, response_measure, unit, model, params{E0, Emax, EC50, nH}, param_uncertainty, range_valid, n_points, provenance_ref}`. RT04 (type and unit checker) enforces that concentration and EC50 share units and that the response unit matches the declared measure (A42, A43); RT05 (semantic validator) refuses a fitted EC50 whose confidence interval is unbounded, refuses a curve asserted outside its fitted range, and refuses to use a population curve for an individual without a declared transport assumption; RT07 evaluates the curve to predict the next titration step; RT11 (monitor) refits as new points arrive and raises a shift event when EC50 or Emax moves beyond its interval, which is how desensitization becomes visible. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. The curve supplies the expected magnitude and window that P017 ReassessmentRequired tests a response against, and its parameters are the evidence item that P006 EvidenceSufficient grades when a dose decision rests on it [S9, high]. A curve used outside its declared range is a mapping-entitlement problem for P012 MappingEntitled when the curve came from another population or preparation.

## 19. Executable check
`fit_curve(points, model)` returns parameters with intervals and a validity range. It refuses to report an EC50 when the data do not bracket the half-maximal response; refuses to report an Emax when no plateau is observed, returning a lower bound instead; refuses to fit a monotonic sigmoid when the residuals show a sign change in slope, flagging a non-monotonic candidate; refuses to mix response measures or units within one curve; and refuses to use infusion rate and site concentration interchangeably on one axis.

## 20. Falsifier
If, for an agent with a well-characterised sigmoid curve in a system, doubling the concentration at a point well below EC50 produced no increase in response while assay noise was small enough to detect one, the asserted curve is wrong for that system. More generally: if repeated determinations in the same system under the same conditions gave EC50 values differing by much more than their stated intervals, the parameters do not describe the system.

## 21. Competency questions
- Where on this agent's curve is the current operating point, and what response does the next step predict?
- Has the curve shifted since the last determination, and in which parameter?
- Is the relationship for this agent and measure monotonic over the range being used?

## 22. Axiom bindings
- A01 Contextualized identity: a curve inherits the system, preparation and conditions in which it was obtained.
- A34 Semantic determinacy: parameters need declared units, value domains and a model identifier for deterministic validation.
- A42 Measurement determinacy: each point carries quantity kind, value, unit, procedure and time.
- A43 Unit compatibility: concentration and EC50, and response and asymptote, must share units.
- A45 Reference contextuality: the baseline E0 and the reference agonist for a relative maximum must name their population or preparation.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, dose-response and desensitization (chapter and page to confirm); not verified online in this pass.
- S2: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; dosage and administration and clinical pharmacology sections (label version and revision date to confirm); not verified online in this pass.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, effect of beta-blockade on the heart-rate response (chapter and page not verified); not verified online in this pass.
- S5: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter (edition and page to confirm); not verified online in this pass.
- S6: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S7: Asfar P et al., 2014, High versus low blood-pressure target in patients with septic shock, New England Journal of Medicine 370(17):1583 to 1593.
- S8: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S9: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P006, P012 and P017.

## 24. Known gaps and limitations
Release finding: the definition runs "concentration or dose" together, but a dose axis and a site-concentration axis differ by the whole disposition model, and the record has to carry that difference in an attribute; a later release should either split the class or require the axis to be declared in the definition. The definition also says "typically sigmoid on a log scale", which is a modelling default rather than a constraint, so a profile must state when the sigmoid assumption is permitted; non-monotonic cases are a sibling class at Tier 2 rather than an exception recorded here. Wanted links: BCSOR:117 BCSO:0543 Maximal effect, Tier 2; BCSOR:117 BCSO:0563 Hill coefficient, Tier 3; BCSOR:101 BCSO:0539 Half-maximal effective concentration, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
