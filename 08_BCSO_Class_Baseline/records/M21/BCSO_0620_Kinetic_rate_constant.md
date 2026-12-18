---
id: BCSO:0620
label: Kinetic rate constant
module: M21
parent: BCSO:0603
constraints: A43, A45, A56
predicates: none
links:
  - BCSOR:001 BCSO:0591 | part of: rate constants (ka, k10, k12, k21) are parameters of a compartment model
  - BCSOR:101 BCSO:0577 | derived from: the elimination rate constant equals clearance divided by volume
  - BCSOR:101 BCSO:0583 | derived from: volume is the divisor in k = CL/V
  - BCSOR:077 BCSO:0240 | the quantity kind is reciprocal time (first-order rate)
  - BCSOR:079 BCSO:0242 | carries a unit such as 1/h or 1/min
---
# BCSO:0620 Kinetic rate constant

## 1. Identity
ID BCSO:0620, label Kinetic rate constant, module M21 Pharmacokinetics & Exposure, parent BCSO:0603 Kinetic parameter (RC-3.0 Tier 3 addition).
Definition: "First-order constant relating the rate of a transfer or elimination process to the amount in the source compartment."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A kinetic model parameter with dimension 1/time. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one named constant of one model: ke, ka, k12, k21 or keo for one agent and population.
- Clearance BCSO:0577: volume per time; k = CL/V. Test: units.
- Elimination half-life BCSO:0578: t1/2 = ln2/k.
- Kinetic order BCSO:0602: this class assumes first order; a zero-order rate has amount-per-time units and is not a rate constant.
- Capacity-limited kinetics BCSO:0590: Vmax and Km replace a constant.
- Rate law BCSO:0877: the general physical law; this is the first-order disposition special case.

## 4. Necessary conditions
- First-order transfer or elimination (rate proportional to amount).
- A declared source compartment (and destination for transfers).

## 5. Required attributes
- `name` (ke, ka, k12, k21, keo), `value`, `unit`, `source_compartment`, `target_compartment`, `model_ref`, `population_ref`.

## 6. Connections
- is_a BCSO:0603 Kinetic parameter (parent).
- part of (BCSOR:001) BCSO:0591 Compartment model.
- derived from (BCSOR:101) BCSO:0577 Clearance and (BCSOR:101) BCSO:0583 Volume of distribution.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind and has unit (BCSOR:079) BCSO:0242 Unit of measure.

## 7. Domain profile bindings
In a CDISC SDTM PP profile, the terminal elimination rate constant maps to the PK parameter test code LAMZ (lambda z) [S3, moderate].

## 8. Physiological exemplar
Noradrenaline: k = CL/V = 3.1 L/min / 8.8 L = about 0.35 per min, giving t1/2 = 0.693/0.35 = about 2.0 min, close to the label's mean 2.4 min [S1, high] [authoring judgment].

## 9. Failure and pathophysiology
A rate constant computed from a short sampling window can capture a distribution phase rather than elimination; using it for washout or dosing interval is wrong. In shock, falling clearance with stable volume lowers k. [S2, high] [authoring judgment]

## 10. Observables and measurement
Estimated from the slope of log concentration versus time in the terminal phase (lambda z), or as a fitted model parameter [S2, high].

## 11. Temporal behaviour
Sets the time scale of a process (time constant 1/k); in critical illness k drifts with clearance over hours to days. [authoring judgment]

## 12. Clinical reasoning use
Question: how fast does this compartment empty? It gives time to steady state and washout; confusing ka with ke in flip-flop kinetics (slow absorption) misreads half-life. [S2, high]

## 13. Intervention and pharmacological evidence
Not warranted: a rate constant is a model parameter that no intervention targets directly; interventions act through clearance, volume or formulation.

## 14. Non-biological realization
Per-step decay or transfer coefficient: the fraction of a queue drained per second, or a leak rate in a reservoir model. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
dA_i/dt = −k_ij·A_i (+ inputs); ke = CL/V; t1/2 = ln2/k; one-compartment IV: C(t) = C0·exp(−k·t). [S2, high]

## 16. Parameters and ranges
- noradrenaline elimination rate constant from label CL and V | k_e_NE | about 0.35 | 1/min | [authoring judgment]
- noradrenaline average metabolic clearance | CL_NE | 3.1 | L/min | [S1, high]
- noradrenaline volume of distribution | Vd_NE | 8.8 | L | [S1, high]
- first-order absorption rate constant | ka | agent-, route- and formulation-specific | 1/h | [S2, high]

## 17. Computational realization
A `KineticParameter(kind=rate_constant){name, value, unit, source, target, model}`. RT04 refuses mixing 1/h and 1/min without conversion (A43); RT05 refuses a rate constant for an agent tagged zero-order or capacity-limited in that range (A56). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It sets the time scale used by P017 ReassessmentRequired to decide whether enough time has passed to judge a dose change. [authoring judgment]

## 19. Executable check
`half_life(k)` returns ln2/k with unit. It refuses k of zero or negative, refuses k with amount-per-time units, and refuses a terminal k estimated from fewer than three points in the terminal phase.

## 20. Falsifier
If plasma noradrenaline after stopping an infusion declined non-exponentially in individual patients at clinical concentrations, a single rate constant would be the wrong representation for it.

## 21. Competency questions
- What is the elimination rate constant, and the half-life it implies?
- Is the observed slope elimination or absorption (flip-flop)?

## 22. Axiom bindings
- A43 Unit compatibility: 1/h versus 1/min.
- A45 Reference contextuality: model and population named.
- A56 Regime awareness: valid only in the first-order regime.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S3: CDISC, SDTM Controlled Terminology, PK Parameters Test Code (PKPARMCD) codelist (version to confirm).

## 24. Known gaps and limitations
The definition says "amount in the source compartment"; elimination rate constants are often written against concentration (rate = CL·C = k·V·C), equivalent only for a declared volume. keo (effect compartment) relates to a hypothetical compartment of negligible volume, which fits the definition only formally. The derived k_e_NE (0.35/min, t1/2 about 2.0 min) is not identical to the label's 2.4 min half-life, as already noted in BCSO:0577.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
