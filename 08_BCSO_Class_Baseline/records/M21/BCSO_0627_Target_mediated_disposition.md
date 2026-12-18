---
id: BCSO:0627
label: Target-mediated disposition
module: M21
parent: BCSO:0590
constraints: A31, A39, A56
predicates: none
links:
  - BCSOR:103 BCSO:0529 | is about: binding to the pharmacological target is the saturable step that drives distribution and elimination
  - BCSOR:103 BCSO:0597 | is about: target binding and internalization contribute an elimination route that saturates as dose rises
  - BCSOR:103 BCSO:0609 | is about: target binding lowers free exposure at the site until the target is saturated
  - BCSOR:066 BCSO:0213 | at doses that saturate the target, kinetics become approximately linear; the nonlinearity holds only below that range
---
# BCSO:0627 Target-mediated disposition

## 1. Identity
ID BCSO:0627, label Target-mediated disposition, module M21 Pharmacokinetics & Exposure, parent BCSO:0590 Capacity-limited kinetics (RC-3.0 Tier 3 addition).
Definition: "Disposition in which binding to the pharmacological target substantially contributes to the agent's distribution and elimination, producing dose-dependent nonlinearity."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
Under its parent, a classification of an agent's kinetics (an information content entity); the definition itself reads as a disposition regime. [authoring judgment]

## 3. Scope and distinctions
An instance is the classification of one agent in one population as target-mediated over a dose range: many monoclonal antibodies show faster clearance at low doses that falls as the target saturates [S1, high] [S2, high].
- Capacity-limited kinetics BCSO:0590 (parent): any saturable pathway; here the saturable binder is the pharmacological target.
- Target engagement BCSO:0438: the binding as a pharmacodynamic event; here its effect on disposition.
- Target-site exposure BCSO:0609: exposure at the site; target-mediated disposition changes it.

## 4. Necessary conditions
- High-affinity binding to a pharmacological target.
- Target capacity small enough relative to dose that binding removes or holds a substantial fraction of agent.
- Exposure that is non-proportional to dose over a range.

## 5. Required attributes
- `agent_ref`, `target_ref`, `kon`, `koff` or `KD`, `R_tot` (target amount), `kint` (internalization), `linear_dose_range`, `population_ref`.

## 6. Connections
- is_a BCSO:0590 Capacity-limited kinetics (parent).
- is about (BCSOR:103) BCSO:0529 Pharmacological target, BCSO:0597 Elimination and BCSO:0609 Target-site exposure.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: linear above target saturation.

## 7. Domain profile bindings
Not warranted: target-mediated disposition is a model classification without a code in PK or clinical terminologies.

## 8. Physiological exemplar
Monoclonal antibodies against cell-surface targets: clearance is higher at low doses because target binding and internalization remove drug; at high doses the target saturates and clearance approaches the linear (non-specific) value [S2, high]. Noradrenaline binds adrenoceptors, but receptor binding is a negligible share of its disposition next to uptake and enzymatic removal, so it is not target-mediated [S3, moderate] [authoring judgment].

## 9. Failure and pathophysiology
Extrapolating low-dose kinetics to high doses (or the reverse) mispredicts exposure; changes in target load (tumour burden, inflammation) change clearance, so disease progression can alter exposure. [S2, high] [authoring judgment]

## 10. Observables and measurement
Dose-normalized exposure rising with dose; faster terminal decline at low concentrations; free and bound target measurements where assays exist [S2, high].

## 11. Temporal behaviour
Target turnover and induction change the nonlinearity over days to weeks; the target-mediated phase dominates late, at low concentrations. [S1, high]

## 12. Clinical reasoning use
Question: why does exposure rise more than proportionally with dose, and does target load change it? Ignoring it misdoses biologics at the extremes of dose and disease burden. [authoring judgment]

## 13. Intervention and pharmacological evidence
Loading or higher doses chosen to saturate target-mediated clearance are supported by model-based analyses [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
Input consumed by the very process it modulates: a control signal absorbed by the controller it acts on until that controller saturates. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Mager-Jusko general model: dC/dt = input − (kel + kon·R)·C + koff·RC; dR/dt = ksyn − kdeg·R − kon·C·R + koff·RC; dRC/dt = kon·C·R − (koff + kint)·RC. Quasi-equilibrium and Michaelis-Menten approximations follow when binding is fast. [S1, high]

## 16. Parameters and ranges
- second-order association rate constant | kon | agent- and target-specific | 1/(nM·h) | [S1, high]
- dissociation rate constant | koff | agent- and target-specific | 1/h | [S1, high]
- complex internalization rate constant | kint | agent- and target-specific | 1/h | [S1, high]
- total target amount | R_tot | target- and disease-specific | nM | [S1, high]

## 17. Computational realization
A `KineticOrder(kind=target_mediated){target, kon, koff, kint, R_tot, linear_range}`. RT07 uses the TMDD model to predict exposure; RT05 refuses linear dose scaling below the saturating range and flags changed target load (A31, A56). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It informs P017 ReassessmentRequired when a biologic loses exposure as target load changes. [authoring judgment]

## 19. Executable check
`tmdd_predict(dose, params)` returns exposure. It refuses linear extrapolation below the declared saturating dose, refuses missing target-load data when the model requires them, and refuses units mixing nM and mg/L without molecular weight.

## 20. Falsifier
If dose-normalized exposure of an agent classified as target-mediated were constant across doses spanning target saturation, the classification would be wrong.

## 21. Competency questions
- Does binding to the target contribute measurably to this agent's clearance?
- Will a change in target burden change exposure?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the linear range above saturation is declared.
- A39 Model-error allowance: target load varies between patients and over time.
- A56 Regime awareness: target-mediated and linear regimes are distinguished.

## 23. Source register
- S1: Mager DE and Jusko WJ, 2001, General pharmacokinetic model for drugs exhibiting target-mediated drug disposition, Journal of Pharmacokinetics and Pharmacodynamics 28(6):507 to 532.
- S2: Levy G, 1994, Pharmacologic target-mediated drug disposition, Clinical Pharmacology and Therapeutics 56(3):248 to 252.
- S3: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; adrenergic agonists chapter (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: as for its parent (BCSO:0590), the definition reads as a disposition regime while the parent chain is a classification (Kinetic order, an information content entity). Under Capacity-limited kinetics, TMDD can produce less-than-proportional exposure at low doses as well as more-than-proportional; the parent's Michaelis-Menten framing covers only the latter cleanly. Levy 1994 is cited for the concept; the monoclonal antibody statement is general, with no agent-specific numbers given.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
