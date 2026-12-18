---
id: BCSO:0578
label: Elimination half-life
module: M21
parent: BCSO:0228
constraints: A02, A31, A43
predicates: none
links:
  - BCSOR:101 BCSO:0577 | derived from: half-life is computed from clearance, t1/2 = ln2 x V / CL
  - BCSOR:101 BCSO:0583 | derived from: half-life is computed from volume of distribution
  - BCSOR:079 BCSO:0242 | half-life carries a time unit (min, h)
  - BCSOR:066 BCSO:0213 | half-life is valid only during a first-order, single-exponential elimination phase
  - BCSOR:018 BCSO:0307 | constrained by: time to reach steady state is set by the half-life, about four to five half-lives
---
# BCSO:0578 Elimination half-life

## 1. Identity
ID BCSO:0578, label Elimination half-life, module M21 Pharmacokinetics & Exposure, parent BCSO:0228 Time constant (RC-3.0 Tier 1 addition).
Definition: "Time for agent amount or concentration to fall by half during a first-order elimination phase; t1/2 = ln2 x V / CL."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A temporal quantity derived from two kinetic parameters. Parent Time constant (BCSO:0228) fits: for first-order decay τ = 1/k and t1/2 = ln2·τ, so half-life is a time constant scaled by 0.693. [authoring judgment]

## 3. Scope and distinctions
An instance is the half-life of one agent in one population or patient under a declared model: noradrenaline about 2.4 min [S1, high]; esmolol about 9 min [S2, moderate].
- Time constant BCSO:0228 (parent): τ = V/CL; t1/2 = 0.693 τ.
- Clearance BCSO:0577: elimination capacity. Half-life is a dependent quantity, not a measure of elimination capacity.
- Duration of action: depends on half-life, dose and the concentration-response relationship (BCSO:0520); a drug can act long after concentrations fall if binding is slow to reverse.
- Context-sensitive half-time: multi-compartment decrement time after infusions, which differs from terminal half-life.

## 4. Necessary conditions
- First-order elimination over the phase (constant fraction removed per unit time).
- A declared phase (terminal, or the only phase in a one-compartment model).
- Declared V and CL, or log-linear concentration data from which k is estimated.

## 5. Required attributes
- `agent_ref`, `value`, `unit`, `phase`, `model_ref`, `population_ref` or `patient_ref`, `regime`, `derived_from` (CL and V, or λz from data), `time`.

## 6. Connections
- is_a BCSO:0228 Time constant (parent).
- derived from (BCSOR:101) BCSO:0577 Clearance and BCSO:0583 Volume of distribution.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: first-order kinetics.
- constrained by (BCSOR:018) BCSO:0307 Steady state: the approach to steady state under constant infusion is governed by the half-life.
- Wanted: BCSO:0420 Loading dose and BCSO:0421 Maintenance dose (Tier 2) depend on it.

## 7. Domain profile bindings
In a CDISC SDTM PP profile the terminal half-life maps to PK parameter test code LAMZHL (half-life lambda z) [S5, moderate].

## 8. Physiological exemplar
Noradrenaline mean half-life about 2.4 min, steady state reached about 5 min after starting an infusion [S1, high]. From the one-compartment relation, 4 to 5 half-lives (about 10 to 12 min) give 94 to 97 percent of steady state [S3, high]; the label's 5 min is shorter than that rule predicts, so the response to a rate change is near complete within roughly 5 to 10 min. [authoring judgment] Titration intervals of a few minutes are therefore kinetically sensible for noradrenaline and esmolol, and wrong for metoprolol (half-life about 3 to 7 h) [S4, moderate].

## 9. Failure and pathophysiology
Half-life lengthens when clearance falls (hepatic or renal hypoperfusion) or volume expands (capillary leak, resuscitation fluid), both of which happen in shock [S6, moderate]. The reasoning failure is reading half-life as clearance: a longer half-life can come from a larger volume with unchanged clearance, and maintenance dosing depends on clearance, not half-life. [authoring judgment]

## 10. Observables and measurement
Estimated from the slope λz of log concentration against time in the terminal phase (t1/2 = ln2/λz) using at least three points, or computed from V and CL [S3, high].

## 11. Temporal behaviour
After a step change in input, the fraction of the new steady state reached is 1 − 2^(−n) after n half-lives: 50, 75, 87.5, 93.8, 96.9 percent after 1 to 5 [S3, high]. Washout follows the same law.

## 12. Clinical reasoning use
Question: how soon will a dose change show its full effect, and how soon will the drug be gone? For noradrenaline, minutes; a lack of MAP response 15 minutes after a rate increase is not a kinetic delay. For a patient on chronic metoprolol, beta-blockade persists for hours and masks tachycardia as a sign of compensation [S4, moderate].

## 13. Intervention and pharmacological evidence
Short half-life is the pharmacokinetic rationale for choosing esmolol where rapidly reversible beta-blockade is needed [Evidence: mechanistic] [S2, moderate]. Loading doses are used when half-life makes the approach to steady state too slow [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
Half-life of a cache entry under random eviction, of a decaying moving-average weight, or of an exponentially decaying memory trace. Mapping kind: structural (same mathematics); TM0. [authoring judgment]

## 15. Mathematical representation
For first-order elimination, C(t) = C_0·e^(−k t) with k = CL/V; t1/2 = ln2/k = 0.693·V/CL. Under constant infusion, C(t) = C_ss·(1 − e^(−k t)) with C_ss = R/CL; time to fraction f of steady state is t_f = −ln(1 − f)/k [S3, high].

## 16. Parameters and ranges
- noradrenaline mean half-life | t_half_NE | about 2.4 | min | [S1, high]
- esmolol elimination half-life | t_half_esmolol | about 9 | min | [S2, moderate]
- metoprolol elimination half-life | t_half_metoprolol | about 3 to 7 | h | [S4, moderate]
- half-lives to reach about 94 to 97 percent of steady state | n_ss | 4 to 5 | half-lives | [S3, high]
- ln 2 | ln2 | 0.693 | dimensionless | [S3, high]

## 17. Computational realization
A derived `KineticParameter(kind=half_life)` with unit and provenance to its V and CL. RT07 (reasoning engine) uses it to set the earliest time a response may be judged after a dose change (the response window read by P017); RT05 (semantic validator) refuses a half-life where nonlinear kinetics are declared; RT04 (type and unit checker) enforces time units. [authoring judgment]

## 18. Predicate roles
No predicate names this class. It supplies the kinetic part of the "expected temporal window" in P017 ReassessmentRequired: a response judged before about four half-lives after a rate change is premature. [authoring judgment]

## 19. Executable check
`half_life(V, CL)` returns 0.693·V/CL with a time unit. It refuses V and CL in incompatible units, refuses a half-life for an agent with declared saturable elimination, and refuses a terminal half-life estimated from fewer than three terminal-phase points.

## 20. Falsifier
If a plot of log concentration against time after stopping a noradrenaline infusion were clearly non-linear over the clinically relevant range, a single half-life would misrepresent offset and a multi-compartment model would be needed.

## 21. Competency questions
- How long after a rate change can the effect be judged?
- How long after stopping will the agent's effect have largely gone?
- Has a longer half-life in this patient come from lower clearance or larger volume?

## 22. Axiom bindings
- A02 State-time binding: half-life is a time quantity tied to a declared phase and interval.
- A31 Boundary-condition obligation: valid only under first-order elimination in the declared phase.
- A43 Unit compatibility: V and CL units must be compatible to compute it.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (revision to confirm).
- S3: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S4: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; adrenergic antagonists chapter (edition and page to confirm).
- S5: CDISC, SDTM Controlled Terminology, PK Parameters Test Code (PKPARMCD) codelist (version to confirm).
- S6: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.

## 24. Known gaps and limitations
The definition embeds a one-compartment formula; for multi-compartment agents the terminal half-life is ln2/λz and ln2·V/CL holds only with V = Vz (Varea). Release finding: the link to Steady state BCSO:0307 uses BCSOR:018 constrained by because no relation says "governs time to"; a temporal "sets time scale of" relation would be cleaner. Wanted links: BCSO:0420 Loading dose and BCSO:0421 Maintenance dose, Tier 2. The label's 5-minute time to steady state is shorter than the 4 to 5 half-life rule predicts from its 2.4-minute half-life.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
