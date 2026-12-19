---
id: BCSO:0879
label: State machine
module: M28
parent: BCSO:0303
constraints: A19, A26, A34, A60
predicates: none
links:
  - BCSOR:118 BCSO:0023 | has member: the transition function's entries are the admissible transitions of the modelled system
  - BCSOR:103 BCSO:0418 | is about: an intervention protocol with ordered steps, entry criteria and stopping rules is specified as a state machine
  - BCSOR:103 BCSO:0185 | is about: a care episode's lifecycle (triage, assessment, treatment, disposition) is a state machine whose transitions are events
  - BCSOR:105 BCSO:0105 | triggered by: each transition is triggered by an input event; an input with no defined transition from the current state must be refused or routed to an error state, not ignored
  - BCSOR:106 BCSO:0181 | satisfies: a state machine makes safety invariants checkable by construction, because the unreachable and forbidden transitions are enumerable
  - BCSOR:064 BCSO:0876 | maps to: a Markov chain is a state machine whose transition function returns a probability distribution over next states rather than a single state (structural)
  - BCSOR:066 BCSO:0213 | has boundary condition: the model holds only while the real system's relevant state is finite and fully captured by the declared states; continuous and context-dependent behaviour needs hybrid or hierarchical extensions
---
# BCSO:0879 State machine

## 1. Identity
ID BCSO:0879, label State machine, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0303 Dynamical model, tier 3.
Release definition (RC-3.0 draft): "A formal model consisting of a set of states, inputs, and a transition function that maps each state and input to a next state and optional output."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a formal model with discrete states and event-driven transitions. Parent Dynamical model BCSO:0303 ("rules by which state variables evolve in time given current state, parameters and inputs") fits: a state machine is its discrete-state, event-driven case. [authoring judgment]

## 3. Scope and distinctions
An instance names the state set, the input alphabet (events), the transition function (total or partial), the initial state, accepting or terminal states, and outputs if any (Moore: output per state; Mealy: output per transition). A sepsis bundle protocol, an order lifecycle (drafted, signed, dispensed, administered, cancelled), a ventilator weaning protocol, and a cell-cycle checkpoint model read as discrete states are instances.
Confusable classes:
- Markov process BCSO:0876: probabilistic transitions and no input alphabet; a state machine's transitions are determined by the input.
- Dynamical model BCSO:0303: the parent; covers continuous state too.
- Algorithm BCSO:0855: a specification of steps producing an output and terminating; a state machine may run indefinitely and is defined by states and transitions rather than by a computation to finish.
- Care plan BCSO:0193 and Intervention protocol BCSO:0418: clinical artefacts that a state machine can formalize.
- Phase BCSO:0229 and Stage BCSO:0127: named intervals in a lifecycle; a state machine adds the transition rules between them.
- State space BCSO:0306: the set of admissible states; a state machine adds inputs and transitions.

## 4. Necessary conditions
- A declared, discrete set of states and an initial state.
- A declared set of inputs or events.
- A transition function from (state, input) to next state; where it is partial, the behaviour for undefined pairs is declared (refuse, error state, ignore).

## 5. Required attributes
- `states`, `initial_state`, `inputs`, `transition_function`, `outputs` and `output_mode` (Moore or Mealy) where present, `terminal_states`, `totality` (total or partial with declared default), `guards` (conditions on transitions), `invariants` (A60), `audit` (each transition recorded with actor and time; A26), `version` (A35 applies when protocols change, recorded in field 24).

## 6. Connections
- is_a BCSO:0303 Dynamical model (release parent).
- has member (BCSOR:118) BCSO:0023 Transition.
- is about (BCSOR:103) BCSO:0418 Intervention protocol.
- is about (BCSOR:103) BCSO:0185 Care episode.
- triggered by (BCSOR:105) BCSO:0105 Missingness: an undefined or absent input must be handled explicitly, not silently.
- satisfies (BCSOR:106) BCSO:0181 Safety invariant.
- maps to (BCSOR:064) BCSO:0876 Markov process: structural mapping.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: finite, fully captured discrete state.

## 7. Domain profile bindings
Not warranted: state machines are domain-neutral formal models; concrete lifecycles are coded in exchange standards (for example order and request status value sets) within a records profile, not at this class.

## 8. Physiological exemplar
Clinical protocol as a state machine, in the shock exemplar: a vasopressor protocol has states (no pressor, pressor started, at target MAP, escalating, weaning, off) with transitions triggered by MAP readings, fluid status and dose limits; the Surviving Sepsis Campaign recommends noradrenaline as the first-line vasopressor with an initial target mean arterial pressure of 65 mmHg in septic shock, which supplies the guard condition for the transition between "escalating" and "at target" [S4, high]. Record lifecycles: a medication order moves through drafted, signed, verified, dispensed, administered or cancelled, with each transition carrying an actor, time and authority [authoring judgment]. Biological reading: cell-cycle checkpoints are often modelled as discrete states with transition conditions, although the underlying dynamics are continuous [S3, moderate].

## 9. Failure and pathophysiology
Failure modes of the formalization: states defined so coarsely that the next action depends on history not in the state (so the protocol gives contradictory guidance); partial transition functions whose undefined inputs are ignored, so an out-of-protocol event silently leaves the patient in the previous state; unreachable or deadlocked states; and races when two actors transition the same machine concurrently [S1, high] [S2, high]. Clinically, rigid protocol machines fail at exactly the cases they do not enumerate, which is why override and escalation transitions must exist [authoring judgment].

## 10. Observables and measurement
Static analysis: reachability of each state, absence of deadlock, totality of the transition function, and model checking of declared invariants [S2, high]. Runtime: the recorded transition log, from which conformance to the specified machine and the frequency of overrides can be measured [authoring judgment].

## 11. Temporal behaviour
Transitions are events in time; time itself enters only through timers modelled as inputs (timeouts) or through hybrid extensions. Dwell time in a state is not part of the basic model, so time-dependent obligations (reassess within one hour) are represented as timeout inputs [S2, high] [authoring judgment].

## 12. Clinical reasoning use
Question: which state is this episode, order or protocol in, what inputs are admissible now, and what happens to inputs that are not? Making a protocol an explicit state machine exposes unhandled events, enables audit reconstruction of how a decision was reached, and separates authorized transitions from unauthorized ones. Ignoring it produces protocols with implicit states that different clinicians resolve differently. [authoring judgment]

## 13. Intervention and pharmacological evidence
Protocolized care pathways formalized as ordered states with entry and exit criteria are recommended for septic shock management (including vasopressor initiation and the mean arterial pressure target) by the Surviving Sepsis Campaign 2021 guideline [Evidence: guideline] [S4, high].

## 14. Non-biological realization
Workflow engines, agent control loops, protocol automata in networking, UI state models, and lifecycle state fields in record systems [S1, high] [S2, high]. Mapping kind: identity/reuse (the same formal object in software and in protocol specification); structural when a biological process with continuous dynamics is described by discrete states, TM1 at most for such readings.

## 15. Mathematical representation
Deterministic finite automaton M = (Q, Σ, δ, q0, F) with states Q, input alphabet Σ, transition function δ: Q × Σ → Q, initial state q0 and accepting states F ⊆ Q [S1, high]. Mealy machine adds an output function λ: Q × Σ → Λ; Moore machine λ: Q → Λ [S1, high]. Extended runs: δ*(q, w) for an input word w, defined inductively [S1, high]. Nondeterministic automata map to distributions or sets of next states (δ: Q × Σ → 2^Q) and are equivalent to deterministic ones by the subset construction, at up to 2^|Q| states [S1, high]. Safety properties are checked as "no reachable state satisfies the forbidden predicate", decidable for finite Q by exhaustive reachability [S2, high].

## 16. Parameters and ranges
- worst-case states after determinizing a nondeterministic automaton of n states | N_subset | 2^n | states | [S1, high]
- mean arterial pressure target guarding the "at target" transition in septic shock | MAP_target | 65 | mmHg | [S4, high]
- transition function signature | delta_sig | Q × Σ → Q | mapping | [S1, high]

## 17. Computational realization
A `StateMachine` specification `{states, initial, inputs, transitions, guards, outputs, terminal, totality, invariants}` plus a runtime instance holding the current state. RT06 (event-sourced state store) holds the current state and the ordered transition log; RT09 (assurance kernel) checks declared safety invariants against reachable states before deployment (A60); RT10 (executor) refuses an input with no defined transition from the current state and raises it rather than ignoring it; RT12 (provenance and replay) reconstructs any past state by replaying the log (A26); RT05 (semantic validator) refuses a machine with unreachable or deadlocked states. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names State machine in its source basis; transition admissibility is evaluated through P007 ActionAdmissible on the action, with the machine supplying the guard, not as an argument.

## 19. Executable check
`check_state_machine(m)` refuses a machine with no initial state, a transition to or from an undeclared state, a partial transition function with no declared default behaviour, an unreachable state, a deadlocked non-terminal state, and a runtime input applied in a state where no transition is defined.

## 20. Falsifier
If the real system were observed to move between two states with no corresponding input, or to respond differently to the same input in the same declared state on repeated occasions (beyond declared nondeterminism), the state set would not capture the system's state and the model would be wrong.

## 21. Competency questions
- What state is this episode or order in, and which transitions are admissible now?
- What does the protocol do with an event it does not enumerate?
- Can a forbidden state be reached from the initial state by any sequence of admissible inputs?

## 22. Axiom bindings
- A19 Sequence semantics: ordered states and transitions carry the sequence meaning explicitly.
- A26 Audit reconstructability: the transition log allows any past state to be reconstructed.
- A34 Semantic determinacy: states, inputs and transitions are named and enumerated.
- A60 Executable validation: invariants are checked against reachable states before use.

## 23. Source register
- S1: Hopcroft JE, Motwani R and Ullman JD, 2006, Introduction to Automata Theory, Languages, and Computation, 3rd edition, Pearson; chapters on finite automata and the subset construction; page to confirm.
- S2: Baier C and Katoen JP, 2008, Principles of Model Checking, MIT Press; chapters on transition systems and safety properties; page to confirm.
- S3: Tyson JJ and Novák B, 2008, Temporal organization of the cell cycle, Current Biology 18(17):R759 to R768.
- S4: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: the definition covers deterministic Moore and Mealy machines; it does not say what happens when the transition function is partial, which is where clinical protocols fail in practice, so the record requires a declared default (field 5) and enforces it in field 19. Hierarchical and concurrent machines (statecharts) and timed or hybrid automata are outside the definition but are what real protocols need; the record notes this rather than extending the class. The parent Dynamical model BCSO:0303 is a good fit, but a state machine is event-driven rather than time-driven, and time enters only as timeout inputs. BCSOR:105 triggered by is used with Missingness BCSO:0105 to carry the "undefined input" obligation, which stretches that relation; a relation "handles / handled by" for an event and a handler is wanted. Version control of protocol machines (A35) is relevant but is handled by Knowledge base version BCSO:0826 and is not linked here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 3. CM0: coherent specification only, not independently reviewed or tested.
