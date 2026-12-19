---
id: BCSO:0143
label: Intervention sequence
module: M09
parent: Information content entity
constraints: A19, A17
predicates: none
links:
  - BCSOR:001 BCSO:0133 | has part: a sequence is composed of interventions as its ordered elements
  - BCSOR:001 BCSO:0154 | has part: escalation criteria are its conditional branch points
  - BCSOR:041 BCSO:0144 | requires precondition: each step is gated by state conditions, not only by position
  - BCSOR:093 BCSO:0273 | uses decision rule: conditional branches are chosen by declared decision rules
  - BCSOR:059 BCSO:0179 | governed by: protocols and policies define standard sequences
  - BCSOR:060 BCSO:0193 | recorded in: the sequence for a patient is recorded in the care plan
---
# BCSO:0143 Intervention sequence

## 1. Identity
ID BCSO:0143, label Intervention sequence, module M09 Intervention & Treatment Logic, RC-3.0 parent Information content entity.
RC-3.0 definition: "Ordered or conditional arrangement of interventions based on dependencies, state, response, or risk."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a plan structure (a directed graph of steps with conditions), not the executed actions. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance arranges interventions by dependency, state, response or risk: the ATLS primary survey order (airway with cervical spine protection, breathing, circulation with haemorrhage control, disability, exposure); "control catastrophic external haemorrhage first"; "give an initial bolus, then branch on response".
- Temporal order BCSO:0219: the order in which things happened. The sequence is a prescriptive arrangement, with conditions.
- Care plan BCSO:0193: broader; contains goals and may contain sequences.
- Decision rule BCSO:0273 and Decision policy BCSO:0274: rules for choosing; the sequence arranges interventions and uses rules at its branches.
- Precondition BCSO:0144: a single gate; the sequence links many.

## 4. Necessary conditions
- At least two interventions.
- An ordering or conditional relation among them grounded in dependency, state, response or risk (A19). A list in narrative order only is not an instance.

## 5. Required attributes
- `steps[]` (intervention refs), `edges[]` each typed as dependency (requires prior completion), state condition, response condition or risk condition, `branch_rules[]`, `escalation_points[]`, `version`, `governing_policy_ref`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0133 Intervention: the bolus, the transfusion, the operation.
- has part (BCSOR:001) BCSO:0154 Escalation criterion: "transient or no response to the bolus: activate massive transfusion and surgical control".
- requires precondition (BCSOR:041) BCSO:0144 Precondition: airway secured before induction for surgery.
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule: the ATLS response-category branch.
- governed by (BCSOR:059) BCSO:0179 Policy: the hospital's major haemorrhage protocol.
- recorded in (BCSOR:060) BCSO:0193 Care plan: the patient-specific sequence.

## 7. Domain profile bindings
Not warranted: sequence is a neutral plan structure, and clinical pathways are not coded as a single concept in the named profiles.

## 8. Physiological exemplar
ATLS orders the primary survey by what kills first and treats life-threatening problems as they are found, with haemorrhage control under circulation [S1, high]. After an initial fluid bolus, response category (rapid, transient, minimal or none) determines the next step: transient or no response indicates ongoing bleeding and the need for blood and operative or angiographic control [S1, high]. In military and prehospital practice, catastrophic external haemorrhage is controlled before airway (the <C>ABC order) [S2, moderate].

## 9. Failure and pathophysiology
Sequences fail when order is followed as ritual although the state calls for a different branch (securing the airway while exsanguinating from a limb), when a dependency is skipped (definitive repair before physiological stabilization in damage control), or when branch conditions are not evaluated. [authoring judgment]

## 10. Observables and measurement
The executed sequence is reconstructed from timestamps of each intervention and of each branch condition evaluated [S1, high] [authoring judgment].

## 11. Temporal behaviour
Steps may be serial or parallel; a trauma team performs primary-survey steps in parallel while the logical priority is kept [S1, high]. Branch conditions are re-evaluated as state changes.

## 12. Clinical reasoning use
Question: what must come first, what depends on what, and what changes the path? The error from ignoring the class is following a checklist order when the state requires a different branch, or treating parallel tasks as strictly serial. [authoring judgment]

## 13. Intervention and pharmacological evidence
The primary survey order and response-based branching are guideline recommendations [Evidence: guideline] [S1, high]; the <C>ABC order for catastrophic haemorrhage rests on military experience [Evidence: expert consensus] [S2, moderate].

## 14. Non-biological realization
An incident runbook or a deployment pipeline with gated stages (build, test, canary, full rollout) and rollback branches. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A directed acyclic graph G = (V, E) with interventions V and typed edges E: (a_i → a_j, requires completion), (a_i → a_j, if C(x)), plus branch nodes with predicates over state, response and risk. An execution is a path consistent with G and the observed state trajectory.

## 16. Parameters and ranges
Not warranted: a sequence is a structure of steps and conditions, and its numeric content belongs to the preconditions and criteria at each branch.

## 17. Computational realization
A versioned `Sequence` graph in RT06 (event-sourced state store). RT08 (planner) instantiates it for a patient; RT09 (assurance kernel) refuses to mark a step executable until its dependencies are complete and state conditions hold (A17, A19); RT11 (monitor) evaluates branch conditions as state changes; RT12 can replay the path taken. [authoring judgment]

## 18. Predicate roles
No release predicate names Intervention sequence. Each step is evaluated by P007 ActionAdmissible, whose Preconditions term includes completion of prior steps [S3, high].

## 19. Executable check
`validate_sequence(g)` refuses a sequence with cycles in its dependency edges, refuses an edge with no dependency, state, response or risk type (narrative order only, A19), and refuses to mark a step executable while a required prior step is incomplete.

## 20. Falsifier
If teams following a typed dependency-and-condition sequence made no fewer order errors or omissions than teams following a narrative list, the structure would not be adding safety.

## 21. Competency questions
- What must be done before this intervention, and why?
- What state or response condition changes the path?
- Which step is the team on, and which branches remain open?

## 22. Axiom bindings
- A19 Sequence semantics: a required sequence is represented as dependencies or state conditions, not only narrative order.
- A17 Precondition enforcement: a step is not executable while its precondition, including prior completion, is unmet.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 1 Initial Assessment and Management (pp. 2 to 21) and chapter 3 Shock (pp. 42 to 61); specific page not verified; verified 2026-12-18.
- S2: Hodgetts TJ, Mahoney PF, Russell MQ and Byers M, 2006, ABC to <C>ABC: redefining the military trauma paradigm, Emergency Medicine Journal 23(10):745 to 746, doi:10.1136/emj.2006.039610 (commentary); verified 2026-12-18.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007.

## 24. Known gaps and limitations
BCSOR:045 requires prior completion of is typed between processes or interventions, so the dependency edges inside a sequence (a plan) cannot be expressed from the sequence record; they belong on the interventions. BCSOR:001 has part is used for a plan containing intervention specifications, a mereology the relation's Entity domain fits loosely. No relation expresses "branches on".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
