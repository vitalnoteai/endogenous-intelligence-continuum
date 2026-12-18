---
id: BCSO:0213
label: Boundary condition
module: M13
parent: Information content entity
constraints: A31, A39, A56
predicates: P012
links:
  - BCSOR:067 BCSO:0212 | has counterexample: the case showing failure just outside the condition, which often located it
  - BCSOR:094 BCSO:0276 | valid at scale: a boundary condition is stated at a scale and may differ at another
  - BCSOR:031 BCSO:0109 | has provenance: the source or experiment that established the limit
---
# BCSO:0213 Boundary condition

## 1. Identity
ID BCSO:0213, label Boundary condition, module M13 Translation, RC-3.0 parent Information content entity.
RC-3.0 definition: "Condition limiting where a model, mechanism, mapping, or inference is expected to remain valid."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared condition on a claim. It is not the physical boundary of a system (that is System boundary BCSO:0004) nor a boundary condition in the differential-equation sense, though it can include one. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names one condition and the claim it limits. "Poiseuille's relation between pressure gradient, radius and flow holds for steady laminar flow of a Newtonian fluid in a rigid tube" states boundary conditions for a model [S2, high].
- System boundary BCSO:0004: what is inside a system. A boundary condition limits where a claim is valid.
- Mapping scope BCSO:0207: a bundle of boundary conditions plus scale, horizon and context for one translation claim. A boundary condition can also limit a model or inference with no mapping involved.
- Viability envelope BCSO:0020: the region of state in which a system survives. A boundary condition is the region in which a claim holds; the two often differ.
- Precondition BCSO:0144: what must hold before an action; a boundary condition is what must hold for a claim to remain valid.
- Counterexample BCSO:0212: a case of failure; a boundary condition is the declared limit that explains it.

## 4. Necessary conditions
- A claim it limits (model, mechanism, mapping or inference).
- A condition that can be evaluated as holding or not.
- Remove the claim and the condition limits nothing.

## 5. Required attributes
- `claim_ref`, `condition` (expression over named variables, with units), `scale` (A53), `basis` (source or experiment), `known_failure_beyond` (counterexample refs), `declared_at` (A02).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has counterexample (BCSOR:067) BCSO:0212 Counterexample: the phase II heart-rate fall near 30 percent loss locates the limit of "heart rate tracks effort".
- valid at scale (BCSOR:094) BCSO:0276 Scale: Poiseuille's limits are stated for a vessel segment; at the capillary scale blood's particulate nature dominates.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: the textbook, trial or experiment establishing the condition.
- Incoming: Translation mapping BCSO:0205, Domain realization BCSO:0210, Counterexample BCSO:0212 and Mechanism-preserving mapping BCSO:0217 have boundary conditions (BCSOR:066); Mapping scope BCSO:0207 has them as parts; Domain profile BCSO:0209 is constrained by them; records in M04 already link to this class.

## 7. Domain profile bindings
Not warranted: no external terminology codes a validity limit as an object; standards describe limits only in narrative text.

## 8. Physiological exemplar
Poiseuille's law (flow proportional to pressure gradient times radius to the fourth power, inversely to viscosity and length) assumes steady laminar flow of a Newtonian fluid in a rigid cylindrical tube [S2, high]. Blood is non-Newtonian, its apparent viscosity falls in small vessels (Fåhraeus-Lindqvist effect), vessels are distensible and flow is pulsatile, so the law is an approximation inside those limits [S2, high]. Above a Reynolds number of about 200 to 400, turbulence appears at branches, and above about 2000 even in straight vessels, breaking the laminar condition [S2, moderate].

## 9. Failure and pathophysiology
Boundary conditions fail by omission (a model used as if universal, which A31 forbids [S1, high]), by being too loose (the stated region includes cases where the claim fails), and by regime crossing: a model fitted to compensated haemorrhage extrapolated across the phase II switch, where local linear dynamics no longer apply (A56) [S3, moderate].

## 10. Observables and measurement
The condition's variables are observed in the usual way (Reynolds number from velocity, diameter, density and viscosity; blood loss as percent of estimated blood volume), and the check is whether the current case lies inside the condition [S2, high].

## 11. Temporal behaviour
A condition can be time-dependent: a claim valid for the first minutes of haemorrhage (baroreflex dominance) is not valid at hours (renal and hormonal dominance) [S2, high]. The declaration itself changes only when new evidence moves the limit. [authoring judgment]

## 12. Clinical reasoning use
The question it answers: "Is this patient inside the region where this rule was shown to work?" Ignoring it applies the shock index to a beta-blocked or paced patient whose heart rate cannot rise, so a normal index gives false reassurance [S4, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: a boundary condition limits claims about interventions but carries no intervention evidence of its own.

## 14. Non-biological realization
The droop-based frequency response of a grid is linear only for small deviations; large losses trigger under-frequency load shedding, a different regime. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A predicate b: X → {TRUE, FALSE, UNKNOWN} over the claim's input space X. A claim φ with boundary conditions B is asserted only on {x ∈ X : ∀ b ∈ B, b(x) = TRUE}; outside, φ is not asserted (not negated). Example: Re = ρ v D / μ, laminar condition b(x) = [Re < Re_crit]. [S2, high]

## 16. Parameters and ranges
- Reynolds number above which turbulence appears at vessel branches | Re_branch | about 200 to 400 | dimensionless | [S2, moderate]
- Reynolds number above which turbulence occurs in straight vessels | Re_crit | about 2000 | dimensionless | [S2, moderate]
- blood loss beyond which the compensated-phase model no longer holds | L_phaseII | about 30 | percent of blood volume | [S3, moderate]

## 17. Computational realization
A `BoundaryCondition` predicate attached to a model, mapping or rule, evaluated by RT05 (semantic validator) on each use; outside the region the claim returns NOT ASSERTED rather than FALSE, and UNKNOWN when a variable is missing. RT11 (monitor) watches for a case drifting toward a declared boundary and raises an event before it is crossed. [authoring judgment]

## 18. Predicate roles
- P012 MappingEntitled(mapping, use, Profile): boundary conditions are one of the inputs P012 reads, and RC-3.0 names this class in its source basis [S6, high]. What the class contributes is the region over which the mapping may be used at all: P012 is FALSE for a use whose case lies outside a declared condition, and UNKNOWN, not TRUE, when a condition cannot be evaluated or when the mapping declares none and does not state that none are known [S6, high].

## 19. Executable check
`within_bounds(x, B)` refuses to evaluate a claim when any condition is FALSE, returns UNKNOWN when a condition cannot be evaluated (A12), and refuses a claim that declares no boundary conditions and no statement that none are known.

## 20. Falsifier
If a claim held equally well inside and outside a declared boundary condition, across adequate tests, the condition would not be a real validity limit and the record of it would be wrong.

## 21. Competency questions
- Under what conditions is this model, mapping or rule valid?
- Is the current case inside those conditions?
- What happens just outside them, and which counterexample shows it?

## 22. Axiom bindings
- A31 Boundary-condition obligation: models and mappings state their known validity limits; absence of known limits does not imply universality.
- A39 Model-error allowance: out-of-distribution conditions are represented, and a boundary condition is the declared edge of the distribution.
- A56 Regime awareness: local dynamics are not assumed across a regime boundary such as the phase II switch.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, A_constraints_v3.0.csv (A12, A31, A39, A56) and UBSRL_predicates_v3.0.csv (P012).
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia, ISBN 978-0-323-59712-8; chapter 14, Overview of the Circulation; Biophysics of Pressure, Flow, and Resistance, with chapters 18 and 19 for reflex versus renal time scales (page not verified); verified 2026-12-18.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; chapter 3, Shock, confounding factors in elderly, beta-blocked and paced patients (page not verified); verified 2026-12-18.
- S6: BCSO-UBSRL RC-3.0 release, UBSRL_predicates_v3.0.csv, definitions and source bases of the predicates named above.

## 24. Known gaps and limitations
Release finding: "Boundary condition" collides with the mathematical term (values fixed on a domain boundary for a differential equation); the RC-3.0 definition means a validity limit. The release relations have no "explained by" link from a counterexample to the condition that accounts for it, so that relation is held only in attributes.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
