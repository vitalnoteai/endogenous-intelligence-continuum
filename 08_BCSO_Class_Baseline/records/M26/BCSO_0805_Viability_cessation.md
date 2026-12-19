---
id: BCSO:0805
label: Viability cessation
module: M26
parent: BCSO:0023
constraints: A02, A12, A36, A56
predicates: none
links:
  - BCSOR:107 BCSO:0020 | the system irreversibly violates its viability envelope
  - BCSOR:044 BCSO:0074 | follows: in haemorrhagic shock, viability cessation follows decompensation when compensation fails
  - BCSOR:044 BCSO:0802 | follows: when a terminal phase is recognized, cessation ends it (sudden death has no terminal phase)
  - BCSOR:117 BCSO:0424 | has quality: irreversibility under available interventions is part of the class
  - BCSOR:102 BCSO:0098 | indicated by: confirmed by findings that meet declared criteria (circulatory or neurological)
  - BCSOR:024 BCSO:0287 | it causes a regime shift from which the system cannot return
---
# BCSO:0805 Viability cessation

## 1. Identity
ID BCSO:0805, label Viability cessation, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0023 Transition. Tier 2.
Definition (RC-3.0 additions): "A transition in which a system irreversibly leaves its viability envelope and can no longer realize its defining functions."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process (a transition) with an irreversible endpoint; in medicine, death. Parent Transition fits. Irreversibility is relative to available interventions, so the class is defined against a declared intervention set and time (see field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the time of cessation (or the time of confirmation), the criteria used, the cause, and the intervention set against which irreversibility was judged. Examples: death confirmed by circulatory criteria after exsanguination; death by neurological criteria; irrecoverable termination of a software system whose state is lost.
- Decompensation BCSO:0074: loss of viability or function that may be reversible with treatment. Test: is return possible under available interventions?
- Regime shift BCSO:0287: may be to another viable regime; cessation leaves viability altogether.
- Terminal phase BCSO:0802: the interval before; cessation is the end transition.
- Cardiac arrest: a cessation of circulation that may be reversed by resuscitation; it becomes viability cessation only once irreversible.
- Safe state BCSO:0299 and a pause or recoverable outage: preserve the ability to resume.

## 4. Necessary conditions
- The system was viable before the transition.
- It leaves the viability envelope.
- Return is not possible under the declared intervention set. Without irreversibility it is decompensation or arrest.

## 5. Required attributes
- `system_ref`, `time_of_cessation` or `time_confirmed` (A02), `criteria_used` (circulatory, neurological, domain-specific), `confirming_agent`, `cause_ref`, `intervention_set` (what was available or attempted), `observation_period`.

## 6. Connections
- is_a BCSO:0023 Transition (RC-3.0 parent).
- violates (BCSOR:107) BCSO:0020 Viability envelope: oxygen delivery falls below what tissues need, irreversibly.
- follows (BCSOR:044) BCSO:0074 Decompensation: haemorrhagic shock progressing beyond compensation.
- follows (BCSOR:044) BCSO:0802 Terminal phase: death at the end of recognized dying.
- has quality (BCSOR:117) BCSO:0424 Reversibility: value irreversible.
- indicated by (BCSOR:102) BCSO:0098 Finding: absent circulation for the observation period, or tests meeting brain death criteria.
- causes (BCSOR:024) BCSO:0287 Regime shift: an absorbing state.

## 7. Domain profile bindings
SNOMED CT clinical profile: 419620001 Death (event) is a candidate match for the biological case; code recalled, not checked, to confirm against the current release [authoring judgment].

## 8. Physiological exemplar
Haemorrhage is a leading cause of trauma death, responsible for about 30 to 40% of trauma mortality, and many of these deaths occur before hospital arrival [S3, moderate]. In the exemplar, uncontrolled bleeding passes through compensation and decompensation; when oxygen delivery stays below demand, cardiac arrest follows, and viability cessation is confirmed when circulation is absent and resuscitation is not continued. UK practice confirms death after cardiorespiratory arrest by at least five minutes of observed absence of circulation and respiration [S2, high].

## 9. Failure and pathophysiology
Reasoning failures: declaring cessation while reversal is still possible (hypothermia, drug intoxication, reversible arrest) [S1, high]; treating a pause or arrest as cessation; and, in the opposite direction, continuing restorative interventions after cessation. Heart rate falling during late haemorrhage is not recovery; it can precede arrest [authoring judgment].

## 10. Observables and measurement
Circulatory criteria: absent central pulse, heart sounds and respiration for a defined observation period [S2, high]; neurological criteria: coma, absent brainstem reflexes and apnoea test after excluding confounders [S1, high]. In software systems: unrecoverable state loss confirmed by failed restore from all backups. [authoring judgment]

## 11. Temporal behaviour
A transition at a point or short interval, confirmed after an observation period; the time recorded may be the time of confirmation rather than of the transition [S2, high].

## 12. Clinical reasoning use
Question: has this system irreversibly left viability, or can it still be returned? Ignoring the class blurs arrest with death, risking either premature cessation of resuscitation or futile continuation [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Death by neurological criteria requires exclusion of confounders such as sedative drugs, hypothermia and metabolic derangement before testing [Evidence: expert consensus] [S1, high]. Confirmation of death after cardiorespiratory arrest requires a minimum observation period of five minutes [Evidence: guideline] [S2, high].

## 14. Non-biological realization
Irrecoverable system termination, distinct from a pause or a recoverable outage: a database whose storage and all backups are lost, or a model whose weights are deleted with no copy. Mapping kind: functional; TM0. What counts as irreversible depends on the available recovery means, as in medicine. [authoring judgment]

## 15. Mathematical representation
With state x(t), viability envelope V and admissible interventions U: cessation at t* when x(t*) ∉ V and the reachable set from x(t*) under U contains no point of V for any t > t* (x is in an absorbing set outside V). Viability kernel: cessation occurs when x leaves Viab(V, U) and then V.

## 16. Parameters and ranges
- minimum observation period to confirm death after cardiorespiratory arrest (UK code) | t_obs_death_UK | 5 | min | [S2, high]
- share of trauma deaths attributed to haemorrhage | f_haem_trauma_death | about 30 to 40 | percent | [S3, moderate]

## 17. Computational realization
A `ViabilityCessation` terminal event that closes the system's lifecycle. RT06 (event-sourced state store) records it with criteria, confirmer and time and blocks further state transitions except post-mortem records; RT09 (assurance kernel) refuses recording cessation without authorized confirmation and criteria; RT05 (semantic validator) refuses it while a reversal attempt is recorded as ongoing. [authoring judgment]

## 18. Predicate roles
No predicate names Viability cessation. It makes P001 Viable permanently false for the system and is the irreversible extreme of P004 Decompensated; the record must distinguish it from P004's reversible cases [S4, high]. [authoring judgment]

## 19. Executable check
`validate_viability_cessation(x)` refuses an instance with no criteria or confirming agent, refuses one during an ongoing resuscitation or recovery attempt, and refuses one where a recorded reversible confounder (hypothermia, sedative drugs) has not been excluded.

## 20. Falsifier
If systems recorded as having undergone viability cessation by the stated criteria returned to viability under the declared intervention set, the irreversibility criterion would be wrong.

## 21. Competency questions
- Has this system irreversibly left its viability envelope, by which criteria and confirmed by whom?
- Against which intervention set was irreversibility judged?
- Were reversible confounders excluded?

## 22. Axiom bindings
- A02 State-time binding: the transition carries a time of cessation or confirmation.
- A12 Uncertainty explicitness: unconfirmed cessation is not recorded as confirmed.
- A36 Reversibility awareness: declaring cessation is itself irreversible in consequence, which sets high evidence and authority thresholds.
- A56 Regime awareness: the absorbing state is a regime boundary that local reversible dynamics cannot cross back.

## 23. Source register
- S1: Greer DM et al., 2020, Determination of brain death/death by neurologic criteria: the World Brain Death Project, JAMA 324(11):1078 to 1097.
- S2: Academy of Medical Royal Colleges, 2008, A Code of Practice for the Diagnosis and Confirmation of Death, London.
- S3: Kauvar DS, Lefering R and Wade CE, 2006, Impact of hemorrhage on trauma outcome: an overview of epidemiology, clinical presentations, and therapeutic considerations, Journal of Trauma 60(6 Suppl):S3 to S11.
- S4: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P001, P004.

## 24. Known gaps and limitations
Release finding: "irreversibly" is not absolute; it depends on available interventions (ECMO, hypothermia protocols) and on decisions not to attempt them. The definition should say "irreversibly under a declared intervention set". The class sits in M26 (population) though it is an individual-level transition; M24 or M06 would be a closer home. The field 7 SNOMED CT code is recalled and unchecked; it must be confirmed against a current release before use. Causes Regime shift (BCSOR:024) is used because no relation says "enters absorbing state"; wished relation: "ends lifecycle of". No predicate names cessation explicitly; P001 negation does not separate death from a recoverable loss of viability.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
