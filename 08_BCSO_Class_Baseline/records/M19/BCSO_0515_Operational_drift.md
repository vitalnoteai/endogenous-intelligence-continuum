---
id: BCSO:0515
label: Operational drift
module: M19
parent: BCSO:0014
constraints: A32, A56, A57
predicates: none
links:
  - BCSOR:107 BCSO:0418 | violates: actual practice departs from the specified protocol
  - BCSOR:023 BCSO:0060 | depletes: each locally rational adaptation consumes part of the safety margin
  - BCSOR:025 BCSO:0289 | contributes to: drift moves the operating point toward a hazardous state
  - BCSOR:025 BCSO:0297 | contributes to: normalized deviance is a recognized precursor of major incidents
  - BCSOR:111 BCSO:0405 | inhibits: drift lowers intervention fidelity across the practices it affects
---
# BCSO:0515 Operational drift

## 1. Identity
ID BCSO:0515, label Operational drift, module M19 Safety, Security & Adversarial Systems, parent BCSO:0014 Process.
Definition: "Gradual migration of actual practice away from specified procedure toward a safety boundary, through locally rational adaptations and normalized deviance."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
A slow organizational process, visible only over time and across many instances of work. Parent BCSO:0014 Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the procedure, the practice observed, the direction and rate of migration, the pressures driving it, and the safety boundary approached. Rasmussen's model: pressures toward efficiency and least effort push practice toward the boundary of acceptable performance, and each step looks reasonable locally [S1, high]. Vaughan's normalization of deviance: anomalies that did not cause harm become accepted as normal [S2, high].
- Semantic drift BCSO:0215: change in the meaning of a term or mapping; operational drift is change in practice.
- Dataset shift BCSO:0811: change in data distribution; a model can drift operationally because its environment shifted, but the class here is the practice.
- Error BCSO:0513: a single departure; drift is the gradual, collective, often unnoticed acceptance of departures.
- Intervention fidelity BCSO:0405: the measured quality that drift lowers.

## 4. Necessary conditions
- A specified procedure and observed practice.
- A gradual, cumulative departure, not a single violation.
- Direction toward a safety boundary (reduced margin), not merely variation.

## 5. Required attributes
- `procedure_ref`, `practice_observations` over time, `departure` measure and trend, `pressures` (workload, production, alarm burden), `boundary_ref`, `margin` estimate, `time_span`.

## 6. Connections
- is_a BCSO:0014 Process (parent).
- violates (BCSOR:107) BCSO:0418 Intervention protocol.
- depletes (BCSOR:023) BCSO:0060 Safety margin [S1, high].
- contributes to (BCSOR:025) BCSO:0289 Hazardous state.
- contributes to (BCSOR:025) BCSO:0297 Incident: as in the Challenger launch decision [S2, high].
- inhibits (BCSOR:111) BCSO:0405 Intervention fidelity.

## 7. Domain profile bindings
Not warranted: drift is detected by audit trends; no terminology code exists for it in any named profile.

## 8. Physiological exemplar
Barcode medication administration was designed to check patient and drug at the bedside; studies documented workarounds such as scanning a copy of a wristband or overriding alerts, each adopted for local reasons and each removing a check [S3, high]. In a shock unit, independent double-checks of vasopressor pump programming may decay into a glance at the screen under workload, until a unit error (BCSO:0437) passes undetected [authoring judgment].

## 9. Failure and pathophysiology
The failure is the absence of a felt signal: each step is safe enough on the day, so the boundary is found by crossing it [S1, high] [S4, high]. Detection fails when monitoring compares practice only with recent practice rather than with specification [authoring judgment].

## 10. Observables and measurement
Audit of practice against specification over time (compliance rates, override rates, workaround counts), near-miss trends, and observation of work-as-done versus work-as-imagined [S3, high] [S4, high].

## 11. Temporal behaviour
Months to years; the rate is slow enough to escape notice, and recovery after an incident can be followed by renewed drift [S4, high].

## 12. Clinical reasoning use
Question: has everyday practice moved away from the specified safe procedure, and how much margin is left? Ignoring drift treats the eventual incident as a sudden individual failure [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: drift is countered by organizational measures (audit, feedback, redesign of work), not by clinical or pharmacological interventions.

## 14. Non-biological realization
Policy or behaviour drift in deployed software and agents: guardrails relaxed one exception at a time, alert thresholds raised to cut noise, specification erosion in a deployed model's operating rules. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Practice p(t) in a performance space with a safety boundary B; margin m(t) = dist(p(t), B); drift is dm/dt < 0 sustained over a window W while each local step Δp is accepted [S1, high] [authoring judgment].

## 16. Parameters and ranges
Not warranted: drift rates and margins are setting-specific; no general numeric value for either has been established.

## 17. Computational realization
A `Drift` monitor in RT11 comparing practice metrics with the specification (not with a rolling baseline) and raising an alert when a departure trend persists; RT12 retains the history so that drift can be reconstructed; changes that legitimize a departure go through change control. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. Drift erodes the conditions of P007 ActionAdmissible (safety checks skipped) without any single action failing the predicate; the monitor reports the trend. [authoring judgment]

## 19. Executable check
`drift(procedure, observations, window)` returns the departure trend relative to the specification. It refuses a rolling baseline as the comparator, refuses a drift claim from a single observation, and refuses to reclassify a departure as compliant without a recorded change to the procedure.

## 20. Falsifier
If organizations with documented gradual departures from procedure showed no higher incident rates than those without, over comparable periods, the claim that drift moves practice toward the boundary would be wrong for those settings.

## 21. Competency questions
- How far has current practice moved from the specified procedure?
- Which pressures drive the departures?
- How much safety margin remains?

## 22. Axiom bindings
- A32 Safety priority: production pressure must not silently override safety constraints.
- A56 Regime awareness: drift approaches a boundary beyond which local dynamics no longer hold.
- A57 Hazard primacy: the hazard and margin must be identified for drift to be measured.

## 23. Source register
- S1: Rasmussen J, 1997, Risk management in a dynamic society: a modelling problem, Safety Science 27(2-3):183 to 213, doi:10.1016/S0925-7535(97)00052-0.
- S2: Vaughan D, 1996, The Challenger Launch Decision: Risky Technology, Culture, and Deviance at NASA, University of Chicago Press, Chicago.
- S3: Koppel R, Wetterneck T, Telles JL and Karsh BT, 2008, Workarounds to barcode medication administration systems: their occurrences, causes, and threats to patient safety, Journal of the American Medical Informatics Association 15(4):408 to 423, doi:10.1197/jamia.M2616.
- S4: Dekker S, 2011, Drift into Failure: From Hunting Broken Components to Understanding Complex Systems, Ashgate, Farnham.

## 24. Known gaps and limitations
Release finding: the definition presumes direction toward a safety boundary; departures that improve safety (adaptive expertise) are excluded by definition, though the same monitoring detects both. The parent BCSO:0014 Process is generic; a profile needs an organizational scale (A53). Relation wished for: "erodes" from a process to a safeguard or control, more specific than inhibits.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
