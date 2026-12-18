---
id: BCSO:0453
label: Loop autonomy level
module: M11
parent: Information content entity
constraints: A25, A32, A33, A36
predicates: none
links:
  - BCSOR:103 BCSO:0034 | is about: the sensing-deciding-acting feedback loop whose human involvement it declares
  - BCSOR:103 BCSO:0175 | is about: where human review sits in the loop (before each action, supervisory, none)
  - BCSOR:053 BCSO:0174 | authorized by: the level is set by an authority for a declared context of use
  - BCSOR:056 BCSO:0176 | overridden by: at supervised levels a human can override the loop's actions
  - BCSOR:066 BCSO:0213 | has boundary condition: the level holds only inside a declared operating domain, outside which the loop drops to a lower level
---
# BCSO:0453 Loop autonomy level

## 1. Identity
ID BCSO:0453, label Loop autonomy level, module M11 Governance & Workflow, RC-3.0 parent Information content entity. Tier 2.
Definition (RC-3.0 additions): "A declared degree of human involvement in a sensing-deciding-acting loop, from open-loop advisory to supervised or fully closed loop."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A declarative information content entity about a control loop. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
Instances: decision support that only advises (open loop); a hybrid closed-loop insulin system that adjusts basal insulin automatically while the user gives meal boluses [S3, moderate]; levels of driving automation 0 to 5 [S4, high].
- Authority BCSO:0174: who may act; the level declares how much of the loop runs without a human.
- Human review BCSO:0175: one mode of involvement the level places.
- Controller BCSO:0031: the control element; the level is a declaration about who closes the loop.
- Permission gate BCSO:0183: a check before an action; gates implement a level.

## 4. Necessary conditions
- A sensing-deciding-acting loop.
- A declared position on an ordered scale of human involvement.
- A context of use. Undeclared, the level is unknown and must be treated as the most restrictive.

## 5. Required attributes
- `loop_ref`, `level` (value on a named scale), `scale_ref`, `functions_automated` (acquisition, analysis, decision, action), `operating_domain`, `fallback_level`, `override_mechanism`, `authority_ref`, `effective_from`.

## 6. Connections
- is about (BCSOR:103) BCSO:0034 Feedback and BCSO:0175 Human review.
- authorized by (BCSOR:053) BCSO:0174 Authority.
- overridden by (BCSOR:056) BCSO:0176 Override.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: operating domain.

## 7. Domain profile bindings
Automotive profile: SAE J3016 levels of driving automation 0 to 5 [S4, high]. No equivalent clinical standard scale exists. [authoring judgment]

## 8. Physiological exemplar
Not a physiological class. Clinical example: vasopressor titration to a mean arterial pressure target of 65 mmHg in septic shock is today an open-loop, human-closed process (nurse titrates by protocol); a closed-loop system would sense arterial pressure and adjust noradrenaline automatically under supervision. [authoring judgment] Hybrid closed-loop insulin delivery is the established clinical closed loop [S3, moderate].

## 9. Failure and pathophysiology
Failures: automation complacency and skill loss at high levels; mode confusion about who is in control; a loop running outside its operating domain at a level declared for inside it [S2, high]. Reasoning error: treating "human in the loop" as safe when the human cannot react within the loop's time constant. [authoring judgment]

## 10. Observables and measurement
Declared level, mode transitions, override counts, time in each mode, handover latency; from device logs. [authoring judgment]

## 11. Temporal behaviour
Set per context; can change at run time (fallback to lower level on sensor failure or domain exit). [authoring judgment]

## 12. Clinical reasoning use
Question: who closes this loop, and who answers if it goes wrong? Ignoring it blurs accountability for automated actions. [authoring judgment]

## 13. Intervention and pharmacological evidence
A hybrid closed-loop insulin system was used in a pivotal safety study in type 1 diabetes without severe hypoglycaemia or ketoacidosis events [Evidence: observational] [S3, moderate]. Human-automation research recommends matching level to function and to consequences of error [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
Human-in, on- or out-of-the-loop settings for an AI agent: propose only, act with approval, act and report, act autonomously within a scope. Mapping kind: identity; TM0. [authoring judgment]

## 15. Mathematical representation
Level ℓ ∈ ordered set L (for example Sheridan's 1 to 10, or SAE 0 to 5), per function f ∈ {acquire, analyse, decide, act} [S2, high]; effective ℓ_eff(t) = ℓ if state ∈ ODD, else ℓ_fallback; an action at ℓ_eff below the autonomy required for unreviewed execution needs human confirmation.

## 16. Parameters and ranges
- Sheridan-Verplank level of automation | LOA_SV | 1 to 10 | ordinal | [S1, high]
- SAE driving automation level | LOA_SAE | 0 to 5 | ordinal | [S4, high]

## 17. Computational realization
A `LoopAutonomy` declaration per agent and function; RT09 (assurance kernel) enforces it (requires approval at advisory or supervised levels); RT11 (monitor) detects domain exit and drops to the fallback level; RT12 records level and overrides for each action. [authoring judgment]

## 18. Predicate roles
No predicate names this class. It parameterizes P007 ActionAdmissible (Authority term: whether the agent may act unreviewed) and P016 SafeAbstentionRequired (fallback when the operating domain is uncertain). [authoring judgment]

## 19. Executable check
`autonomy_allows(agent, action, state)` refuses unreviewed execution above the declared level, refuses any action when the level is undeclared, and refuses the declared level outside its operating domain (applies the fallback).

## 20. Falsifier
If declared autonomy levels did not change who could execute actions in logs (actions executed without review at advisory level), the declaration would not be governing the loop.

## 21. Competency questions
- At what level of autonomy does this loop run, for which functions, and within what domain?
- Who can override it, and what happens on domain exit?

## 22. Axiom bindings
- A25 Authority before mutation: autonomous action requires delegated authority.
- A32 Safety priority: fallback and override dominate performance.
- A33 No hidden semantic mutation: the loop does not act beyond its declared level.
- A36 Reversibility awareness: irreversible actions warrant lower autonomy.

## 23. Source register
- S1: Sheridan TB and Verplank WL, 1978, Human and Computer Control of Undersea Teleoperators, technical report, MIT Man-Machine Systems Laboratory.
- S2: Parasuraman R, Sheridan TB and Wickens CD, 2000, A model for types and levels of human interaction with automation, IEEE Transactions on Systems, Man, and Cybernetics A 30(3):286 to 297.
- S3: Bergenstal RM et al., 2016, Safety of a hybrid closed-loop insulin delivery system in patients with type 1 diabetes, JAMA 316(13):1407 to 1408.
- S4: SAE International, J3016, Taxonomy and Definitions for Terms Related to Driving Automation Systems for On-Road Motor Vehicles (current revision to confirm).

## 24. Known gaps and limitations
The definition gives a single scale; Parasuraman and colleagues show levels differ by function (acquisition, analysis, decision, action), so a profile should declare per function. Wished relation: "delegates control to" between authority and loop.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
