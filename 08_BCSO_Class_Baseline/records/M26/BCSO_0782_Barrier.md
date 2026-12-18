---
id: BCSO:0782
label: Barrier
module: M26
parent: BCSO:0783
constraints: A07, A37, A45, A53
predicates: none
links:
  - BCSOR:111 BCSO:0789 | inhibits: a barrier impedes an agent's involvement in roles and situations
  - BCSOR:025 BCSO:0776 | a barrier contributes to participation restriction, with or without any impairment
  - BCSOR:025 BCSO:0774 | a barrier contributes to activity limitation as assessed by the performance qualifier in the current environment
  - BCSOR:025 BCSO:0785 | a barrier contributes to disability, which the ICF defines as arising from condition and context together
  - BCSOR:080 BCSO:0243 | the extent of a barrier is graded on the ICF environmental qualifier scale (0 no barrier to 4 complete barrier)
---
# BCSO:0782 Barrier

## 1. Identity
ID BCSO:0782, label Barrier, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0783 Contextual factor. Tier 2.
Definition (RC-3.0 additions): "A contextual factor whose presence or absence limits functioning and creates or worsens disability."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A contextual factor considered in its negative direction of effect on a named function. Parent Contextual factor fits. The definition follows the ICF, which defines barriers as factors in a person's environment that, through their absence or presence, limit functioning and create disability [S1, high]. The absence clause matters: a missing ramp or a missing service is a barrier. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the factor, the function limited and the extent. Examples: stairs with no lift for a lower-limb amputee; no public transport to the rehabilitation centre; an employer refusing modified duties; the absence of a personal assistant [S1, high] [S2, high].
- Facilitator BCSO:0786: the opposite direction. Test: whether removing the factor (or supplying the missing one) improves or worsens performance of the named function.
- Impairment BCSO:0775: a deviation in the agent's own body structure or function. Test: a barrier lies in the context; changing the context, not the agent, removes it.
- Participation restriction BCSO:0776 and Activity limitation BCSO:0774: the resulting problems. Test: the barrier is the cause in context, the restriction is the problem the agent experiences.
- Hazard BCSO:0288: a source of harm. Test: a barrier limits function without necessarily harming; a hazard can harm without limiting function.
- Bottleneck BCSO:0058: a capacity constraint inside a process. Test: a barrier is external to the agent's health condition and is judged against the agent's functioning.

## 4. Necessary conditions
- A contextual factor, present or absent.
- A named function whose performance it limits.
- Limitation relative to the performance with the factor removed or supplied. Remove the comparison and "barrier" cannot be asserted.

## 5. Required attributes
- `agent_ref`, `factor_ref` (ICF e code), `presence` (present or absent), `function_ref`, `extent_qualifier` (ICF .0 to .4), `modifiable` (yes, no, unknown), `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0783 Contextual factor (RC-3.0 parent).
- inhibits (BCSOR:111) BCSO:0789 Participation: inaccessible transport prevents return to work.
- contributes to (BCSOR:025) BCSO:0776 Participation restriction: the restriction the person experiences.
- contributes to (BCSOR:025) BCSO:0774 Activity limitation: through the performance qualifier, in the current environment.
- contributes to (BCSOR:025) BCSO:0785 Disability: disability is condition plus context.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: the ICF qualifier .0 to .4.
- Incoming: Accommodation BCSO:0780 targets it for removal.

## 7. Domain profile bindings
ICF profile: environmental factor e codes with the barrier qualifier written after a point (for example e150.3, a severe barrier in the design of public buildings) are a clean match [S1, high].

## 8. Physiological exemplar
A patient discharged after haemorrhagic shock and below-knee amputation, with a prosthesis not yet fitted, lives on a third floor with no lift: the stairs are a barrier (e155, design of private buildings) that keeps him from outpatient rehabilitation, so a recoverable activity limitation persists [S1, high]. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning failures: reading a barrier-driven limitation as a fixed consequence of the impairment; overlooking absent factors because nothing is visibly in the way; and treating attitudes or policies as outside clinical concern. Environmental barriers are a major reason that people with the same health condition differ in participation [S2, high]. [authoring judgment]

## 10. Observables and measurement
ICF barrier qualifier per e code, from clinician assessment or self-report; difference between capacity and performance on the affected activity [S1, high].

## 11. Temporal behaviour
Physical barriers persist until removed; attitudinal and policy barriers change slowly; a barrier can appear when circumstances change (a move, loss of a carer). [authoring judgment]

## 12. Clinical reasoning use
Question: is the patient's loss of function due to the condition or to something in the way? Ignoring barriers escalates treatment of an impairment that has already reached its best level, while a modifiable barrier is left in place [S2, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Barrier removal (accessible buildings and transport, provision of services, policy change) is recommended to improve participation of people with disabilities [Evidence: expert consensus] [S2, high]. The UN CRPD requires States Parties to identify and eliminate obstacles and barriers to accessibility (Article 9) [Evidence: guideline] [S3, high].

## 14. Non-biological realization
A missing API, an inaccessible interface, a restrictive permission or a noisy channel that blocks an otherwise capable agent; supplying the API removes the limitation without changing the model. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Barrier b for agent a and function f in environment E: p(a, f, E) < p(a, f, E') where E' differs from E only in b (b removed if present, supplied if absent). Extent e_b = (p(a, f, E') − p(a, f, E)) / p(a, f, E'), mapped to the ICF qualifier bands [S1, high].

## 16. Parameters and ranges
- ICF barrier qualifier range | q_bar | 0 to 4 | ordinal points | [S1, high]
- ICF qualifier 4 complete barrier band | q_bar4 | 96 to 100 | percent | [S1, high]
- ICF qualifier 3 severe barrier band | q_bar3 | 50 to 95 | percent | [S1, high]

## 17. Computational realization
A `Barrier` record attached to an agent and function. RT05 (semantic validator) refuses a barrier with no function or no comparison environment; RT08 (planner) lists modifiable barriers as targets for accommodation; RT11 (monitor) tracks whether removing a barrier changes performance. [authoring judgment]

## 18. Predicate roles
No predicate names Barrier. An unresolved, modifiable barrier makes ResidualDeficitAcceptable in P009 Recovered harder to assert, because the deficit is not yet at its best achievable level [S4, high]. [authoring judgment]

## 19. Executable check
`validate_barrier(b)` refuses a barrier with no named function, refuses one recorded as a component of the agent (that is an impairment), refuses a qualifier outside 0 to 4, and refuses asserting a barrier for one function as a barrier for all functions.

## 20. Falsifier
If removing factors coded as barriers produced no change in performance of the named function, the barrier coding would be wrong.

## 21. Competency questions
- What in the environment is limiting this function, and how severely?
- Is the barrier a present feature or a missing support?
- Which barriers are modifiable, and by whom?

## 22. Axiom bindings
- A07 Compensation distinction: removing a barrier improves performance without curing the impairment.
- A37 Multi-scale consistency: a societal barrier (a policy) affects an individual only through a declared path.
- A45 Reference contextuality: the comparison environment is declared.
- A53 Scale binding: the barrier's scale (home, community, society) is stated.

## 23. Source register
- S1: World Health Organization, 2001, International Classification of Functioning, Disability and Health (ICF), Geneva: WHO; environmental factors, definitions of barriers and facilitators, qualifiers (page to confirm).
- S2: World Health Organization and World Bank, 2011, World Report on Disability, Geneva: WHO.
- S3: United Nations, 2006, Convention on the Rights of Persons with Disabilities, Article 9 Accessibility.
- S4: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P009.

## 24. Known gaps and limitations
The ICF restricts barriers to environmental factors; the release parent Contextual factor also covers personal factors, so the class admits personal barriers the ICF does not code. BCSOR:080 has scale is declared for measurement records or variables; it is used here for the barrier's qualifier. No relation says "removed by"; Accommodation BCSO:0780 links in with targets. Wished relation: "limits / limited by" between a contextual factor and the function it limits (BCSOR:111 inhibits covers processes and capacities, not functioning in general).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
