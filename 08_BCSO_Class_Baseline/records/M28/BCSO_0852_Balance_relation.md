---
id: BCSO:0852
label: Balance relation
module: M28
parent: Information content entity
constraints: A01, A02, A34, A43
predicates: none
links:
  - BCSOR:103 BCSO:0301 | is about: a balance is written for a bounded compartment (control volume) treated as well mixed
  - BCSOR:103 BCSO:0047 | is about: a balance accounts for the stock of a resource pool such as body water or oxygen stores
  - BCSOR:066 BCSO:0004 | has boundary condition: inflow and outflow are defined only relative to a declared system boundary
  - BCSOR:007 BCSO:0017 | has state variable: the accumulated stock (amount, volume, mass) is the balanced state variable
  - BCSOR:118 BCSO:0853 | has member: the inflow and outflow terms of the balance are fluxes across the boundary
  - BCSOR:118 BCSO:0055 | has member: internal consumption is the sink term of the balance
  - BCSOR:118 BCSO:0056 | has member: replenishment enters the balance as inflow or internal generation
  - BCSOR:077 BCSO:0240 | every term of one balance has the same quantity kind (amount of substance, mass, volume, energy)
---
# BCSO:0852 Balance relation

## 1. Identity
ID BCSO:0852, label Balance relation, module M28 Physical, Chemical & Information Foundations, release parent Information content entity (upper level), tier 1.
Release definition (RC-3.0 draft): "A relation stating that accumulation of a quantity in a bounded system equals inflow minus outflow plus internal generation minus consumption."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information artifact: an equation asserted over a declared bounded system and quantity. Parent Information content entity fits. It is an accounting identity when the quantity is conserved and all terms are listed; it becomes an empirical claim when some terms are estimated (insensible losses). [authoring judgment]

## 3. Scope and distinctions
An instance names the bounded system (compartment or control volume), the quantity, each term with its unit and how it is obtained, and the interval. Daily fluid balance charts, the Fick principle for oxygen consumption, nitrogen balance, and the one-compartment pharmacokinetic equation for an infused drug are instances.
- Flux BCSO:0853: one term of a balance; a balance relates fluxes to accumulation.
- Rate of change BCSO:0224: the accumulation term; a rate of change alone says nothing about sources.
- Consumption BCSO:0055 and Replenishment BCSO:0056: processes whose rates appear as terms.
- Resource deficit BCSO:0057: a state the balance can explain (sustained negative accumulation).
- Clearance BCSO:0577 (Tier 1, M21): a proportionality constant that turns concentration into an elimination term (CL · C); it parameterizes a term, it is not a balance.
- Homeostatic regulation BCSO:0039: a control process that may keep accumulation near zero; the balance holds whether or not anything regulates it.

## 4. Necessary conditions
- A declared bounded system. Without a boundary, "in" and "out" are undefined.
- A single quantity with one quantity kind and compatible units across terms.
- The terms: accumulation, inflow, outflow, generation, consumption (any may be zero but must be stated as zero).
- A time interval or instant at which the relation is asserted.

## 5. Required attributes
- `system_ref` (compartment or boundary), `quantity` and `quantity_kind`, `unit`, `terms[]` each with {kind: accumulation | inflow | outflow | generation | consumption, value or model, unit, source: measured | estimated | assumed}, `interval`, `closure_residual` (measured accumulation minus sum of terms), `conserved` (true if generation and consumption are zero by physics, as for elements).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0301 Compartment: plasma, total body water, a PK central compartment.
- is about (BCSOR:103) BCSO:0047 Resource pool: body water, oxygen stores, protein pool.
- has boundary condition (BCSOR:066) BCSO:0004 System boundary: the patient's skin, lungs and gut as the boundary for fluid balance.
- has state variable (BCSOR:007) BCSO:0017 State variable: volume, amount.
- has member (BCSOR:118) BCSO:0853 Flux: intravenous infusion, urine output, oxygen uptake.
- has member (BCSOR:118) BCSO:0055 Consumption: metabolic oxygen consumption.
- has member (BCSOR:118) BCSO:0056 Replenishment: fluid or blood product infusion.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind.
- Related, not linked: Clearance BCSO:0577 supplies the elimination term CL · C in pharmacokinetic balances (field 15).

## 7. Domain profile bindings
Not warranted: balance relations are domain-neutral equations; specific clinical observables (fluid input and output, urine urea nitrogen) carry LOINC codes in a clinical profile, but the relation itself has no code.

## 8. Physiological exemplar
Fluid balance: in a temperate climate an adult takes in about 2300 mL/day (2100 mL drunk or eaten, 200 mL from metabolism) and loses about 2300 mL/day (urine 1400, insensible skin and lungs 350 each, sweat 100, faeces 100) [S1, high]. Fick principle: oxygen consumption equals cardiac output times the arteriovenous oxygen content difference, a steady-state oxygen balance across the tissues; with CaO2 about 20 mL/dL and CvO2 about 15 mL/dL and cardiac output 5 L/min, VO2 ≈ 250 mL/min [S1, high]. Drug balance: for a continuous noradrenaline infusion, the amount in the body changes at infusion rate minus elimination rate, and steady state is reached after about four to five half-lives, minutes for a drug with a half-life of 2 to 3 minutes [S2, high] [S3, moderate].

## 9. Failure and pathophysiology
A balance itself does not fail; reasoning with it fails when a term is missing or mis-measured. Fluid charts omit insensible losses and drain losses, so a "balanced" chart can hide a deficit; in septic shock a cumulative positive fluid balance is associated with higher mortality, which is visible only if the balance is computed [S4, moderate]. In haemorrhage, external blood loss is often not measured, so the balance closes only if the unmeasured outflow is estimated. [authoring judgment]

## 10. Observables and measurement
Each term is measured with its own procedure: infusion volumes (mL), urine output (mL/h), drain output, estimated insensible loss (mL/day), body weight change as an integrated check (1 kg ≈ 1 L water) [S1, high] [authoring judgment]. The closure residual (measured accumulation minus summed terms) is itself an observable of measurement error or a missing term. [authoring judgment]

## 11. Temporal behaviour
A balance can be stated as a rate equation at an instant or integrated over an interval (24-hour fluid balance, cumulative balance over an ICU stay). A step change in inflow produces an exponential approach to a new steady state when outflow is proportional to stock, with time constant V/CL in pharmacokinetics [S2, high].

## 12. Clinical reasoning use
Question: where is this quantity coming from and going to, and does the account close? It turns "the patient is dry" into a quantified deficit and catches missing terms (an unmeasured bleed, a third-space shift). Ignoring it leads to treating one term (urine output) as if it were the whole balance. [authoring judgment]

## 13. Intervention and pharmacological evidence
Monitoring and limiting cumulative positive fluid balance after initial resuscitation is part of sepsis management, and fluid balance is a reported outcome in fluid-strategy trials [Evidence: observational] [S4, moderate]. Maintenance infusion rates follow from the steady-state balance: rate = CL × target concentration [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
Queue accounting: queue length changes at arrival rate minus service rate; a ledger whose balance equals opening balance plus credits minus debits; memory allocation where allocated bytes equal allocations minus frees [authoring judgment]. Mapping kind: identity/reuse, since the balance equation is the same mathematical object in every domain; claims about a particular target system remain TM0 until validated.

## 15. Mathematical representation
Integral form for a control volume Ω with boundary ∂Ω and quantity with density c: d/dt ∫_Ω c dV = −∮_∂Ω J · n dA + ∫_Ω (g − s) dV, where J is the flux density, n the outward normal, g generation and s consumption per unit volume [S5, high]. Lumped form: dM/dt = Σ F_in − Σ F_out + G − S. Differential form (local): ∂c/∂t + ∇·J = g − s. Steady state: dM/dt = 0, so Σ F_in + G = Σ F_out + S. Fick principle as steady-state oxygen balance: VO2 = Q · (CaO2 − CvO2) [S1, high]. One-compartment pharmacokinetics: V · dC/dt = R_0 − CL · C, giving C(t) = (R_0/CL)(1 − e^(−(CL/V) t)), C_ss = R_0/CL, t_½ = ln 2 · V/CL [S2, high]. Nitrogen balance: N_bal = protein intake/6.25 − (urinary urea nitrogen + other losses), using the general protein-to-nitrogen factor [S6, high] [authoring judgment].

## 16. Parameters and ranges
- adult daily water intake, temperate climate | F_in,H2O | about 2300 | mL/day | [S1, high]
- adult daily insensible water loss (skin plus lungs) | F_insens | about 700 | mL/day | [S1, high]
- resting oxygen consumption, adult | VO2 | about 250 | mL/min | [S1, high]
- arterial oxygen content | CaO2 | about 20 | mL O2/dL | [S1, high]
- mixed venous oxygen content | CvO2 | about 15 | mL O2/dL | [S1, high]
- general protein-to-nitrogen conversion factor | f_N | 6.25 | g protein per g N | [S6, high]
- time to about 94 to 97 percent of steady state after start of constant infusion | t_ss | 4 to 5 | half-lives | [S2, high]

## 17. Computational realization
A `BalanceRelation` object `{system_ref, quantity, quantity_kind, unit, terms[], interval, residual, conserved}` that RT04 (type and unit checker) validates for dimensional homogeneity across terms, that RT07 (reasoning engine) uses to infer an unmeasured term from the others (an occult bleed from the gap between infused volume, urine output and haemoglobin dilution), and that RT11 (monitor) evaluates continuously as cumulative balance with an alert when the residual exceeds the declared measurement tolerance. RT05 (semantic validator) refuses a balance with no boundary or with terms of different quantity kinds. As a control element it is the plant model for any regulation of a stock. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Balance relation in its source basis; balances underlie the resource terms read by P001 Viable and P005 ReserveAdequate but are not arguments of them.

## 19. Executable check
`check_balance(b)` refuses a balance with no declared boundary, with terms of mismatched quantity kind or incompatible units (A43), or with a missing term that is not explicitly declared zero; it returns the closure residual and flags it when it exceeds the declared tolerance.

## 20. Falsifier
If, with every term independently measured within stated error over a declared interval, the measured accumulation repeatedly differed from the sum of terms by more than the combined measurement error, either the boundary omitted a flux or the quantity is not conserved as assumed; the stated balance would then be wrong for that system.

## 21. Competency questions
- Does the account for this quantity close over the interval, and how large is the residual?
- Which term is unmeasured, and what value does the balance imply for it?
- How long until a new infusion rate reaches steady state, and at what concentration?

## 22. Axiom bindings
- A01 Contextualized identity: a balance is asserted for a declared bounded system.
- A02 State-time binding: it holds at an instant or over a declared interval.
- A34 Semantic determinacy: units, terms and sign conventions are fully declared.
- A43 Unit compatibility: all terms share quantity kind and compatible units.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on body fluid compartments (daily water intake and output table), cardiac output (Fick principle) and oxygen transport; chapter/page to confirm.
- S2: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins; chapters on constant-rate infusion; page to confirm.
- S3: Levophed (norepinephrine bitartrate) injection, US prescribing information (DailyMed); pharmacokinetics section; half-life value to confirm against current label.
- S4: Boyd JH, Forbes J, Nakada TA, Walley KR and Russell JA, 2011, Fluid resuscitation in septic shock: a positive fluid balance and elevated central venous pressure are associated with increased mortality, Critical Care Medicine 39(2):259 to 265.
- S5: Bird RB, Stewart WE and Lightfoot EN, 2002, Transport Phenomena, 2nd edition, John Wiley & Sons; macroscopic and microscopic balances; chapter/page to confirm.
- S6: Jones DB, 1931 (revised 1941), Factors for converting percentages of nitrogen in foods and feeds into percentages of proteins, US Department of Agriculture Circular No. 183.

## 24. Known gaps and limitations
Release finding: the definition is phrased for a lumped bounded system; distributed (field) balances, where the relation holds pointwise as ∂c/∂t + ∇·J = g − s, are not covered by "a bounded system" without reading each volume element as one. "Generation" and "consumption" are only meaningful for non-conserved quantities (chemical species); for conserved ones they must be zero, which the record makes an explicit attribute. Wanted relation: "term of" from a flux or process to the balance in which it appears with a sign; BCSOR:118 has member does not carry the sign.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 tier 1. CM0: coherent specification only, not independently reviewed or tested.
