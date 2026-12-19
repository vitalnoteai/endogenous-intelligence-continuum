---
id: BCSO:0176
label: Override
module: M11
parent: Process
constraints: A18, A26, A32, A33
predicates: none
links:
  - BCSOR:053 BCSO:0174 | an override is valid only under authority that covers departing from the default
  - BCSOR:054 BCSO:0172 | an override is performed by a named agent
  - BCSOR:040 BCSO:0140 | an override is justified by an explicit rationale
  - BCSOR:018 BCSO:0181 | constrained by: an override may not breach a safety invariant except under a modeled emergency rule
  - BCSOR:060 BCSO:0184 | the override, its rationale and the overridden default are recorded in a decision record
  - BCSOR:044 BCSO:0175 | follows: an override often follows a human review of the recommendation it departs from
---
# BCSO:0176 Override

## 1. Identity
ID BCSO:0176, label Override, module M11 Governance & Workflow, RC-3.0 parent Process.
RC-3.0 definition: "Authorized action that departs from a recommendation, default rule, or automated decision while preserving rationale and provenance."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: an act by an agent that replaces a default outcome with a different one. Parent Process fits. Because the definition builds in authorization and preserved provenance, the class covers only legitimate, documented departures (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance has a default (recommendation, rule output or automated decision), a different chosen outcome, an authorized agent, and a recorded rationale. Examples: a clinician proceeds with a drug despite an interaction alert because the benefit outweighs the risk; a surgeon takes a haemodynamically unstable patient to theatre without the CT the pathway recommends.
- Human review BCSO:0175: may approve, so it need not depart from anything. Test: is the outcome different from the default?
- Escalation BCSO:0177: moves the decision to someone else; an override keeps it and changes it.
- Policy exception under an emergency rule (see Safety invariant BCSO:0181): an emergency rule is a pre-modeled alternative path, whereas an override is a case-level departure. Test: was the alternative written into the rule beforehand?
- Unauthorized deviation: not an Override under the release definition; it has no BCSO class (field 24).

## 4. Necessary conditions
- An identifiable default that was departed from.
- Authority for the agent to depart from that default.
- A recorded rationale and provenance. Remove either and, by the release definition, it is not an Override.
- The override does not breach a hard safety invariant or hard contraindication unless an explicit exception rule applies (A18, A32).

## 5. Required attributes
- `default_ref` (recommendation, rule, automated decision), `chosen_action`, `agent_ref`, `authority_ref`, `rationale` (structured reason plus free text), `evidence_refs[]`, `time` (A02), `reversible` (boolean).

## 6. Connections
- is_a Process (release parent, upper level).
- authorized by (BCSOR:053) BCSO:0174 Authority: the prescriber's authority to accept the alert risk.
- performed by (BCSOR:054) BCSO:0172 Agent: the named clinician.
- justified by (BCSOR:040) BCSO:0140 Intervention rationale: "patient haemodynamically unstable; CT would delay haemorrhage control".
- constrained by (BCSOR:018) BCSO:0181 Safety invariant: no override permits ABO-incompatible red cells.
- recorded in (BCSOR:060) BCSO:0184 Decision record: default, choice, rationale, authority.
- follows (BCSOR:044) BCSO:0175 Human review: the clinician reviews the alert, then overrides it.

## 7. Domain profile bindings
Not warranted: there is no clean terminology code for an override as a governance act; EHR vendors record alert override reasons in local value sets that differ between systems.

## 8. Physiological exemplar
Not warranted: overriding is a governance act with no physiological counterpart; the clinical decision-support example is given in fields 9 and 12.

## 9. Failure and pathophysiology
Drug-safety alerts in computerized order entry are overridden in a large proportion of cases, reported at 49 to 96 percent across studies, mostly because many alerts are of low clinical value; alert fatigue then leads to clinically important alerts being overridden too [S1, moderate]. The opposite failure is a system that cannot be overridden when the default is wrong for the patient, forcing workarounds that leave no record. Both are worse than a documented override path. [authoring judgment]

## 10. Observables and measurement
Override rate per alert type (proportion), proportion of overrides with a structured reason, and proportion of overrides later judged appropriate on review are measurable from logs [S1, moderate]. Override rate alone does not show whether overrides are good or bad.

## 11. Temporal behaviour
Not warranted: an override is a single dated act whose timing is captured by its time attribute; persistence of its effect belongs to the action it substitutes.

## 12. Clinical reasoning use
Question: did the team depart from the default, why, and on whose authority? In a haemorrhaging patient a pathway may recommend CT before theatre; ATLS teaches that a patient not responding to resuscitation with ongoing haemorrhage needs definitive control rather than further imaging [S2, high]. Recording this as an override with a rationale preserves the reasoning for review and for audit of the pathway itself. [authoring judgment]

## 13. Intervention and pharmacological evidence
Reducing low-value alerts and tiering alerts by severity are recommended to reduce inappropriate overrides; the supporting evidence is largely observational [Evidence: observational] [S1, moderate].

## 14. Non-biological realization
An operator forcing a protection relay out of service for maintenance with a logged permit, or an engineer merging past a failing non-blocking test with a recorded justification. Mapping kind: functional; TM2 for workflow design. [authoring judgment]

## 15. Mathematical representation
An override is a tuple ω = (d, a*, g, α, r, t) with default d, chosen action a* ≠ d, agent g, authority α, rationale r and time t. Admissibility: ActionAdmissible(a*, Z_t) must still hold, with the safety and hard-contraindication terms evaluated as for any action; only the recommendation is set aside, not the admissibility check.

## 16. Parameters and ranges
- drug-safety alert override rate reported across studies | p_override | 0.49 to 0.96 | proportion of alerts | [S1, moderate]

## 17. Computational realization
An `Override` event emitted when RT10 executes an action different from the recommendation RT08 (planner) or a rule produced. RT09 (assurance kernel) still evaluates P007 on the chosen action; an override cannot bypass hard invariants unless an explicit exception rule applies. RT06 stores default, choice, rationale and authority together, and RT12 can replay both paths. RT11 can raise a follow-up obligation for overrides in high-consequence classes. [authoring judgment]

## 18. Predicate roles
No release predicate names Override in its source basis. The overriding action is the argument a of P007 ActionAdmissible, which an override does not suspend, and replay of an override is checked by P013 ReplayValid [S3, high].

## 19. Executable check
`record_override(event)` refuses an override with no identifiable default, no rationale, or no authority covering the action class; refuses an override whose chosen action violates a hard safety invariant or hard contraindication without a named exception rule; and refuses edits to the rationale after the action executed except as an appended amendment.

## 20. Falsifier
If overrides recorded with structured rationale and authority were no more often judged appropriate on retrospective review, and no more useful for refining the default rule, than unrecorded deviations, the provenance requirement in the definition would add burden without benefit.

## 21. Competency questions
- Which recommendations were overridden, by whom, and why?
- Did any override breach a safety invariant without an emergency rule?
- Which default rules are overridden so often that the rule itself should be revised?

## 22. Axiom bindings
- A18 Contraindication precedence: an override does not lift a hard contraindication unless an authorized exception rule applies.
- A26 Audit reconstructability: overrides, actors and times are reconstructable.
- A32 Safety priority: safety invariants dominate; an override is not a route around them.
- A33 No hidden semantic mutation: a departure from an automated decision is made visibly, with provenance, not silently.

## 23. Source register
- S1: van der Sijs H, Aarts J, Vulto A and Berg M, 2006, Overriding of drug safety alerts in computerized physician order entry, Journal of the American Medical Informatics Association 13(2):138 to 147.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock, response to initial resuscitation; page not verified; verified 2026-12-18.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007, P013.

## 24. Known gaps and limitations
Finding for the RC-2.2 core, carried into RC-3.0: authorization and preserved provenance are part of the definition, so an undocumented or unauthorized departure from a default is not an Override and has no class in BCSO; a runtime needs a class (or a status on this one) for detected unauthorized deviations so they can be escalated rather than silently dropped. BCSOR:056 overridden by points from the recommendation to an agent, role, policy or authority, not to the override process, so a recommendation cannot point at this class with it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
