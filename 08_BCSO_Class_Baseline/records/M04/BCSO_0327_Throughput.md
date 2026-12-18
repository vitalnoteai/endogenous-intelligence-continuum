---
id: BCSO:0327
label: Throughput
module: M04
parent: Quality
constraints: A02, A08, A42
predicates: none
links:
  - BCSOR:117 BCSO:0014 | quality of: the realized completion rate of a process or system
  - BCSOR:018 BCSO:0048 | constrained by: throughput cannot exceed capacity
  - BCSOR:018 BCSO:0058 | constrained by: system throughput is limited by the slowest step
  - BCSOR:079 BCSO:0242 | throughput is stated in units of work per unit time
  - BCSOR:108 BCSO:0230 | has horizon: throughput is counted over a stated observation window
---
# BCSO:0327 Throughput

## 1. Identity
ID BCSO:0327, label Throughput, module M04 Resource, Capacity & Reserve, RC-3.0 parent Quality. Tier 2.
Definition (RC-3.0 additions): "Realized rate at which a system completes units of work over a stated interval, as distinct from maximal capacity."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A quality of a process or system: a realized rate. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
Instances: patients discharged from an ED per hour; cardiac output as blood pumped per minute; tokens generated per second.
- Capacity BCSO:0048: the maximum; throughput is what is realized.
- Utilization BCSO:0054: throughput over capacity.
- Flux BCSO:0853: transfer rate across a surface; throughput counts completed units of work.
- Efficiency BCSO:0323: throughput per unit input.

## 4. Necessary conditions
- Defined unit of completed work.
- Stated interval.
- Realized (counted), not nominal.

## 5. Required attributes
- `system_ref`, `work_unit`, `interval` (A02), `count` or `rate` with unit (A42), `capacity_ref`, `method`.

## 6. Connections
- quality of (BCSOR:117) BCSO:0014 Process.
- constrained by (BCSOR:018) BCSO:0048 Capacity and (BCSOR:018) BCSO:0058 Bottleneck.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- has horizon (BCSOR:108) BCSO:0230 Observation window.

## 7. Domain profile bindings
Not warranted: throughput is generic; cardiac output has codes, but the class itself has no clean domain binding.

## 8. Physiological exemplar
Resting cardiac output in an adult is about 5 L/min; during maximal exercise it can rise several-fold, roughly 4 to 7 times resting [S1, moderate]. In haemorrhage, realized cardiac output falls with preload while capacity of a healthy heart is unchanged: the limit is input, not the pump. ED throughput is limited by downstream inpatient beds (boarding) [S3, high].

## 9. Failure and pathophysiology
Throughput falls when input fails (hypovolaemia), when a bottleneck saturates, or when capacity is lost. Reasoning errors: treating capacity as throughput, or measuring throughput over an interval too short to be stable. [authoring judgment]

## 10. Observables and measurement
Counts of completed units per interval from timestamps; cardiac output by thermodilution or echocardiography in L/min [S1, high].

## 11. Temporal behaviour
Varies minute to minute; meaningful only averaged over the stated interval. [authoring judgment]

## 12. Clinical reasoning use
Question: how much work is actually being completed, and what limits it? Little's law (WIP = throughput × time in system) links throughput to crowding [S2, high]. Ignoring the distinction from capacity leads to adding capacity where input or a downstream step is the limit. [authoring judgment]

## 13. Intervention and pharmacological evidence
In hypovolaemic shock, restoring preload by volume and blood replacement restores cardiac output because the limit is input, not pump capacity [Evidence: guideline] [S4, moderate].

## 14. Non-biological realization
Requests completed per second, tokens per second, jobs per hour. Mapping kind: identity; TM0. [authoring judgment]

## 15. Mathematical representation
X = N_completed(Δt) / Δt ≤ min_k c_k (bottleneck capacity) [S2, high]. Little's law: L = X·W in steady state, where X equals arrival rate [S2, high].

## 16. Parameters and ranges
- resting cardiac output, adult | Q_rest | about 5 | L/min | [S1, high]
- maximal cardiac output relative to rest | Q_max_ratio | about 4 to 7 | dimensionless (multiple of rest) | [S1, moderate]

## 17. Computational realization
A `Throughput` measure computed by RT11 (monitor) from completion events in RT06 (event-sourced state store) over a declared window; RT04 (type and unit checker) enforces per-time units; RT08 (planner) compares throughput with capacity to locate the bottleneck. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Throughput is a candidate FunctionWithinTarget channel in P002 Compensated and P001 Viable where the profile names it (cardiac output). [authoring judgment]

## 19. Executable check
`throughput(events, window)` refuses a rate without a window or work unit, refuses a nominal capacity offered as throughput, and refuses a value exceeding declared capacity.

## 20. Falsifier
If measured throughput in a stable system exceeded the capacity of its slowest step, the capacity or count would be wrong.

## 21. Competency questions
- What rate of work is being completed, and how far below capacity?
- Which step limits throughput?

## 22. Axiom bindings
- A02 State-time binding: throughput is defined over an interval.
- A08 Health beyond output: preserved throughput does not show reserve or burden.
- A42 Measurement determinacy: unit, interval and method are required.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; cardiac output and its regulation (chapter and page to confirm).
- S2: Hopp WJ and Spearman ML, 2008, Factory Physics, 3rd edition, McGraw-Hill/Irwin (chapter/page to confirm).
- S3: Asplin BR et al., 2003, A conceptual model of emergency department crowding, Annals of Emergency Medicine 42(2):173 to 180.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition; shock chapter (chapter/page to confirm).

## 24. Known gaps and limitations
Throughput as a quality of a process and Flux BCSO:0853 overlap for continuous flows (cardiac output could be either); profiles should choose one. The 4 to 7 times range for maximal cardiac output depends on fitness, graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
