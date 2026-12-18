---
id: BCSO:0720
label: Reconsolidation
module: M23
parent: BCSO:0683
constraints: A02, A35, A53
predicates: none
links:
  - BCSOR:044 BCSO:0707 | follows: reconsolidation begins after a retrieval that destabilizes the trace
  - BCSOR:003 BCSO:0673 | reconsolidation participates in the life of a memory trace by returning it to a labile state and restabilizing it
  - BCSOR:109 BCSO:0229 | has phase: a reconsolidation episode has a labile phase and a restabilization phase, and the window between them is when modification is possible
  - BCSOR:111 BCSO:0690 | inhibits: updating the original trace is an alternative to, and competes with, learning a new inhibitory trace by extinction
  - BCSOR:115 BCSO:0133 | gated by: the reconsolidation window gates whether an intervention aimed at the trace can act at all
  - BCSOR:064 BCSO:0831 | maps to: editing a retrieved record and writing it back corresponds to updating a deployed model rather than retraining it (heuristic)
---
# BCSO:0720 Reconsolidation

## 1. Identity
ID BCSO:0720, label Reconsolidation, module M23 Cognition & Learning, parent BCSO:0683 Consolidation (RC-3.0 draft addition, Tier 3).
Definition: "A process in which a retrieved memory trace becomes transiently labile and is restabilized, allowing modification, strengthening or weakening."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, a subclass of Consolidation, distinguished by acting on an already consolidated trace after its retrieval. Parent Consolidation BCSO:0683 fits: both are stabilization processes, and this one is re-entered. [authoring judgment]

## 3. Scope and distinctions
An instance requires a previously consolidated trace, a reactivation that destabilizes it, a window in which disruption or modification is effective, and restabilization: protein-synthesis blockade in the amygdala after reactivation of a conditioned fear memory abolishing the subsequent response; propranolol given after script-driven recall of a traumatic memory reducing later reactivity; adding new information during recall that changes what is later recalled.
- Consolidation BCSO:0683 (parent): first stabilization after encoding; reconsolidation needs a prior consolidation and a retrieval.
- Retrieval BCSO:0707: the reactivation that opens the window; reconsolidation is what follows it.
- Extinction BCSO:0690: new learning that inhibits expression while leaving the original trace intact; the two are distinguished by spontaneous recovery and reinstatement, which follow extinction and not successful reconsolidation disruption.
- Memory trace BCSO:0673: the object acted on.
- Forgetting BCSO:0691: loss without the retrieval-dependent window.
- Metaplasticity BCSO:0698: a change in the capacity for plasticity, not a re-stabilization episode.

## 4. Necessary conditions
- A consolidated trace: disruption must be ineffective without reactivation, which is the control that defines the phenomenon.
- A retrieval that destabilizes: not every retrieval does, and boundary conditions (trace age, strength, duration of reactivation, prediction error during recall) determine whether it does.
- A time-limited window in which the trace can be modified.
- Restabilization afterwards, with the trace in its modified form. Remove restabilization and the episode is destruction, not reconsolidation.

## 5. Required attributes
- `trace_ref` with `age` and `strength`, `reactivation_event` with duration and content, `prediction_error_present` (boundary condition).
- `window_open` and `window_close` times, `modifying_agent_or_information` with timing relative to reactivation (A02).
- `outcome_measure` at test, with delay; `reinstatement_test` and `spontaneous_recovery_test` to separate from extinction.
- `version` of the protocol used, since results depend heavily on it (A35).

## 6. Connections
- is_a BCSO:0683 Consolidation (parent).
- follows (BCSOR:044) BCSO:0707 Retrieval: reconsolidation starts after a destabilizing retrieval.
- participates in (BCSOR:003) BCSO:0673 Memory trace: it is an episode in the life of the trace.
- has phase (BCSOR:109) BCSO:0229 Phase: a labile phase then a restabilization phase.
- inhibits (BCSOR:111) BCSO:0690 Extinction: updating the original trace competes with building a new inhibitory one.
- gated by (BCSOR:115) BCSO:0133 Intervention: the window gates whether an intervention on the trace can act.
- maps to (BCSOR:064) BCSO:0831 Model updating: editing a retrieved record rather than retraining from scratch.

## 7. Domain profile bindings
Not warranted: reconsolidation is a mechanism studied experimentally and no clinical terminology codes it; the therapies built on it are coded as their procedures and drugs instead.

## 8. Physiological exemplar
In rats, infusion of the protein synthesis inhibitor anisomycin into the lateral and basal amygdala after reactivation of a consolidated conditioned fear memory abolished the fear response at later test, while the same infusion without reactivation had no effect: consolidated memories return to a protein-synthesis-dependent labile state when retrieved [S1, high]. In humans, a single dose of propranolol given before reactivation of a conditioned fear memory eliminated the startle fear response at test 24 hours later and prevented the return of fear, while leaving declarative knowledge of the contingency intact [S2, high]. Reconsolidation is not universal: trace age, strength, duration of reactivation and the presence of prediction error during recall all determine whether the window opens, and these boundary conditions are why replication is uneven [S3, high].

## 9. Failure and pathophysiology
The clinically relevant failure is the persistence of a strong maladaptive trace, as in post-traumatic stress disorder, where the memory is both intrusive and resistant to extinction-based treatment [S4, moderate]. The experimental failure is a non-opened window: if the reactivation does not destabilize the trace, an agent given in the supposed window does nothing, which is indistinguishable at the level of a negative result from the mechanism not existing [S3, high]. A third failure is misattribution: a reduction in responding after a reactivation-plus-agent protocol can be extinction rather than reconsolidation disruption, and only spontaneous recovery and reinstatement tests separate them [S3, high].

## 10. Observables and measurement
The response at a delayed test after reactivation, compared against a no-reactivation control, is the core measurement; the control is what makes the claim interpretable [S1, high]. Separating reconsolidation from extinction requires tests for spontaneous recovery (return of responding with time), reinstatement (return after an unsignalled stressor) and renewal (return in a different context) [S3, high]. Human studies use fear-potentiated startle, skin conductance and symptom scales; a symptom-score change is an observation of expression, not of the trace [S2, high] [authoring judgment].

## 11. Temporal behaviour
The window opens with reactivation and closes within hours: protein-synthesis-dependent restabilization in the animal work is complete within about 6 hours, and interventions given outside that window are ineffective [S1, high] [S3, high]. Effects are measured at 24 hours or later, because an immediate test can be contaminated by the agent's own action [S2, high]. Clinically, propranolol-assisted treatment is given in repeated weekly sessions, each with its own reactivation and window [S4, moderate].

## 12. Clinical reasoning use
Question: can an established memory be changed, and if so, only within a window that must be deliberately opened? The class turns memory from a fixed record into something with an editable state, which has two consequences for reasoning. First, therapeutic: it supplies a mechanism and a timing constraint for memory-updating treatments. Second, epistemic: it means a recalled account can be altered by what happens during recall, so repeated interviewing is not a neutral act and a later account is not independent evidence of the earlier one [S5, moderate] [authoring judgment]. The second point is the one that matters most in clinical documentation and in any audit built on recall.

## 13. Intervention and pharmacological evidence
- In a randomized controlled trial, propranolol given before brief memory reactivation in six weekly sessions reduced post-traumatic stress symptoms compared with placebo plus reactivation [Evidence: RCT] [S4, moderate].
- In healthy volunteers, propranolol before reactivation eliminated the fear-potentiated startle response and prevented the return of fear, which is the human mechanistic demonstration [Evidence: RCT] [S2, high].
- Guidelines for post-traumatic stress disorder recommend trauma-focused psychological therapies as first-line treatment and do not recommend propranolol-assisted reconsolidation blockade as standard care; the evidence base is small and heterogeneous [Evidence: guideline] [S6, high].
- The mechanism requires that the agent be present in the window after a destabilizing reactivation, and depends on boundary conditions that are not reliably met in clinical settings [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
Editing a retrieved record and writing it back: a stored item is read, modified and persisted under the same identifier, so afterwards there is one record in a changed state rather than two versions, unless the store keeps history; model editing at retrieval time is the learned-system version [authoring judgment]. Mapping kind: functional; TM0. The mapping carries the read-modify-write structure and the window (the item is inconsistent until written back), and it also carries the audit problem: without version history, the previous state is unrecoverable, which is exactly the epistemic hazard of the biological process (A26).

## 15. Mathematical representation
Let S be trace strength and L a labile-fraction state. Retrieval sets L(t_0) = λ(age, strength, prediction_error), λ in [0, 1]; during the window the trace is modifiable with dS/dt = −k_disrupt·L·[A](t) + k_update·I(t), where [A] is the concentration of a disrupting agent and I the new information; restabilization closes the window with L(t) = λ·exp(−(t − t_0)/tau_window). The effective change in strength is therefore ΔS = −k_disrupt·λ·∫[A](t)·exp(−(t − t_0)/tau_window) dt, which is zero when λ is zero (no destabilizing retrieval) and when the agent is absent during the window: the two experimental controls fall out of the same expression.

## 16. Parameters and ranges
- duration of the post-reactivation window in the animal exemplar | tau_window | within about 6 | h | [S1, high]
- delay at which the outcome is tested after the reactivation session | t_test | at least 24 | h | [S2, high]
- number of weekly reactivation-plus-propranolol sessions in the clinical trial | n_sessions | 6 | session | [S4, moderate]
- labile fraction opened by a retrieval | lambda | boundary-condition dependent (trace age, strength, reactivation duration, prediction error) | dimensionless | [S3, high]
- requirement for the no-reactivation control | ctrl_noreact | agent without reactivation must produce no effect | dimensionless | [S1, high]

## 17. Computational realization
A `ReconsolidationEpisode` record `{trace_ref, reactivation_event, window_open, window_close, modification, outcome_tests[], controls[]}` with version history on the trace, so the pre-modification state remains auditable. RT03 resolves the trace; RT05 refuses a reconsolidation claim without a no-reactivation control and refuses one without a spontaneous-recovery or reinstatement test (otherwise extinction is not excluded); RT07 schedules the intervention inside the declared window and refuses one outside it; RT12 (audit) keeps the prior version of the trace record, since A26 requires reconstructability and this process overwrites in place. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. The class bears directly on P013 ReplayValid and P014 VersionClosed: a recalled account can be modified by the act of recall, so a replay that relies on recollected inputs must pin the version of the account and the time it was given. It also bears on P012 MappingEntitled, since the engineered counterpart (in-place record editing) is entitled only where version history is kept.

## 19. Executable check
`validate_reconsolidation(e)` requires a previously consolidated trace, a reactivation event, an intervention timed inside the declared window, a no-reactivation control, and a delayed test. It refuses a claim with no no-reactivation control, refuses one where the intervention fell outside the window, refuses a disruption claim where spontaneous recovery or reinstatement was observed (that is extinction), refuses an outcome measured only immediately after the agent, and returns UNKNOWN when the trace's age and strength are not declared, since the boundary conditions decide whether the window opens.

## 20. Falsifier
If a disrupting agent given after reactivation had the same effect as the agent given without reactivation, the retrieval-dependent window would not exist and the class would collapse into ordinary consolidation or into non-specific impairment. If every reported disruption were followed by spontaneous recovery or reinstatement of the response, the effect would be extinction and the claim that the original trace was modified would be wrong.

## 21. Competency questions
- Can this established memory be changed at all, and in what window?
- Is an observed reduction in responding an edited trace or a new inhibitory one?
- Does repeated interviewing change the account it elicits, and how is the original preserved?

## 22. Axiom bindings
- A02 State-time binding: the labile state and the window are defined by times relative to reactivation.
- A35 Version provenance: the trace exists in a pre- and a post-modification version, and which one a claim rests on must be declared.
- A53 Scale binding: synaptic restabilization and a clinical symptom change are different scales, and inference between them is declared.

## 23. Source register
- S1: Nader K, Schafe GE and LeDoux JE, 2000, Fear memories require protein synthesis in the amygdala for reconsolidation after retrieval, Nature 406(6797):722 to 726.
- S2: Kindt M, Soeter M and Vervliet B, 2009, Beyond extinction: erasing human fear responses and preventing the return of fear, Nature Neuroscience 12(3):256 to 258.
- S3: Nader K and Hardt O, 2009, A single standard for memory: the case for reconsolidation, Nature Reviews Neuroscience 10(3):224 to 234.
- S4: Brunet A et al., 2018, Reduction of PTSD symptoms with pre-reactivation propranolol therapy: a randomized controlled trial, American Journal of Psychiatry 175(5):427 to 433.
- S5: Loftus EF, 2005, Planting misinformation in the human mind: a 30-year investigation of the malleability of memory, Learning and Memory 12(4):361 to 366.
- S6: National Institute for Health and Care Excellence, 2018, Post-traumatic stress disorder, NICE guideline NG116.

## 24. Known gaps and limitations
The definition presents reconsolidation as what happens when a trace is retrieved, but the literature's central finding is that it is conditional: most retrievals do not destabilize, and the boundary conditions decide. A row that reads as unconditional invites records and runtime rules that assume a window is always available, so this record makes the destabilizing retrieval a necessary condition and declares the boundary conditions as attributes. The definition also says "allowing modification, strengthening or weakening" without requiring the controls that distinguish those outcomes from extinction, which is the single most common error in this literature; the executable check compensates. Parent Consolidation BCSO:0683 is right, but that class's own record describes consolidation as acting on a "newly encoded" trace, which by its wording excludes the re-entered case, so the parent-child pair is internally inconsistent in the release as drafted. Release findings on relations: BCSO:0707 Retrieval's field 24 asks for BCSOR:105 triggers toward this class, and BCSOR:044 follows is used here in the opposite direction as the nearest available honest link, so the lead should decide which of the two records carries it; BCSOR:111 inhibits toward Extinction BCSO:0690 encodes a competition between two routes rather than an impediment, and a "competes with" relation would be more accurate. BCSO:0683 and BCSO:0690 both name this class as a wanted BCSOR:044 link.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
