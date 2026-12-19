---
id: BCSO:0286
label: Hysteresis
module: M18
parent: System quality
constraints: A56, A02, A22
predicates: none
links:
  - BCSOR:066 BCSO:0285 | has boundary condition: the hysteretic region lies between distinct forward and return tipping points
  - BCSOR:025 BCSO:0094 | contributes to: when the return threshold is not reached, dysfunction persists after the stressor is removed
  - BCSOR:027 BCSO:0157 | moderated by: the recovery process needs more than reversal of the insult when the path back differs
---
# BCSO:0286 Hysteresis

## 1. Identity
ID BCSO:0286, label Hysteresis, module M18 Multiscale, Network & Regime Dynamics, RC-3.0 parent System quality.
RC-3.0 definition: "Path dependence in which transitions or recovery thresholds differ according to prior state or direction of change."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a system's dynamics: its response depends on history, not only on current inputs. Parent System quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the variable driven, the response, the forward and return thresholds (or curves), and the prior states that select between them. The lung pressure-volume relation is one: at a given pressure, lung volume is higher on deflation than on inflation.
- Tipping point BCSO:0285: a boundary; hysteresis exists when forward and return boundaries differ.
- Regime shift BCSO:0287: the transition; hysteresis decides whether reversing the driver reverses the shift.
- Latency BCSO:0227: a delay before response. Test: if waiting longer at the same input brings the response back, it is delay; if the response stays different indefinitely, it is hysteresis.
- Residual dysfunction BCSO:0094: an outcome to which hysteresis can contribute.

## 4. Necessary conditions
- A driver that can move in two directions.
- Different responses or thresholds for the same driver value depending on direction or prior state.
- Persistence of the difference beyond the system's relaxation time (otherwise it is lag).

## 5. Required attributes
- `driver` with unit, `response` with unit, `forward_threshold`, `return_threshold`, `memory_variable` (what carries the history), `relaxation_time`, `time` (A02), `evidence_basis`.

## 6. Connections
- is_a System quality (release parent).
- has boundary condition (BCSOR:066) BCSO:0285 Tipping point: lungs open at a higher pressure on inflation than the pressure at which they close on deflation.
- contributes to (BCSOR:025) BCSO:0094 Residual dysfunction: after prolonged shock, vascular hyporesponsiveness and organ injury persist after volume is restored.
- moderated by (BCSOR:027) BCSO:0157 Recovery process: recovery must do more than undo the insult, for example recruitment manoeuvres or support while vascular reactivity recovers.
- Incoming: Regime shift BCSO:0287 is moderated by it.

## 7. Domain profile bindings
Not warranted: hysteresis is a domain-neutral dynamical quality with no clean external code.

## 8. Physiological exemplar
The static pressure-volume curve of the lung shows hysteresis: at the same transpulmonary pressure, volume is greater during deflation than inflation, because of surfactant behaviour and alveolar recruitment [S1, high]. In haemorrhage, Wiggers described that after a prolonged period of hypotension, reinfusion of the shed blood no longer restored stable pressure, and the animals died ("irreversible" shock) [S2, moderate]. The return path from prolonged shock differs from the path into it. [authoring judgment]

## 9. Failure and pathophysiology
In prolonged shock, vascular hyporeactivity to catecholamines, endothelial injury and cellular energy failure mean that restoring volume does not restore the prior state [S2, moderate] [S3, moderate]. The reasoning failure is to assume that removing the insult returns the system along the same path (A56), for example expecting pressure to normalize once the volume deficit is replaced.

## 10. Observables and measurement
Hysteresis is shown by driving a variable up and down and recording the response on each limb: pressure-volume loops on a ventilator (cmH2O against mL), or the pressure response to volume during haemorrhage and reinfusion [S1, high] [S2, moderate]. The area between limbs or the gap between thresholds quantifies it. [authoring judgment]

## 11. Temporal behaviour
The width of the hysteresis loop can grow with the duration of the insult: short hypotension is reversible by volume, prolonged hypotension less so [S2, moderate]. Hysteresis persists until the memory variable (for example vascular reactivity or recruited lung volume) changes. [authoring judgment]

## 12. Clinical reasoning use
Question: will reversing the cause reverse the effect, and how much more than reversal is needed? Ignoring hysteresis leads to judging resuscitation by the amount of volume replaced and to surprise when pressure does not follow, and to premature de-escalation of support in recovering patients. [authoring judgment]

## 13. Intervention and pharmacological evidence
Major-haemorrhage guidance emphasizes minimizing time to haemorrhage control and permissive hypotension only for a limited period, consistent with the harm from prolonged shock [Evidence: guideline] [S3, moderate]. In ventilated lungs, positive end-expiratory pressure exploits pressure-volume hysteresis to keep recruited alveoli open [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
A thermostat with a dead band switches heating on and off at different temperatures to avoid chattering; magnetic hysteresis in ferromagnetic materials [S4, high]. Mapping kind: control; TM0.

## 15. Mathematical representation
For a bistable system dx/dt = f(x, μ), as μ increases the system jumps at μ₁* and as μ decreases it jumps back at μ₂* ≠ μ₁*; for μ₂* < μ < μ₁* two stable states coexist and the one occupied depends on history [S4, high]. The loop width |μ₁* − μ₂*| measures hysteresis. A relay model writes y(t) = H[x(·)](t), a functional of the input history rather than of x(t) alone. [authoring judgment]

## 16. Parameters and ranges
Not warranted: the width of physiological hysteresis loops varies with condition and method, and no stable reference values exist for the circulatory instance.

## 17. Computational realization
A `Hysteresis` record `{driver, response, forward_threshold, return_threshold, memory_variable, relaxation_time}` attached to a model. RT05 (semantic validator) refuses a recovery prediction that assumes reversal along the forward path when hysteresis is declared (A56). RT06 (event-sourced state store) keeps the state history the memory variable needs. RT11 (monitor) keeps a recovery obligation open until the return threshold, not the forward one, is crossed (A22). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Hysteresis in its release source; it constrains how P009 Recovered horizons are set, but is not a predicate argument.

## 19. Executable check
`validate_hysteresis(h)` refuses a record with equal forward and return thresholds, with no memory variable, or with a difference shorter than the relaxation time (that is lag). `predict_recovery(model)` refuses to use the forward threshold for return when hysteresis is declared.

## 20. Falsifier
If, after prolonged shock in a well-controlled model, restoring volume returned pressure and organ function along the same curve as the descent, the claimed hysteresis would be absent in that setting.

## 21. Competency questions
- Will reversing the cause return the system along the same path?
- What threshold must be crossed on the way back, and what carries the memory?
- How does the duration of the insult change the return path?

## 22. Axiom bindings
- A56 Regime awareness: reversible local dynamics are not assumed across a hysteretic boundary.
- A02 State-time binding: the state history, indexed in time, is part of what determines the response.
- A22 Recovery persistence: recovery criteria use the return threshold and a persistence horizon.

## 23. Source register
- S1: West JB and Luks AM, West's Respiratory Physiology: The Essentials, 11th edition, Wolters Kluwer (ISBN 9781975139186), chapter on mechanics of breathing; year, chapter and page not verified; verified 2026-12-18.
- S2: Wiggers CJ, 1950, Physiology of Shock, Commonwealth Fund, New York (page to confirm).
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S4: Strogatz SH, Nonlinear Dynamics and Chaos, 2nd edition, 2015, chapter on bifurcations and hysteresis (page to confirm).

## 24. Known gaps and limitations
The irreversible-shock exemplar comes from historical animal models; in humans, the separation of true hysteresis from ongoing injury is not well established. The release definition does not distinguish hysteresis from slow relaxation; this record adds the relaxation-time test. The RC-2.2 core, carried into RC-3.0 has no relation for "return path differs from"; has boundary condition is the nearest fit.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
