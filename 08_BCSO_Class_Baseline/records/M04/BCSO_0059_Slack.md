---
id: BCSO:0059
label: Slack
module: M04
parent: Quality
constraints: A06, A08
predicates: none
links:
  - BCSOR:018 BCSO:0049 | constrained by: slack is the uncommitted part of available capacity
  - BCSOR:025 BCSO:0044 | contributes to: slack lets the system absorb variability, which contributes to robustness
  - BCSOR:027 BCSO:0054 | moderated by: as utilization rises, slack shrinks
---
# BCSO:0059 Slack

## 1. Identity
ID BCSO:0059, label Slack, module M04 Resource, Capacity & Reserve, RC-3.0 parent Quality.
RC-3.0 definition: "Uncommitted capacity or timing margin that can absorb variability without immediate functional loss and without being mobilized by a control action."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality: unused margin, in capacity or in time. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
- Reserve capacity BCSO:0050: capability that must be mobilized within a horizon; slack absorbs variability passively, without a control action. Test: does using it require mobilization?
- Safety margin BCSO:0060: distance to an unsafe boundary; slack is about absorbing ordinary variability, margin about avoiding a hazardous state.
- Available capacity BCSO:0049: slack is the uncommitted part of it.
- Redundancy BCSO:0281: duplicated elements; slack can exist without duplication.

## 4. Necessary conditions
- A declared capacity or schedule.
- A portion not committed to current demand.
- Usable without a control action. If drawing on it requires mobilization, it is reserve capacity BCSO:0050, not slack.
- Variability it could absorb.

## 5. Required attributes
- `capacity_ref` or `schedule_ref`, `kind` (capacity or timing), `value` with unit, `variability_class`, `time`.

## 6. Connections
- is_a Quality (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0049 Available capacity: slack cannot exceed what is accessible and uncommitted.
- contributes to (BCSOR:025) BCSO:0044 Robustness: unextracted venous oxygen lets small falls in delivery pass without anaerobic metabolism.
- moderated by (BCSOR:027) BCSO:0054 Utilization: high extraction means little slack.

## 7. Domain profile bindings
Not warranted: Slack is a neutral quality with no clean external code; specific proxies such as venous saturation are coded in domain profiles.

## 8. Physiological exemplar
At rest about 75 percent of delivered oxygen returns unextracted in venous blood, so mixed venous saturation of about 65 to 75 percent is slack in oxygen supply that absorbs moment-to-moment variation in demand without any control action [S1, high]. The venous capacitance reservoir, about 64 percent of blood volume, similarly buffers small volume shifts such as posture change [S1, high].

## 9. Failure and pathophysiology
When slack is used up, ordinary variability (a coughing fit, a position change, a short bleed) causes immediate functional loss; in service systems, running near full utilization removes slack and makes crises frequent [S2, moderate]. [authoring judgment]

## 10. Observables and measurement
Central or mixed venous oxygen saturation (percent) as a proxy for oxygen slack; bed or staff headroom in services [S1, high] [S2, moderate].

## 11. Temporal behaviour
Slack is consumed within seconds to minutes by demand spikes and restored as soon as the spike passes, unlike reserve, which must be replenished. [authoring judgment]

## 12. Clinical reasoning use
"How much variability can this patient absorb without anything having to happen?" A patient with low venous saturation has no slack, so a transfer, a procedure or sedation can tip them. Ignoring slack misjudges risk of routine care. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: interventions do not target slack directly; they raise capacity or lower demand, and slack follows, so evidence is recorded on those classes.

## 14. Non-biological realization
Buffer time in a project schedule, or headroom in network bandwidth [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Slack s(t) = C_avail(t) − D(t) − committed(t) ≥ 0 for capacity, or s = deadline − earliest finish for timing; robustness to variability σ requires s ≥ k·σ for a declared k.

## 16. Parameters and ranges
- mixed venous oxygen saturation at rest | SvO2 | about 65 to 75 | percent | [S1, high]
- bed occupancy above which slack is too small to absorb emergency variation | ρ_bed | about 0.85 | dimensionless | [S2, moderate]

## 17. Computational realization
A derived value computed by RT05 (semantic validator) from available capacity, demand and commitments; RT11 (monitor) flags slack below a profile threshold; RT08 (planner) refuses to schedule a discretionary procedure that would consume all slack. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate reads Slack; it is not named in any source basis and enters assessment only through reserve and robustness.

## 19. Executable check
`slack(capacity, demand, commitments)` refuses a negative slack (that is a deficit and belongs in BCSO:0057), a value with no variability class, a value larger than available capacity, and a margin that can be drawn on only by a declared control action, which is reserve and belongs in BCSO:0050.

## 20. Falsifier
If systems with more measured slack fail as often under the declared variability class as systems with less, the slack measure is not capturing absorbable margin.

## 21. Competency questions
- How much routine variability can this patient absorb without compensation?
- Is there enough slack to tolerate transport or sedation?

## 22. Axiom bindings
- A06 Reserve contextuality: slack, like reserve, is defined against a variability class and a capacity.
- A08 Health beyond output: low slack at normal output is material to health claims.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, oxygen transport and venous system chapters (chapter/page not verified); verified 2026-12-18.
- S2: Bagust A, Place M and Posnett JW, 1999, Dynamics of bed use in accommodating emergency admissions: stochastic simulation model, BMJ 319(7203).

## 24. Known gaps and limitations
RC-3.0 C066 put the passive/mobilized line in the definition: slack absorbs variability without being mobilized by a control action, which is what separates it from reserve capacity BCSO:0050, so the record no longer draws that line on its own. Venous saturation is a global proxy that can be high despite regional deficit.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
