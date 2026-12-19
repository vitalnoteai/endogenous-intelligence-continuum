---
id: BCSO:0287
label: Regime shift
module: M18
parent: Transition
constraints: A56, A02, A37
predicates: none
links:
  - BCSOR:044 BCSO:0285 | follows: a regime shift follows the crossing of a tipping point
  - BCSOR:069 BCSO:0021 | starts at: the shift starts from the operating point of one regime and ends at the operating point of another
  - BCSOR:027 BCSO:0286 | moderated by: hysteresis determines whether reversing the driver reverses the shift
  - BCSOR:019 BCSO:0061 | perturbed by: a perturbation can push the state across a basin boundary and trigger the shift
---
# BCSO:0287 Regime shift

## 1. Identity
ID BCSO:0287, label Regime shift, module M18 Multiscale, Network & Regime Dynamics, RC-3.0 parent Transition.
RC-3.0 definition: "A qualitative transition between dynamically distinct operating regimes or attractor regions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: a transition with a before-regime, an after-regime and a time of occurrence. Parent Transition fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the regime before, the regime after, the variables in which they differ qualitatively, the trigger (driver crossing a tipping point or perturbation crossing a basin boundary), and the time interval. The switch from sympathoexcitation to sympathoinhibition in haemorrhage (phase I to phase II) is one; the switch from aerobic to supply-dependent anaerobic metabolism below critical oxygen delivery is another.
- Transition BCSO:0023: any change of state; a regime shift changes the dynamics, not just the values. Test: after the change, do the same inputs produce qualitatively different responses?
- Decompensation BCSO:0074: loss of viability or function when compensation fails; it is a regime shift when the cause is a switch in dynamics, but can also be a gradual exhaustion.
- Deterioration BCSO:0155: a worsening trajectory that may stay within one regime.
- Tipping point BCSO:0285: the boundary; the shift is crossing it.

## 4. Necessary conditions
- Two dynamically distinct regimes (different attractors, feedback signs or control laws).
- A transition from one to the other within a stated interval (A02).
- A qualitative difference: a merely larger value of the same response is not a regime shift.

## 5. Required attributes
- `regime_before`, `regime_after`, `distinguishing_dynamics`, `trigger` (driver or perturbation), `tipping_point_ref`, `start_time`, `end_time`, `reversibility` (with hysteresis ref), `scale`, `evidence_basis`.

## 6. Connections
- is_a Transition BCSO:0023 (release parent).
- follows (BCSOR:044) BCSO:0285 Tipping point: phase II follows loss of about 30 percent of blood volume.
- starts at (BCSOR:069) BCSO:0021 Operating point: from a compensated operating point with high heart rate and held pressure to one with low heart rate and low pressure.
- moderated by (BCSOR:027) BCSO:0286 Hysteresis: early reinfusion reverses phase II; prolonged shock may not reverse with volume alone.
- perturbed by (BCSOR:019) BCSO:0061 Perturbation: a further bleed or anaesthetic induction can trigger the shift.
- Incoming: Transition BCSO:0023 and Decompensation BCSO:0074 map to it; Tipping point BCSO:0285 precedes it.

## 7. Domain profile bindings
Not warranted: regime shifts are domain-neutral dynamical events without a clean external terminology code.

## 8. Physiological exemplar
In conscious mammals and humans, progressive haemorrhage first produces sympathoexcitation, tachycardia and vasoconstriction (phase I); at around 30 percent loss there is an abrupt switch to sympathoinhibition, relative bradycardia and hypotension (phase II), mediated partly by cardiac vagal afferents and central opioid mechanisms [S1, moderate] [S2, moderate]. Barcroft and colleagues described this as posthaemorrhagic fainting [S3, moderate]. In phase II heart rate falls: this is failure of compensation, not recovery. [authoring judgment]

## 9. Failure and pathophysiology
The shift changes which interventions work and which signals mean what: in phase II, falling heart rate accompanies collapse, so an algorithm reading heart rate as control effort misreads failure as relief [S1, moderate] [authoring judgment]. Reasoning that assumes one regime throughout (for example, a linear model fitted to phase I data) fails at the shift (A56).

## 10. Observables and measurement
A regime shift is detected by a change in the relation between variables, not a single value: heart rate and pressure moving together downward instead of in opposite directions, or lactate rising sharply as oxygen consumption becomes delivery-dependent [S1, moderate] [S4, high]. Change-point detection on multivariate time series, with early-warning statistics before the shift, is the computational form [S5, moderate].

## 11. Temporal behaviour
The shift itself is fast relative to the slow approach, often occurring over seconds to minutes in haemorrhage once the tipping point is reached [S1, moderate]. Whether it reverses depends on hysteresis and on how long the system stays in the new regime [S6, moderate].

## 12. Clinical reasoning use
Question: is the patient in the same regime as before, so that the same rules apply? Ignoring regime shifts leads to reading a falling heart rate near 30 percent blood loss as improvement and delaying transfusion and haemorrhage control [S1, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
Restoring circulating volume with blood products and controlling bleeding reverses phase II in its early stage; vasopressors do not substitute for volume in haemorrhage [Evidence: guideline] [S7, moderate].

## 14. Non-biological realization
The collapse of a clear lake to a turbid state, or the switch of a power system from synchronous operation to islanding after a fault [S6, moderate]. Mapping kind: control; TM0.

## 15. Mathematical representation
A regime is a region of state space attracted to a given attractor A_i under dx/dt = f(x, μ). A regime shift on [t₀, t₁] is a trajectory with x(t₀) in the basin B(A_i) and x(t₁) in B(A_j), i ≠ j, caused either by μ crossing a bifurcation value μ* (driver-induced) or by a perturbation moving x across the basin boundary (noise- or shock-induced) [S8, high] [S6, moderate].

## 16. Parameters and ranges
- blood volume loss at which phase II typically begins | L_phaseII | about 30 | percent of blood volume | [S1, moderate]

## 17. Computational realization
A `RegimeShift` event `{regime_before, regime_after, distinguishing_dynamics, trigger, tipping_point_ref, start_time, end_time, reversibility}` written by RT11 (monitor) when change-point detection or a model-based regime classifier fires. RT05 (semantic validator) refuses to apply a model or effort proxy calibrated in one regime after a shift to another without revalidation (A56), and passes the event to the P004 evaluator as possible decompensation. RT06 (event-sourced state store) records the event so later reasoning knows which regime each observation belongs to. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Regime shift in its release source; P004 Decompensated is a transition that may coincide with a regime shift, but the shift is not one of its terms.

## 19. Executable check
`validate_regime_shift(e)` refuses an event with the same regime before and after, with no time interval, or with no distinguishing dynamics; it refuses to treat a falling heart rate as reduced control effort when a phase II shift is detected or cannot be excluded.

## 20. Falsifier
If, across the declared tipping point, the relations between variables (for example, the opposite movement of heart rate and pressure under baroreflex control) remained the same and only magnitudes changed, the event is a transition within one regime, not a regime shift.

## 21. Competency questions
- Has the system changed regime, and on what evidence?
- Which models, proxies and rules calibrated before the shift are no longer valid?
- Is the shift reversible by removing the trigger, or does hysteresis apply?

## 22. Axiom bindings
- A56 Regime awareness: models do not assume reversible local dynamics across a shift.
- A02 State-time binding: the shift has a start and end in time and separates observations by regime.
- A37 Multi-scale consistency: a regime shift at one scale (reflex control) is not projected to another (organ metabolism) without a model.

## 23. Source register
- S1: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S2: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11, PMID 33577122; pages not verified; verified 2026-12-18.
- S3: Barcroft H, Edholm OG, McMichael J and Sharpey-Schafer EP, 1944, Posthaemorrhagic fainting: study by cardiac output and forearm flow, Lancet 1944(1), 489 to 491 (page to confirm).
- S4: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, chapter on oxygen transport and circulatory shock; chapter/page not verified; verified 2026-12-18.
- S5: Scheffer M et al., 2009, Early-warning signals for critical transitions, Nature 461:53 to 59.
- S6: Scheffer M et al., 2001, Catastrophic shifts in ecosystems, Nature 413:591 to 596.
- S7: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S8: Strogatz SH, Nonlinear Dynamics and Chaos, 2nd edition, 2015, chapter on bifurcations (page to confirm).

## 24. Known gaps and limitations
The RC-2.2 core, carried into RC-3.0 has no relation linking a regime shift to the two regimes it connects; starts at / ends at with an operating point is the nearest fit and covers only one end per link. The phase II threshold varies with rate of loss, anaesthesia and species. Decompensation BCSO:0074 and this class overlap; the RC-2.2 core, carried into RC-3.0 does not say when decompensation is a regime shift.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
