---
id: BCSO:0181
label: Safety invariant
module: M11
parent: Requirement
constraints: A12, A18, A32, A57
predicates: P001, P007, P016
links:
  - BCSOR:007 BCSO:0017 | an invariant is stated over named state variables
  - BCSOR:066 BCSO:0213 | the declared emergency modes are the invariant's boundary conditions
  - BCSOR:059 BCSO:0179 | an invariant is adopted and owned through a governing policy
  - BCSOR:068 BCSO:0209 | an invariant is valid in the domain profile that declares it
  - BCSOR:018 BCSO:0020 | constrained by: physiological invariants are drawn inside the viability envelope
---
# BCSO:0181 Safety invariant

## 1. Identity
ID BCSO:0181, label Safety invariant, module M11 Governance & Workflow, RC-3.0 parent Requirement.
RC-3.0 definition: "A condition over declared system states, transitions and operating modes that must remain true in every permitted state or transition. Emergency rules are modelled as modes in the state."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A requirement of a special logical kind: a safety property in the sense of Lamport, a statement that "nothing bad happens", which is violated by a finite prefix of a run and can therefore be monitored and enforced at run time [S1, high] [S2, high]. Parent Requirement fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a condition over declared states, transitions and operating modes that every permitted state or step must satisfy. Examples: no ABO-incompatible red cells are transfused; no authoritative record mutation occurs without a recorded agent; an infusion pump never delivers above its programmed hard limit; no action executes while its hard contraindication is active, unless an authorized exception applies.
- Requirement BCSO:0180: may apply at one point (an order must contain a rate). An invariant must hold in every state or transition. Test: can it be violated at any step, not only at creation?
- Viability envelope BCSO:0020 (M02): the region in which the system remains viable, a fact about the system. An invariant is a normative rule; it can be drawn inside the envelope to leave a margin.
- Safety margin BCSO:0060 (M04): the distance from the current state to violation.
- Safe state BCSO:0299 (M19): a state that satisfies the invariants; this class is the rule, not the state.
- Emergency rule: a declared operating mode of the state in which a residual condition, rather than the normal one, is what must hold. Example: the requirement for crossmatched blood is relaxed by emergency release, but the invariant "no ABO-incompatible red cells" is kept by issuing group O [S3, high].

## 4. Necessary conditions
- A condition evaluable on every permitted state or transition, in every declared operating mode.
- Universality over permitted states. A condition that may lapse in ordinary operation is a target, not an invariant.
- Any exception is modelled as an emergency mode of the declared state, with its own trigger, authority, scope and residual condition, so that the condition still holds in that mode. An exception that is not a mode of the state breaks the class.

## 5. Required attributes
- `inv_id`, `version`, `condition` over named state variables, `scope` (states, transitions and modes), `emergency_rules[]` each with mode identifier, trigger, authority and residual condition, `severity`, `policy_ref`, `profile_ref`.

## 6. Connections
- is_a Requirement (release parent, BCSO:0180).
- has state variable (BCSOR:007) BCSO:0017 State variable: donor ABO group, recipient ABO group, product type.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the emergency-release rule under which crossmatch is waived but ABO compatibility is kept.
- governed by (BCSOR:059) BCSO:0179 Policy: the hospital transfusion policy.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: in-hospital transfusion.
- constrained by (BCSOR:018) BCSO:0020 Viability envelope: a physiological invariant such as "mean arterial pressure is not allowed to fall below a floor without escalation" is set inside the envelope.
- Incoming: Override BCSO:0176 and Permission gate BCSO:0183 are constrained by it; Safety margin BCSO:0060 measures distance to it.

## 7. Domain profile bindings
Not warranted: invariants are profile-specific rules, and no terminology code expresses "must hold in every state"; IEC 61508 safety functions are a related engineering concept but not a code-level match.

## 8. Physiological exemplar
A haemorrhage-resuscitation profile may declare: no red cells of an ABO group incompatible with the recipient (group O red cells are issued when the recipient's group is unknown) [S3, high]; and every transfused unit is traceable to the recipient. Under the emergency-release rule, crossmatch and full pretransfusion testing are deferred, and both invariants still hold [S3, high]. [authoring judgment]

## 9. Failure and pathophysiology
Invariant violation in transfusion, such as ABO-incompatible red cells, can cause acute haemolytic reaction [S3, high]. Reasoning failures: treating an invariant as a soft target traded against speed (A32 forbids it); writing exceptions informally so they cannot be checked; and treating an unknown invariant status as satisfied, which P016 forbids. [authoring judgment]

## 10. Observables and measurement
Each invariant is observed through its state variables at every step; the measure is a binary violation event per state or transition, plus the count of states in which the status was UNKNOWN. Haemovigilance schemes record ABO-incompatible transfusions as reportable events [S3, high].

## 11. Temporal behaviour
An invariant holds at every time step; a single violating state or transition is enough to break it. Emergency rules are time-bounded and must end when their trigger ends. [authoring judgment]

## 12. Clinical reasoning use
Question: whatever else is optimized, which conditions may never be broken here, and under which modeled emergency rules are any relaxed? In massive haemorrhage, speed pressures the team to skip steps; listing the invariants and the emergency rules beforehand tells them which steps may be deferred (crossmatch) and which may not (ABO compatibility, unit traceability) [S3, high].

## 13. Intervention and pharmacological evidence
Bedside identity checks and electronic bedside verification systems are recommended to prevent ABO-incompatible transfusion [Evidence: guideline] [S3, high].

## 14. Non-biological realization
An interlocking rule in railway signalling (no two conflicting routes set at once), or a database integrity constraint enforced on every transaction. Execution monitors can enforce exactly the safety properties of this kind [S4, high]. Mapping kind: identity/reuse for the logical form; TM ceiling applies only to transferred content.

## 15. Mathematical representation
For states x ∈ X, an invariant is a predicate I: X → {TRUE, FALSE, UNKNOWN} (or I: X × X → … for transitions). The system satisfies I if every reachable state under permitted transitions T satisfies it: ∀ x ∈ Reach(x0, T): I(x) = TRUE. With emergency mode m ∈ {normal, emergency_k}, the invariant is I′(x, m) = I(x) when m = normal, and I_k(x) when m = emergency_k, where I_k is the residual condition the emergency rule still enforces. It is then a true invariant over the augmented state (x, m) [S1, high].

## 16. Parameters and ranges
Not warranted: an invariant is a logical condition; numeric thresholds inside it belong to the state variables and domain records, and the tolerated violation count is zero by construction.

## 17. Computational realization
An `Invariant` object with a condition over named state variables and a list of modeled emergency rules. RT05 evaluates it on every proposed state; RT09 (assurance kernel) uses it in the Safety term of P007 and in HardInvariantsSatisfied for P001, and forces abstention or escalation under P016 when status is UNKNOWN [S5, high]. RT13 exports invariants for model checking; RT11 monitors emergency rules for expiry. [authoring judgment]

## 18. Predicate roles
- P001 Viable(Z_t, Profile): this class supplies HardInvariantsSatisfied(Z_t); P001 names BCSO:0181 in its release source [S5, high]. Because the condition now ranges over the operating mode as well, an active emergency mode does not suspend this term; it selects the residual condition that must hold in that mode. [authoring judgment]
- P007 ActionAdmissible(a, Z_t): this class supplies the Safety(a, Z_t) term, since an action whose result would violate an invariant is not admissible; P007 names BCSO:0181 [S5, high].
- P016 SafeAbstentionRequired: when invariant status is UNKNOWN and no explicit safe exception exists, a consequence-bearing action must abstain or escalate; P016 names BCSO:0181 [S5, high].

## 19. Executable check
`check_invariant(inv, x, mode)` returns TRUE, FALSE or UNKNOWN. It refuses an invariant whose exceptions are not declared as modes of the state, each with trigger, authority and residual condition; refuses to treat UNKNOWN as TRUE; refuses an emergency mode whose trigger is not currently satisfied; and refuses any proposed transition whose resulting state violates the invariant or residual condition.

## 20. Falsifier
If a profile's invariants were routinely violated in states that clinicians and reviewers judged safe and correct, the conditions were not invariants of safe operation, and the record's claim that they bound permitted states would be false for that profile.

## 21. Competency questions
- Which invariants must hold in this state, and do they?
- Which emergency rule is active, who authorized it, and what does it still enforce?
- Was any action admitted while an invariant's status was UNKNOWN?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unknown invariant status is not collapsed into satisfied.
- A18 Contraindication precedence: hard blocks hold unless an explicitly authorized exception rule applies, which is the emergency-rule structure here.
- A32 Safety priority: invariants dominate performance optimization.
- A57 Hazard primacy: a high-consequence deployment names its safety invariants before optimization claims are accepted.

## 23. Source register
- S1: Lamport L, 1977, Proving the correctness of multiprocess programs, IEEE Transactions on Software Engineering SE-3(2):125 to 143.
- S2: Alpern B and Schneider FB, 1985, Defining liveness, Information Processing Letters 21(4):181 to 185.
- S3: Robinson S et al., 2018, The administration of blood components: a British Society for Haematology guideline, Transfusion Medicine 28(1):3 to 21.
- S4: Schneider FB, 2000, Enforceable security policies, ACM Transactions on Information and System Security 3(1):30 to 50.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001, P007, P016.

## 24. Known gaps and limitations
RC-3.0 C044 rewrote the definition to range over declared states, transitions and operating modes and to require emergency rules to be modelled as modes in the state, so the mode-augmented reading this record used in field 15 is now the release's own and the states-or-transitions ambiguity is settled there. The link to the viability envelope uses BCSOR:018 constrained by, which reads the envelope as a constraint on the rule; no relation states "derived from".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
