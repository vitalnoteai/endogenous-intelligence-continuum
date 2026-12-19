---
id: BCSO:0061
label: Perturbation
module: M05
parent: Process
constraints: A02, A56, A58
predicates: none
links:
  - BCSOR:025 BCSO:0022 | contributes to: a perturbation can bend the system trajectory
  - BCSOR:073 BCSO:0224 | changes at rate: the rate of change of the perturbing input matters as much as its size
  - BCSOR:070 BCSO:0222 | persists for: pulse and sustained perturbations differ in duration
  - BCSOR:037 BCSO:0126 | has severity: magnitude is graded, as in haemorrhage classes
---
# BCSO:0061 Perturbation

## 1. Identity
ID BCSO:0061, label Perturbation, module M05 Stress, Adaptation & Compensation, RC-3.0 parent Process.
RC-3.0 definition: "A change in input, environment, structure, parameter, or state that can alter system trajectory."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: a change that happens over an interval, to an input, the environment, structure, a parameter or the state. Parent Process fits. The word "can" makes the class dispositional at its edge: a change counts even if regulation absorbs it completely. [authoring judgment]

## 3. Scope and distinctions
An instance is a declared change, with onset, magnitude, rate and duration, relative to a declared system (BCSO:0001). Acute blood loss of 20 percent of blood volume over 20 minutes is one.
- Stressor BCSO:0062: the influence that carries the perturbation, and only one able to raise demand, burden, damage or risk. A benign change (a small posture shift) is a perturbation; whether it is a stressor depends on its effect on demand.
- Adversarial perturbation BCSO:0293: a subclass in which an actor adapts to the system (A58). Haemorrhage is not adversarial.
- Transition BCSO:0023: a change of state. A perturbation is the cause side; the transition, if any, is the result.
- Intervention BCSO:0133: a deliberate, planned change. A transfusion is a perturbation of the state as well as an intervention; the intervention record carries its intent.
- Stress response BCSO:0063: the system's reaction, not the change itself.

## 4. Necessary conditions
- A declared system and the variable, parameter, input or structure that changes.
- A change relative to a stated prior condition, over a stated interval (A02).
- A plausible path from that change to the system trajectory; a change with no possible effect on trajectory is outside the class.

## 5. Required attributes
- `system_ref`, `target` (input, environment, structure, parameter or state variable), `onset_time`, `magnitude` with unit, `rate`, `duration`, `source` (internal or external to the boundary), `adversarial` (boolean, A58).

## 6. Connections
- is_a Process (release parent, upper level).
- contributes to (BCSOR:025) BCSO:0022 Trajectory: bleeding bends the trajectory of MAP, cardiac output and lactate; contribution, not sole cause, because regulation co-determines the path.
- changes at rate (BCSOR:073) BCSO:0224 Rate of change: the same volume lost fast or slow produces different responses.
- persists for (BCSOR:070) BCSO:0222 Duration: a single venesection is a pulse; an uncontrolled bleed is sustained.
- has severity (BCSOR:037) BCSO:0126 Severity: ATLS classes I to IV grade haemorrhage by estimated volume lost.
- Incoming: System BCSO:0001, Stability BCSO:0043, Robustness BCSO:0044 and Resilience BCSO:0077 are perturbed by this class; Environment BCSO:0005 causes it; Feedforward control BCSO:0037 responds to it.

## 7. Domain profile bindings
Not warranted: Perturbation is a domain-neutral process type; specific perturbations such as haemorrhage carry their own clinical codes in profiles.

## 8. Physiological exemplar
Acute haemorrhage in a 70 kg adult with about 5 L of blood volume (roughly 7 percent of body weight). ATLS grades loss as class I (up to 15 percent, up to 750 mL), class II (15 to 30 percent), class III (31 to 40 percent) and class IV (over 40 percent) [S1, high]. In humans, loss of about 10 percent of blood volume barely changes arterial pressure or cardiac output [S2, high].

## 9. Failure and pathophysiology
Reasoning fails when the perturbation is judged by its visible effect instead of its size: a class II loss with near-normal pressure is a large perturbation that regulation is absorbing [S1, high]. Rate also matters: rapid loss gives transcapillary refill and hormonal responses no time to act, so the same volume is worse lost fast [S2, high].

## 10. Observables and measurement
Rarely measured directly in trauma; estimated from external loss, imaging, mechanism, and response to fluid. Measured volumes (mL) in surgery and venesection; in lower-body negative pressure (LBNP) research, central hypovolaemia is applied in steps of mmHg of negative pressure as a controlled surrogate [S3, moderate].

## 11. Temporal behaviour
Characterized by onset, rate and duration: a pulse (single 450 mL donation over about 10 minutes), a ramp (steady bleed), or a step (sudden large loss). The system response has its own latency (baroreflex seconds, hormonal minutes, refill hours) [S2, high].

## 12. Clinical reasoning use
Question: how big is the perturbation, how fast, and is it still going on? Ignoring an ongoing perturbation leads to treating a compensated snapshot as stable when the input is still running. [authoring judgment]

## 13. Intervention and pharmacological evidence
Stopping the perturbation comes first: ATLS prioritizes haemorrhage control (direct pressure, tourniquet, surgery, angioembolization) over volume replacement [Evidence: guideline] [S1, high].

## 14. Non-biological realization
Loss of a large generator in a power grid, a step change in load on a server cluster. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A disturbance input d(t) in dx/dt = f(x, u, d, θ), or a change Δθ in a parameter, or a jump in state x(t0+) = x(t0-) + Δx [S4, high]. Attributes: magnitude ||d||, rate dd/dt, support [t0, t1].

## 16. Parameters and ranges
- blood volume, adult | BV | about 70 | mL/kg | [S1, high]
- class I haemorrhage upper bound | L_I | 15 | percent of blood volume | [S1, high]
- class II haemorrhage range | L_II | 15 to 30 | percent of blood volume | [S1, high]
- class III haemorrhage range | L_III | 31 to 40 | percent of blood volume | [S1, high]
- class IV haemorrhage lower bound | L_IV | above 40 | percent of blood volume | [S1, high]

## 17. Computational realization
A `Perturbation` event record with onset, magnitude, rate, duration and target, time-stamped (A02). RT05 reads it to decide which regulated variables to watch and to classify severity; RT11 keeps an obligation open while the perturbation is flagged ongoing. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes a perturbation directly; it enters through deficit and demand terms owned by M04.

## 19. Executable check
`perturbation(p)` validates target, onset, magnitude with unit, and duration or an ongoing flag. It refuses a perturbation with no time index (A02), and refuses a magnitude without a unit or reference (percent of what).

## 20. Falsifier
If grading the perturbation (estimated percent volume lost and rate) added nothing to predicting decompensation beyond current vital signs, the class would be doing no work in this profile.

## 21. Competency questions
- What changed, by how much, how fast, and is it still changing?
- Is the change random disturbance or a strategic actor (A58)?

## 22. Axiom bindings
- A02 State-time binding: a perturbation has onset and duration.
- A56 Regime awareness: a large perturbation can push the system across a regime boundary, so effects are not assumed proportional or reversible.
- A58 Adversarial distinction: random disturbance and adaptive adversaries are modelled separately.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, classes of haemorrhage (chapter/page not verified); verified 2026-12-18.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; circulatory shock (chapter/page not verified); verified 2026-12-18.
- S3: Schiller AM, Howard JT and Convertino VA, 2017, The physiology of blood loss and shock: new insights from a human laboratory model of hemorrhage, Experimental Biology and Medicine 242(8):874 to 883, doi:10.1177/1535370217694099; verified 2026-12-18.
- S4: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.

## 24. Known gaps and limitations
"Can alter trajectory" makes membership depend on a counterfactual; any change qualifies in principle. Profiles need a minimum magnitude to keep the class useful. Volume lost is usually estimated, not measured, in trauma.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
