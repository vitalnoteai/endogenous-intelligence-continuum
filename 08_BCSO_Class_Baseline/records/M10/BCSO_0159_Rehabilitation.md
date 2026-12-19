---
id: BCSO:0159
label: Rehabilitation
module: M10
parent: BCSO:0133
constraints: A16, A22, A38
predicates: none
links:
  - BCSOR:001 BCSO:0157 | part of: rehabilitation is the structured part of a wider recovery process
  - BCSOR:039 BCSO:0025 | targets: rehabilitation targets functional performance and participation
  - BCSOR:008 BCSO:0192 | has target: each rehabilitation programme is directed at declared care goals
  - BCSOR:026 BCSO:0064 | mediated by: functional gains come through training-induced adaptation
  - BCSOR:054 BCSO:0172 | performed by: rehabilitation is delivered by a team of agents with the patient
---
# BCSO:0159 Rehabilitation

## 1. Identity
ID BCSO:0159, label Rehabilitation, module M10 Response, Recovery & Prevention, RC-3.0 parent Intervention (BCSO:0133).
RC-3.0 definition: "Structured process intended to restore function, capacity, adaptation, or participation after dysfunction or injury."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A planned process with goals, delivered by agents. Parent Intervention BCSO:0133 fits: it is a deliberate action intended to change function, capacity, adaptation or participation, and it has the targets, rationale and dose that an intervention carries. [authoring judgment]

## 3. Scope and distinctions
An instance is a structured programme after dysfunction or injury, aimed at function, capacity, adaptation or participation: after haemorrhagic shock with a prolonged ICU stay, a programme of early mobilization, progressive strength training and occupational therapy toward walking independently and returning to work.
- Recovery process BCSO:0157: any restoration, spontaneous or not. Rehabilitation is structured and intentional. Test: is there a plan with goals and sessions?
- Reconditioning BCSO:0160: restores reserve or capacity after inactivity; a component of many rehabilitation programmes but not about participation.
- Supportive intervention BCSO:0136: holds function while the cause is treated; rehabilitation rebuilds it.
- Adaptation BCSO:0064: the biological change that rehabilitation uses.

## 4. Necessary conditions
- A preceding dysfunction or injury.
- A structure: goals, planned activities, intensity, schedule.
- An intention to restore function, capacity, adaptation or participation.

## 5. Required attributes
- `condition_ref`, `goals[]` (each with measure and target), `components[]` (exercise, task training, education, equipment), `dose` (frequency, intensity, duration), `team[]`, `start` (A02), `review_points`, `participation_targets`.

## 6. Connections
- is_a Intervention BCSO:0133 (M09): a deliberate action intended to change state, function or trajectory, so the intervention constraints A16 to A19 are inherited rather than restated here.
- part of (BCSOR:001) BCSO:0157 Recovery process.
- targets (BCSOR:039) BCSO:0025 Functional performance: walking distance, activities of daily living.
- has target (BCSOR:008) BCSO:0192 Care goal: "walk 100 m unaided by discharge".
- mediated by (BCSOR:026) BCSO:0064 Adaptation: muscle hypertrophy, neural adaptation, cardiovascular training effects.
- performed by (BCSOR:054) BCSO:0172 Agent: physiotherapists, occupational therapists, the patient.

## 7. Domain profile bindings
In a rehabilitation profile, functioning and participation outcomes can be coded with the WHO International Classification of Functioning, Disability and Health (ICF) [S1, moderate]. The binding belongs to that profile. [authoring judgment]

## 8. Physiological exemplar
Survivors of critical illness, including haemorrhagic shock, often have new or worse physical, cognitive or mental-health impairment after discharge (post-intensive care syndrome) [S2, high]. In mechanically ventilated adults, early physical and occupational therapy during sedation interruption increased the proportion returning to independent functional status at hospital discharge, 59 percent against 35 percent in one trial [S3, moderate].

## 9. Failure and pathophysiology
Rehabilitation fails when the dose is too low, when the underlying condition limits adaptation (ongoing inflammation, malnutrition), when goals do not match the person's participation needs, or when a residual deficit is structural and cannot be trained away [S2, high] [authoring judgment]. The reasoning failure is measuring only impairment (strength) and not participation, which the definition includes.

## 10. Observables and measurement
Function and participation measures: six-minute walk distance (m), grip strength (kg), Barthel index or functional independence measures (points), return to work or prior activities [S2, high] [S3, moderate].

## 11. Temporal behaviour
Weeks to months, in phases: in-ICU mobilization, ward rehabilitation, post-discharge outpatient or community programmes [S2, high]. Gains often plateau; the plateau defines residual deficit.

## 12. Clinical reasoning use
Question: what structured work will restore what this person needs to do, and how will we know it is working? Ignoring rehabilitation leaves survival as the only endpoint and leaves post-ICU disability unaddressed [S2, high].

## 13. Intervention and pharmacological evidence
Early physical and occupational therapy in mechanically ventilated adults improved functional independence at hospital discharge in a randomized trial [Evidence: RCT] [S3, moderate]. Structured follow-up and rehabilitation for post-intensive care syndrome is recommended by stakeholder consensus [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
After a major outage, a structured programme to restore a team's operational capability: runbook rewriting, drills and staged return of on-call duties, with goals and review points [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
A goal-directed process: for goals g_i with measures y_i and targets y_i*, progress p_i(t) = (y_i(t) − y_i(t_0)) / (y_i* − y_i(t_0)); dose D(t) = Σ sessions × intensity × duration. Rehabilitation is effective on an interval if p_i rises with D beyond what spontaneous recovery predicts. [authoring judgment]

## 16. Parameters and ranges
- functional independence at hospital discharge, early therapy against control, one trial | P_indep | 59 against 35 | percent | [S3, moderate]

## 17. Computational realization
A `RehabilitationPlan` with goals, dose and review points. RT08 (planner) builds it from care goals; RT11 (monitor) tracks goal progress at review points and opens a reassessment obligation when progress stalls; RT05 (semantic validator) refuses a plan with goals that have no measure [S4, high]. [authoring judgment]

## 18. Predicate roles
No release predicate names Rehabilitation in its source basis. Its goal measures feed P009 Recovered through RecoveryCriteriaMet and ResidualDeficitAcceptable when the profile includes functional criteria [S5, high]. [authoring judgment]

## 19. Executable check
`rehabilitation_plan(goals, dose, schedule)` refuses a plan with no preceding dysfunction or injury, a goal without a measure and target, or no review point.

## 20. Falsifier
If people receiving structured rehabilitation under a declared plan regained function and participation no faster or further than comparable people without it, the structured process adds nothing beyond spontaneous recovery in that setting.

## 21. Competency questions
- Which function, capacity or participation goals does the programme target, and with what dose?
- Is progress on each goal on track at the review point?
- Has progress plateaued, leaving a residual deficit?

## 22. Axiom bindings
- A16 Intervention rationale: inherited with the parent Intervention; the programme references targets, rationale, expected response and monitoring.
- A22 Recovery persistence: functional goals are judged over a declared horizon.
- A38 Goal plurality: function, participation and patient preference can conflict, and priorities are declared.

## 23. Source register
- S1: World Health Organization, 2001, International Classification of Functioning, Disability and Health (ICF), Geneva.
- S2: Needham DM et al., 2012, Improving long-term outcomes after discharge from intensive care unit: report from a stakeholders' conference, Critical Care Medicine 40(2):502 to 509.
- S3: Schweickert WD et al., 2009, Early physical and occupational therapy in mechanically ventilated, critically ill patients: a randomised controlled trial, Lancet 373(9678):1874 to 1882.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P009.

## 24. Known gaps and limitations
RC-3.0 C024 reparented Rehabilitation from Process to Intervention (BCSO:0133), so the intervention constraints A16 to A19 are inherited and the record no longer has to bind A16 by hand; A17 to A19 (preconditions, contraindication precedence, sequence semantics) now apply to rehabilitation plans and are left to the parent rather than restated here. The trial figures come from one population and should not be generalized to all trauma survivors.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
