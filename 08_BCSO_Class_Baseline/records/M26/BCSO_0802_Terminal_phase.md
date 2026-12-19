---
id: BCSO:0802
label: Terminal phase
module: M26
parent: BCSO:0229
constraints: A11, A12, A36, A38, A51
predicates: none
links:
  - BCSOR:109 BCSO:0090 | phase of: the terminal phase is the last phase of a progression toward cessation of viability
  - BCSOR:044 BCSO:0805 | precedes: the terminal phase precedes viability cessation
  - BCSOR:101 BCSO:0128 | derived from: entry rests on a prognosis that progression is irreversible under available interventions
  - BCSOR:032 BCSO:0104 | the judgment of irreversibility carries prognostic uncertainty, which must be stated
  - BCSOR:105 BCSO:0138 | triggers: recognition of the terminal phase triggers a shift to palliative intervention
  - BCSOR:105 BCSO:0415 | triggers: it triggers de-escalation of interventions that no longer serve the comfort goal
---
# BCSO:0802 Terminal phase

## 1. Identity
ID BCSO:0802, label Terminal phase, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0229 Phase. Tier 2.
Definition (RC-3.0 additions): "A phase in which progression toward cessation of viability is judged irreversible and care objectives shift from restoration to comfort and dignity."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An information content entity: a declared interval within a progression, defined by a judgment (irreversibility) and by a change of objective. Parent Phase fits; the class mixes a state of the patient (dying) with a decision (goals shift), see field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the progression, the time of recognition, the basis of the irreversibility judgment, who judged it, and the revised goals. Examples: the last days of life in advanced cancer; a trauma patient with unsurvivable injuries after futile resuscitation, where care turns to comfort; a system in its decommissioning phase.
- Viability cessation BCSO:0805: the transition at the end; the terminal phase is the interval before it.
- Decompensation BCSO:0074 and Deterioration BCSO:0155: may be reversible; the terminal phase is judged irreversible.
- Palliative intervention BCSO:0138: can be given at any stage; the terminal phase is when it becomes the main objective.
- Futility assessment BCSO:0490: judges one intervention; the terminal phase judges the trajectory.
- Intervention ceiling BCSO:0459: a limit set by preference or authority, possible without a terminal phase.

## 4. Necessary conditions
- A progression toward cessation of viability.
- A judgment, by a declared agent, that the progression is irreversible under available and acceptable interventions.
- A shift of care objective from restoration to comfort and dignity. Without the shift, an irreversible decline being treated for cure is not yet recorded as this phase.

## 5. Required attributes
- `system_ref`, `progression_ref`, `recognized_at` (A02), `recognized_by`, `basis` (prognosis, findings, futility assessment), `uncertainty`, `revised_goals_ref`, `review_interval`, `reversal_criteria` (signs of improvement that reopen the judgment).

## 6. Connections
- is_a BCSO:0229 Phase (RC-3.0 parent).
- phase of (BCSOR:109) BCSO:0090 Progression: the final phase of metastatic disease, or of irreversible haemorrhagic shock.
- precedes (BCSOR:044) BCSO:0805 Viability cessation: death.
- derived from (BCSOR:101) BCSO:0128 Prognosis: expected death within days.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: recognition of dying is uncertain and is reviewed.
- triggers (BCSOR:105) BCSO:0138 Palliative intervention: symptom control, anticipatory medicines.
- triggers (BCSOR:105) BCSO:0415 De-escalation: stopping non-beneficial monitoring and treatments.

## 7. Domain profile bindings
Not warranted: terminologies code end-of-life care plans and palliative procedures, but no clean single code denotes the judged terminal phase across care settings.

## 8. Physiological exemplar
NICE guidance on the last days of life asks clinicians to recognize that a person may be dying from changes such as signs of agitation, Cheyne-Stokes breathing, deteriorating consciousness, mottled skin and functional decline, while accepting that recognition is uncertain and that the person may stabilize or improve, so the judgment is reassessed at least daily [S2, high]. In the haemorrhage exemplar, a patient with unsurvivable injuries and refractory shock after maximal resuscitation enters a terminal phase when the team judges further restoration futile and turns to comfort and family presence. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning failures: late recognition, so burdensome interventions continue to the end; premature recognition, where a reversible cause (sepsis, hypercalcaemia, drug toxicity) is missed and care is withdrawn wrongly [S2, high]; and treating the judgment as final with no review. [authoring judgment]

## 10. Observables and measurement
Not directly measured; inferred from clinical signs, functional decline, prognostic tools and response to treatment; documented as a recognized phase with a review schedule [S2, high].

## 11. Temporal behaviour
Hours to weeks; NICE guidance addresses the last two to three days. The phase ends with viability cessation or, if the judgment proves wrong, with return to a restorative plan [S2, high].

## 12. Clinical reasoning use
Question: is this decline irreversible, and should the objective now be comfort and dignity? Ignoring the class optimizes physiological targets (MAP, lactate) in a patient for whom they no longer serve any goal, and misses symptom control [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
In the last days of life, guidance recommends individualized anticipatory prescribing for pain, breathlessness, nausea, anxiety and respiratory secretions, review of current medicines, and stopping those with no benefit [Evidence: guideline] [S2, high]. Palliative care aims to improve quality of life through prevention and relief of suffering [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
Sunset or decommissioning phase of a system where repair is futile and the goal becomes graceful shutdown: data export, user notification, dependency handover, and no further feature or repair work. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Terminal(s, t) holds when P(return to viability envelope by H | best acceptable intervention, state at t) < ε for a declared ε and horizon H, and the objective function switches from J_restore (distance to target state) to J_comfort (symptom burden, dignity, preference fulfilment). The judgment is re-evaluated at review interval Δ.

## 16. Parameters and ranges
Not warranted: entry into the terminal phase is a clinical judgment with context-specific signs, and no sourced class-level numeric threshold exists for it.

## 17. Computational realization
A `TerminalPhase` record attached to a progression, with recognizer, basis, uncertainty and review time. RT08 (planner) swaps the objective set and proposes de-escalation; RT09 (assurance kernel) requires authorized recognition and documented goals before restorative interventions are withdrawn (A36); RT11 (monitor) schedules review and flags signs of improvement. [authoring judgment]

## 18. Predicate roles
No predicate names Terminal phase. Its recognition changes the inputs of P007 ActionAdmissible (restorative actions lose their objective), and uncertainty about irreversibility, when the recognizing authority or evidence is absent, triggers P016 SafeAbstentionRequired for irreversible withdrawal [S3, high]. [authoring judgment]

## 19. Executable check
`validate_terminal_phase(x)` refuses one with no recognizing agent or basis, refuses one with no revised goals, and refuses one with no review schedule or reversal criteria.

## 20. Falsifier
If patients recognized as being in a terminal phase by the stated criteria recovered to their prior function at a rate comparable to similar patients not so recognized, the irreversibility judgment as specified would be unreliable.

## 21. Competency questions
- Has an authorized agent judged this progression irreversible, and on what basis?
- What are the revised goals, and which interventions no longer serve them?
- When is the judgment next reviewed, and what would reopen it?

## 22. Axiom bindings
- A11 Differential preservation: reversible causes of decline remain represented until excluded.
- A12 Uncertainty explicitness: the irreversibility judgment states its uncertainty.
- A36 Reversibility awareness: withdrawal of life-sustaining treatment cannot be undone, which raises evidence and authority thresholds.
- A38 Goal plurality: comfort, dignity and life extension conflict, and priorities are declared.
- A51 Decision objective explicitness: the shift of objective names who decided and why.

## 23. Source register
- S1: Sepúlveda C, Marlin A, Yoshida T and Ullrich A, 2002, Palliative care: the World Health Organization's global perspective, Journal of Pain and Symptom Management 24(2):91 to 96.
- S2: National Institute for Health and Care Excellence, 2015, Care of dying adults in the last days of life, NICE guideline NG31.
- S3: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P016.

## 24. Known gaps and limitations
Release finding: the definition fuses a state judgment (irreversible progression) with a decision (care objectives shift). The two can come apart: a patient may be dying while family or patient choose continued restorative care, or comfort goals may be chosen before irreversibility (intervention ceiling). Separating "terminal phase" (judged trajectory) from "comfort-focused care goal" would be cleaner. No relation links a phase to the care goal it implies (has objective BCSOR:088 is declared for decision processes); wished relation: "implies objective". The triggers links use the recognition event, not the phase itself, as trigger.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
