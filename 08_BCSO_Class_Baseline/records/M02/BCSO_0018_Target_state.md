---
id: BCSO:0018
label: Target state
module: M02
parent: System state specification
constraints: A04, A38
predicates: none
links:
  - BCSOR:001 BCSO:0019 | has part: a target state is specified through target ranges on variables
  - BCSOR:059 BCSO:0179 | governed by: targets are set by policy or protocol
  - BCSOR:018 BCSO:0020 | constrained by: a target state must lie inside the viability envelope
---
# BCSO:0018 Target state

## 1. Identity
ID BCSO:0018, label Target state, module M02 Function & State, RC-3.0 parent System state specification.
RC-3.0 definition: "A desired or required region of state space defined for a function, safety criterion, or policy objective."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact specifying a region of state space. The release parent "System state specification" is an upper-level label, not one of the 300. [authoring judgment]

## 3. Scope and distinctions
- System state BCSO:0016: actual; the target is desired.
- Target range BCSO:0019: a bound on one variable; a target state is the joint region.
- Viability envelope BCSO:0020: the region the system must stay in to survive; a target is usually a narrower, chosen region inside it.
- Outcome specification BCSO:0024: an endpoint for assessment, not necessarily a region to hold.

## 4. Necessary conditions
- A region of state space, not a single number unless degenerate.
- Defined for a named function, safety criterion or policy objective.

## 5. Required attributes
- `region` (ranges per variable or a constraint set), `for` (function, safety criterion or objective), `set_by`, `context_ref`, `priority` when targets conflict (A38).

## 6. Connections
- is_a System state specification (release parent, upper level).
- has part (BCSOR:001) BCSO:0019 Target range: systolic pressure 80 to 90 mmHg is one bound of a pre-haemostasis target.
- governed by (BCSOR:059) BCSO:0179 Policy: damage control resuscitation protocol sets the target.
- constrained by (BCSOR:018) BCSO:0020 Viability envelope: the target lies inside viable bounds.

## 7. Domain profile bindings
Not warranted: target states are local to a context and protocol and have no external terminology code.

## 8. Physiological exemplar
Before surgical haemorrhage control in trauma without brain injury: systolic pressure about 80 to 90 mmHg (or MAP 50 to 60), with mental status preserved as the bedside check of cerebral perfusion; in traumatic brain injury the target shifts to MAP at least 80 mmHg [S1, moderate].

## 9. Failure and pathophysiology
Wrong targets cause harm: aiming for normal pressure before bleeding is controlled can raise blood loss, while holding permissive hypotension in brain injury risks secondary ischaemia [S1, moderate].

## 10. Observables and measurement
Not warranted: a target is specified, not measured; achievement is checked by comparing measured state variables with it.

## 11. Temporal behaviour
Targets change with context: the pre-haemostasis target is replaced after haemorrhage control by normal perfusion targets [S1, moderate].

## 12. Clinical reasoning use
Stating the target region and what it is for stops staff correcting a deliberately low pressure, and makes the switch point (haemorrhage controlled) explicit. [authoring judgment]

## 13. Intervention and pharmacological evidence
Restrictive volume replacement to a reduced pressure target until bleeding is controlled is recommended in trauma without brain injury [Evidence: guideline] [S1, moderate].

## 14. Non-biological realization
A grid frequency target band of 50 Hz ± 0.2 Hz in normal operation [authoring judgment]. Mapping kind: control; TM0 for any claim that physiological targets behave like grid targets.

## 15. Mathematical representation
A set T ⊆ X of admissible states, usually a box or polytope defined by constraints on variables. [authoring judgment]

## 16. Parameters and ranges
- pre-haemostasis systolic target, no brain injury | SBP_T | 80 to 90 | mmHg | [S1, moderate]
- target MAP with severe traumatic brain injury | MAP_T | at least 80 | mmHg | [S1, moderate]

## 17. Computational realization
A `TargetRegion` attached to a context and a function. RT05 checks regulated variables reference a target (A04); RT09 refuses an action whose expected response leaves the viability envelope even if it reaches a target; conflicting targets require a declared priority (A38). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Target state as a source, though P002 Compensated reads "FunctionWithinTarget", which is evaluated against this class.

## 19. Executable check
`declare_target(region, for, context)` refuses a target with no purpose, a target region partly outside the viability envelope, or two active targets on one variable with no priority rule.

## 20. Falsifier
If holding the declared target produces outcomes no better than outside it, across cases where the target is supposed to matter, the target is not doing the job it is declared for.

## 21. Competency questions
- What region are we aiming for, and why?
- When does this target stop applying?

## 22. Axiom bindings
- A04 Targeted regulation: regulated variables reference a target.
- A38 Goal plurality: conflicting targets need declared priorities.

## 23. Source register
- S1: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23(98).

## 24. Known gaps and limitations
The release parent is not one of the 300 classes, so the graph carries it as an upper-level node.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
