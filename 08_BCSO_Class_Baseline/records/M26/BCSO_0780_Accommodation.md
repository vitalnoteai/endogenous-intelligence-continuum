---
id: BCSO:0780
label: Accommodation
module: M26
parent: BCSO:0133
constraints: A16, A17, A37, A52, A53
predicates: none
links:
  - BCSOR:039 BCSO:0782 | an accommodation targets a barrier for removal or reduction
  - BCSOR:039 BCSO:0786 | an accommodation targets the context by adding a facilitator
  - BCSOR:039 BCSO:0776 | the intended effect is a smaller participation restriction (and a smaller performance-level activity limitation)
  - BCSOR:041 BCSO:0775 | an accommodation requires as precondition a declared impairment of the agent it is made for
  - BCSOR:059 BCSO:0179 | governed by: reasonable accommodation is governed by law and organizational policy
  - BCSOR:018 BCSO:0487 | constrained by: a reasonable accommodation is limited to modifications that do not impose a disproportionate or undue burden
---
# BCSO:0780 Accommodation

## 1. Identity
ID BCSO:0780, label Accommodation, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0133 Intervention. Tier 2.
Definition (RC-3.0 additions): "An intervention that modifies contextual factors to remove barriers or add facilitators so that an agent with an impairment can function and participate."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A deliberate process acting on the context of an agent rather than on the agent's body or mechanisms. Parent Intervention fits. The UN CRPD defines reasonable accommodation as necessary and appropriate modification and adjustments, not imposing a disproportionate or undue burden, to ensure persons with disabilities enjoy rights on an equal basis with others [S1, high]. The class is broader than the legal notion: it covers any modification of contextual factors for a person with an impairment. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the impairment, the barrier removed or facilitator added, and the function or role served. Examples: a seated dispatch role and a stool at the workstation for an amputee; a ramp; screen-reader software; flexible hours for fatigue after critical illness.
- Rehabilitation BCSO:0159: restores function or participation by changing the person (training, therapy). Test: accommodation changes the context and leaves the agent's capacity unchanged.
- Compensation BCSO:0065: an internal process of the system. Test: accommodation is external and deliberate.
- Function substitution BCSO:0403: an external system performs a function the host cannot sustain. Test: accommodation lets the agent perform the role itself.
- Corrective intervention BCSO:0135: acts on the mechanism of the condition. Test: accommodation does not aim at the condition at all.
- Population-level intervention BCSO:0792: changes the environment for a whole population (accessibility law, universal design). Test: accommodation is made for an individual agent with a known impairment.

## 4. Necessary conditions
- An agent with a declared impairment.
- A change to one or more contextual factors (barrier removed or facilitator added).
- An intended improvement in functioning or participation. Remove the change to the context and it is rehabilitation or treatment, not accommodation.

## 5. Required attributes
- `agent_ref`, `impairment_ref`, `barrier_refs[]` or `facilitator_refs[]`, `function_or_role_ref`, `provider` (employer, school, service), `cost`, `burden_assessment`, `start`, `review_date`, `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0133 Intervention (RC-3.0 parent).
- targets (BCSOR:039) BCSO:0782 Barrier: removing a step.
- targets (BCSOR:039) BCSO:0786 Facilitator: providing a prosthesis-compatible workstation.
- targets (BCSOR:039) BCSO:0776 Participation restriction: return to work.
- requires precondition (BCSOR:041) BCSO:0775 Impairment: loss of lower-limb structure.
- governed by (BCSOR:059) BCSO:0179 Policy: CRPD and national disability law, employer policy.
- constrained by (BCSOR:018) BCSO:0487 Cost: the undue burden limit.

## 7. Domain profile bindings
ICF profile: the targets are environmental factor e codes (for example e120, e150, e155) with barrier and facilitator qualifiers [S2, high]. Assistive products supplied as accommodations can be classified with ISO 9999, Assistive products, classification and terminology [S3, moderate].

## 8. Physiological exemplar
Seven months after haemorrhagic shock and below-knee amputation, the employer moves the worker to a seated dispatch role and installs a sit-stand workstation; walking capacity is unchanged, but participation in employment (d850) is restored [S2, high]. [authoring judgment]

## 9. Failure and pathophysiology
Accommodations fail when they target the wrong barrier, are withdrawn, are refused as an undue burden, or create new barriers (a role that isolates the person). Reasoning failures: treating accommodation as a substitute for rehabilitation the person could still benefit from, or the reverse [S4, high]. [authoring judgment]

## 10. Observables and measurement
Change in ICF performance qualifiers or participation (return to work, hours) before and after the accommodation, with capacity unchanged [S2, high]; cost and time to implement. [authoring judgment]

## 11. Temporal behaviour
Effect begins when the change is in place (immediately for a ramp, weeks for training on assistive technology) and lasts while it is maintained; needs change, so accommodations are reviewed. [authoring judgment]

## 12. Clinical reasoning use
Question: can the context be changed so that this person functions and participates despite an impairment that will not improve further? Ignoring the class keeps a person in futile therapy or out of work [S4, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Reasonable accommodation is a legal duty under the CRPD; denial of reasonable accommodation is discrimination (Articles 2 and 5) [Evidence: guideline] [S1, high]. Workplace accommodation and environmental modification are recommended to improve participation [Evidence: expert consensus] [S4, high]. No pharmacological evidence applies: accommodation acts on the context, not on the condition.

## 14. Non-biological realization
Interface adapters, tool provisioning, input reformatting or workflow redesign around a known model limitation: giving a model with weak arithmetic a calculator tool, or routing scanned inputs through OCR. The model is unchanged. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
An accommodation is an operator A: E → E' on the agent's environment with A changing a set of contextual factors C_A, such that p(a, f, E') > p(a, f, E) for the target function or role f, while capacity p(a, f, E_0) is unchanged. Admissibility: cost(A) ≤ B_undue, a declared burden limit [S1, high].

## 16. Parameters and ranges
Not warranted: accommodations are individual and context-specific, so no class-level number exists; costs and effects belong to the specific accommodation.

## 17. Computational realization
An `Accommodation` intervention record with target contextual factors and the served function. RT08 (planner) proposes accommodations for barriers when impairment has plateaued; RT09 (assurance kernel) checks that it is authorized and within the burden constraint; RT11 (monitor) verifies the expected performance change and flags withdrawal. [authoring judgment]

## 18. Predicate roles
No predicate names Accommodation. As an intervention it is evaluated by P007 ActionAdmissible (authority, preconditions, resources), and its rationale is linked to a barrier rather than a disease mechanism, so P018 MechanismMatched is satisfied by a policy relation (barrier to participation) rather than a pathophysiological one [S5, high]. [authoring judgment]

## 19. Executable check
`validate_accommodation(x)` refuses one with no target contextual factor, refuses one that changes the agent's own body or mechanism (that is treatment or rehabilitation), refuses one with no declared impairment, and refuses an expected benefit with no named function or role.

## 20. Falsifier
If accommodations that removed a recorded barrier did not change performance or participation in the named function while capacity stayed the same, the class as an environmental route to function would be wrong in that case.

## 21. Competency questions
- Which barriers to this person's work or daily life could be removed, and which facilitators added?
- Is the accommodation within the burden limit, and who must authorize it?
- Did performance improve after the accommodation while capacity stayed the same?

## 22. Axiom bindings
- A16 Intervention rationale: an accommodation names the barrier and the function it serves.
- A17 Precondition enforcement: it requires a declared impairment and authorization.
- A37 Multi-scale consistency: it acts at individual scale; population-level change is a different class.
- A52 Value plurality: the agent's own goals decide which roles are served.
- A53 Scale binding: the context changed (workplace, home) is stated.

## 23. Source register
- S1: United Nations, 2006, Convention on the Rights of Persons with Disabilities, Article 2 (definition of reasonable accommodation) and Article 5.
- S2: World Health Organization, 2001, International Classification of Functioning, Disability and Health (ICF), Geneva: WHO; environmental factors (page to confirm).
- S3: International Organization for Standardization, ISO 9999, Assistive products, classification and terminology (current edition to confirm).
- S4: World Health Organization and World Bank, 2011, World Report on Disability, Geneva: WHO.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P018.

## 24. Known gaps and limitations
The definition requires an impairment; the CRPD and practice also accommodate activity limitations without an identified impairment (chronic fatigue, pain), which the class excludes. The undue burden constraint is on the provider, not the agent; BCSOR:018 to Cost BCSO:0487 (Tier 2) carries it loosely. Distinction from Rehabilitation BCSO:0159 is clean, but no relation links the two; wished relation "complements". BCSOR:126 counteracts does not fit: an accommodation does not oppose a mechanism.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
