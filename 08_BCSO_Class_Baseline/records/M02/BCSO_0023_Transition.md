---
id: BCSO:0023
label: Transition
module: M02
parent: Process
constraints: A02, A56
predicates: none
links:
  - BCSOR:044 BCSO:0016 | follows: a transition follows the prior state it leaves and precedes the state it reaches
  - BCSOR:026 BCSO:0014 | mediated by: a transition is driven by underlying processes
  - BCSOR:064 BCSO:0287 | maps to: some transitions are regime shifts
---
# BCSO:0023 Transition

## 1. Identity
ID BCSO:0023, label Transition, module M02 Function & State, RC-3.0 parent Process.
RC-3.0 definition: "A process by which a system moves from one state or state region to another."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process with a defined origin region and destination region. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
- Trajectory BCSO:0022: the whole path; a transition is a segment between named regions.
- Regime shift BCSO:0287: a transition into a qualitatively different dynamic regime; most transitions are not.
- Decompensation BCSO:0074: one specific transition, out of compensated viability.

## 4. Necessary conditions
- An origin state or region and a destination state or region, both declared.
- The system moves from one to the other over an interval.

## 5. Required attributes
- `from_region`, `to_region`, `interval`, `driver_processes[]`, `reversible` (true, false or unknown).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- precedes / follows (BCSOR:044) BCSO:0016 System state: the compensated state precedes the decompensated state.
- mediated by (BCSOR:026) BCSO:0014 Process: continued bleeding drives the transition.
- maps to (BCSOR:064) BCSO:0287 Regime shift: the phase I to phase II haemorrhage turn is a candidate regime shift.

## 7. Domain profile bindings
Not warranted: transitions are model-specific movements between declared regions, not codable concepts.

## 8. Physiological exemplar
Transition from compensated to decompensated haemorrhagic shock: arterial pressure, maintained by vasoconstriction and tachycardia, falls abruptly once loss passes about 20 to 30 percent and the sympathoinhibitory phase begins [S1, high].

## 9. Failure and pathophysiology
Some transitions are hard to reverse: prolonged shock produces a state where restoring volume no longer restores pressure, described as irreversible shock [S2, moderate].

## 10. Observables and measurement
Transitions are detected as changes in state classification across successive measurements; the timing resolution is limited by sampling frequency. [authoring judgment]

## 11. Temporal behaviour
Transitions vary from abrupt (minutes, the phase II fall) to gradual (hours, renal recovery) [S1, high].

## 12. Clinical reasoning use
Naming the transition being prevented ("compensated to decompensated") fixes what to watch for and when to escalate. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: Transition is a general class; interventions that prevent or reverse specific transitions are recorded with those interventions in M09 and M10.

## 14. Non-biological realization
Loss of synchronism in a power system after a fault; identity/reuse for the class, heuristic for any claim of shared mechanism with shock. [authoring judgment]

## 15. Mathematical representation
A path segment from region R_a to region R_b in X; in discrete models, an edge in a state-transition graph with a rate or probability. [authoring judgment]

## 16. Parameters and ranges
Not warranted: transition rates and thresholds are specific to each transition and recorded with that instance or with Tipping point BCSO:0285.

## 17. Computational realization
A transition event in RT06 linking two classified states. RT05 evaluates P004 on consecutive states to detect decompensation transitions; RT11 raises obligations when a watched transition occurs. [authoring judgment]

## 18. Predicate roles
P004 Decompensated(Z_t-1, Z_t, Profile) is the predicate form of one transition: it takes two consecutive states and outputs whether the transition out of viable or compensated operation occurred [S3, high]. [authoring judgment]

## 19. Executable check
`detect_transition(x_prev, x_next, regions)` refuses undeclared regions or states from different contexts.

## 20. Falsifier
If states classified on either side of the declared transition do not differ in outcomes or dynamics, the transition boundary is not meaningful.

## 21. Competency questions
- Has the system crossed from compensated to decompensated?
- Can this transition be reversed?

## 22. Axiom bindings
- A02 State-time binding: transitions are time stamped.
- A56 Regime awareness: transitions across regime boundaries are not assumed reversible.

## 23. Source register
- S1: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 24 (circulatory shock); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P004.

## 24. Known gaps and limitations
"Irreversible shock" is a clinical-physiological concept whose mechanism is debated; the record cites it at moderate confidence only.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
