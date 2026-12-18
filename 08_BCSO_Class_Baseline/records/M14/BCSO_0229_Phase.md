---
id: BCSO:0229
label: Phase
module: M14
parent: Information content entity
constraints: A02, A56
predicates: none
links:
  - BCSOR:069 BCSO:0220 | starts at: a phase begins at a defined onset
  - BCSOR:069 BCSO:0221 | ends at: a phase ends at a defined offset
  - BCSOR:001 BCSO:0022 | part of: a phase is an interval or regime within a trajectory
---
# BCSO:0229 Phase

## 1. Identity
ID BCSO:0229, label Phase, module M14 Temporal Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "Defined interval or regime within a lifecycle, response, recovery, or progression."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a defined, named segment of a lifecycle or response. Parent Information content entity fits because phases are defined by criteria, though they often track real regime changes. [authoring judgment]

## 3. Scope and distinctions
An instance names the containing lifecycle or response, the phase label, its entry and exit criteria, and the onset and offset. Phase I and phase II of the haemodynamic response to haemorrhage are instances.
- Stage BCSO:0127: a severity grade of a condition (ATLS class, cancer stage); a phase is a segment of a time course whose dynamics differ. A stage can be assigned at one moment; a phase needs a time course.
- Regime shift BCSO:0287: the transition between regimes; phase is the interval on either side.
- Trajectory BCSO:0022: the full path; phases partition it.
- Transition BCSO:0023: a change of state, which can mark a phase boundary.

## 4. Necessary conditions
- A containing lifecycle, response, recovery or progression.
- Entry and exit criteria.
- A time interval (onset and offset, or open-ended).

## 5. Required attributes
- `container_ref`, `label`, `entry_criteria`, `exit_criteria`, `onset_ref`, `offset_ref`, `dominant_dynamics` (what changes between phases), `sequence_index`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- starts at (BCSOR:069) BCSO:0220 Onset: phase II begins when sympathetic outflow falls and heart rate slows.
- ends at (BCSOR:069) BCSO:0221 Offset: phase I ends at that point.
- part of (BCSOR:001) BCSO:0022 Trajectory: the phases partition the haemodynamic trajectory.

## 7. Domain profile bindings
Not warranted: phase labels are defined per lifecycle (shock response, trial phase, wound healing) and no neutral external code applies.

## 8. Physiological exemplar
In conscious mammals, progressive haemorrhage has two phases: phase I, sympathoexcitatory, with tachycardia and vasoconstriction holding arterial pressure; and phase II, beginning at roughly 30 percent blood loss, a sympathoinhibitory, often vagally mediated phase in which heart rate falls and arterial pressure collapses [S1, moderate]. The same transition explains post-haemorrhagic fainting with bradycardia [S2, moderate].

## 9. Failure and pathophysiology
The case-test lesson: in phase II, heart rate falls; reading that fall within phase I logic as relief misclassifies decompensation as recovery [S1, moderate]. Phase labels also fail when entry criteria are only narrative ("late shock") rather than observable. [authoring judgment]

## 10. Observables and measurement
Phase is inferred from the joint pattern of variables: in haemorrhage, the direction of heart rate relative to arterial pressure and sympathetic activity markers. No single variable identifies phase II. [S1, moderate] [authoring judgment]

## 11. Temporal behaviour
Phases occur in a sequence; some are reversible (phase II can revert with rapid volume restoration) and some are not; a regime boundary may show hysteresis. [authoring judgment]

## 12. Clinical reasoning use
Question: which regime of the response is the patient in, so which rules for interpreting the signs apply? Relative bradycardia in a bleeding patient is a phase II sign, not reassurance [S1, moderate]. The error from ignoring phase is applying one set of interpretation rules across a regime change.

## 13. Intervention and pharmacological evidence
Not warranted: interventions are chosen for the condition and its severity; the phase label informs interpretation, and no evidence targets the phase as such.

## 14. Non-biological realization
Software release lifecycle phases (canary, staged rollout, general availability), each with entry and exit criteria and different monitoring rules. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A partition of a time interval T into ordered sub-intervals {P_1, …, P_k}, with boundary times b_j = inf { t : entry_j(x(t)) }, and a phase-specific model M_j governing dynamics within P_j (a switched or piecewise system). [authoring judgment]

## 16. Parameters and ranges
- blood loss at which phase II typically begins | L_phaseII | about 30 | percent of blood volume | [S1, moderate]

## 17. Computational realization
A `Phase` segment {container_ref, label, entry and exit criteria, onset_ref, offset_ref, model_ref}. RT05 detects phase boundaries from joint variables and switches the interpretation rules used by P003 and P004; heart-rate direction is read relative to the current phase. Phase is UNKNOWN when the joint pattern is ambiguous. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Phase in its release source basis; phase selects which interpretation rules predicates use but is not an argument to any of them.

## 19. Executable check
`validate_phase(ph)` requires a container, observable entry and exit criteria, and an onset. It refuses overlapping phases in the same container, refuses a phase assigned from a single variable when the profile declares joint criteria, and refuses to interpret a falling heart rate as improvement when phase is UNKNOWN or phase II.

## 20. Falsifier
If, in haemorrhage recordings, heart rate did not fall at the onset of pressure collapse in a substantial share of subjects, the two-phase representation used here would be shown incomplete for that population.

## 21. Competency questions
- Which phase of the response is the patient in, and by what criteria?
- Has a phase boundary been crossed in the last interval?
- Which interpretation rules apply in this phase?

## 22. Axiom bindings
- A02 State-time binding: a phase is a time-indexed interval.
- A56 Regime awareness: dynamics in phase II are not those of phase I, and models must not assume continuity across the boundary.

## 23. Source register
- S1: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S2: Barcroft H, Edholm OG, McMichael J and Sharpey-Schafer EP, 1944, Posthaemorrhagic fainting: study by cardiac output and forearm flow, Lancet 1944 vol. 1, 489 to 491 (no DOI found); verified 2026-12-18.

## 24. Known gaps and limitations
The 30 percent figure comes largely from animal and volunteer studies; anaesthesia, beta-blockade and age alter phase II. There is no relation for "has phase" from a response to its phases; the record uses part of to Trajectory instead. Phase and Stage BCSO:0127 overlap in clinical usage.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
