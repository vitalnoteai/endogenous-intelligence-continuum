---
id: BCSO:0077
label: Resilience
module: M05
parent: System quality
constraints: A08, A22, A30, A56
predicates: none
links:
  - BCSOR:019 BCSO:0061 | perturbed by: resilience is defined against a stated disturbance
  - BCSOR:066 BCSO:0167 | has boundary condition: restoration must happen within a recovery horizon
  - BCSOR:050 BCSO:0165 | meets recovery criterion: resilience is shown by meeting declared recovery criteria
  - BCSOR:027 BCSO:0050 | moderated by: reserve capacity changes how much disturbance can be absorbed
  - BCSOR:027 BCSO:0281 | moderated by: redundancy supports absorption and restoration
---
# BCSO:0077 Resilience

## 1. Identity
ID BCSO:0077, label Resilience, module M05 Stress, Adaptation & Compensation, RC-3.0 parent System quality.
RC-3.0 definition: "Ability to absorb disturbance and restore required function and viable state within a defined recovery horizon."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A dispositional system quality: shown only when a disturbance happens. Parent System quality fits. [authoring judgment]

## 3. Scope and distinctions
- Robustness BCSO:0044: preserve function despite perturbation (no loss). Resilience allows loss but requires restoration within a horizon.
- Stability BCSO:0043: return of trajectories near an equilibrium; resilience includes large disturbances and restoration of function, not only state.
- Compensatory capacity BCSO:0067: how much can be held during the disturbance; resilience adds the restoration afterwards.
- Recovered state BCSO:0235: one outcome; resilience is the ability that produces it.
- Fragility BCSO:0284: low resilience or robustness to a class of disturbance.

## 4. Necessary conditions
- A declared disturbance class.
- A required function and viable state.
- A recovery horizon within which both are restored (A22).

## 5. Required attributes
- `disturbance_class`, `function_ref`, `recovery_criteria[]`, `recovery_horizon`, `absorption_measure`, `restoration_time`.

## 6. Connections
- is_a System quality (release parent, upper level).
- perturbed by (BCSOR:019) BCSO:0061 Perturbation: a stated haemorrhage size and rate.
- has boundary condition (BCSOR:066) BCSO:0167 Recovery horizon: restoration later than the horizon is not resilience.
- meets recovery criterion (BCSOR:050) BCSO:0165 Recovery criterion: lactate normalized, urine output restored, no vasopressor, haemoglobin stable.
- moderated by (BCSOR:027) BCSO:0050 Reserve capacity: young, fit patients absorb more.
- moderated by (BCSOR:027) BCSO:0281 Redundancy: multiple compensatory mechanisms back each other up.

## 7. Domain profile bindings
Not warranted: resilience is a general systems quality with no clean clinical terminology code.

## 8. Physiological exemplar
A healthy adult who loses 10 percent of blood volume at donation shows little change in pressure or output and restores plasma volume within about a day and red cell mass over weeks [S1, high]. After controlled haemorrhage and transfusion, lactate clearance over hours is used as a marker of restored perfusion [S2, moderate].

## 9. Failure and pathophysiology
Loss of resilience: the same disturbance takes longer to recover from, or does not recover. Near a critical transition, recovery from small perturbations slows (critical slowing down) [S3, moderate]. Reasoning fails when output normalization is taken as restoration while reserve and burden are not (A08). [authoring judgment]

## 10. Observables and measurement
Time to restore function after a disturbance (min to days), depth of the drop, and the recovery criteria in field 6; lactate clearance (percent per hour) after resuscitation [S2, moderate].

## 11. Temporal behaviour
Defined over the recovery horizon. Resilience itself changes over time: lower with age, illness and accumulated burden [S4, moderate].

## 12. Clinical reasoning use
Question: will this system restore required function within the horizon after this disturbance? The error from ignoring it is equating a fast return of blood pressure with recovery. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: resilience is a dispositional quality, and no intervention has been validated against it as a measured endpoint.

## 14. Non-biological realization
Grid restoration (black start) within a defined time after a major outage. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
For disturbance class D and horizon H: Resilient iff ∀ d ∈ D, x(t0) ∈ K ⇒ ∃ t ≤ t0 + H with y(t) ∈ Y_required and x(t) ∈ K thereafter for the persistence window. Graded by depth of drop and time to recovery [S4, moderate].

## 16. Parameters and ranges
- blood volume lost at donation, about 450 mL | L_donation | about 10 | percent of blood volume | [S1, high]
- arterial lactate, upper normal (recovery criterion) | Lac | about 2 | mmol/L | [S2, moderate]

## 17. Computational realization
A profile-level assessment over a disturbance class and horizon, computed from recovery trajectories and recovery criteria. RT05 evaluates it after an episode; RT11 holds the recovery obligation until criteria are met within the horizon. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names resilience; it is assessed through P009 Recovered evaluated over the recovery horizon.

## 19. Executable check
`resilience(system, disturbance_class, horizon)` requires a disturbance class, recovery criteria and horizon. It refuses a resilience claim with no recovery horizon (A22), and refuses one based only on output returning to range.

## 20. Falsifier
If systems rated more resilient did not restore function faster or more completely after a standard disturbance, the rating is not measuring resilience.

## 21. Competency questions
- After this disturbance, will required function be restored within the horizon?
- Is recovery slowing, an early sign of lost resilience?

## 22. Axiom bindings
- A08 Health beyond output: restoration includes reserve and burden, not only output.
- A22 Recovery persistence: restoration is judged against criteria and a horizon.
- A30 Counterexample obligation: a resilience claim names the disturbance that would defeat it.
- A56 Regime awareness: beyond a tipping point, restoration may not occur.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; circulatory shock and red blood cells (chapter/page not verified); verified 2026-12-18.
- S2: Vincent JL and De Backer D, 2013, Circulatory shock, New England Journal of Medicine 369(18).
- S3: Scheffer M et al., 2009, Early-warning signals for critical transitions, Nature 461(7260).
- S4: Holling CS, 1973, Resilience and stability of ecological systems, Annual Review of Ecology and Systematics 4.

## 24. Known gaps and limitations
Resilience is only observable after a disturbance, so prospective assessment relies on proxies. No release predicate is defined for it; it overlaps with P009 Recovered over a disturbance class.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
