---
id: BCSO:0300
label: Safety case
module: M19
parent: Information content entity
constraints: A10, A13, A30, A31, A35, A57
predicates: P006
links:
  - BCSOR:031 BCSO:0109 | has provenance: each claim and evidence item in the case has a provenance record
  - BCSOR:055 BCSO:0175 | reviewed by: a safety case is reviewed by an independent human reviewer before reliance
  - BCSOR:066 BCSO:0213 | has boundary condition: the case holds only for its declared scope, context and hazards
  - BCSOR:067 BCSO:0212 | has counterexample: defeaters and incidents that undermine a claim are recorded against it
  - BCSOR:032 BCSO:0104 | has uncertainty: the case states residual risk and the confidence of its arguments
---
# BCSO:0300 Safety case

## 1. Identity
ID BCSO:0300, label Safety case, module M19 Safety, Security & Adversarial Systems, RC-3.0 parent Information content entity.
RC-3.0 definition: "A structured, evidence-backed argument that a system or intervention is acceptably safe for a declared scope, context, and set of hazards."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: an argument (claims, sub-claims, reasoning) connected to evidence. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the system or intervention, the top-level safety claim, the scope, context and hazard set, the argument structure and the evidence. A clinical safety case report for a deterioration-alert system under DCB0129, and the assurance case for an infusion pump submitted to a regulator, are instances.
- Evidence set BCSO:0101: evidence without the argument; the safety case links claims to evidence by explicit reasoning (A10).
- Decision record BCSO:0184: records a decision; a safety case argues for acceptability and is revised as hazards and evidence change.
- Hazard BCSO:0288: the case must address each declared hazard; a hazard log is input to, not the same as, the case.
- Authorization BCSO:0201: an approval by an authority; the safety case is what the authority relies on.
- Safety invariant BCSO:0181: a rule; the case argues that the rules hold and that residual risk is acceptable.

## 4. Necessary conditions
- A top-level claim of acceptable safety.
- A declared scope, context and hazard set.
- An argument that links the claim to evidence. Evidence without argument, or argument without evidence, is not a safety case.

## 5. Required attributes
- `subject_ref` (system or intervention), `version` (A35), `top_claim`, `scope`, `context`, `hazard_set_ref`, `argument` (claims, strategies, assumptions, justifications), `evidence[]` with provenance (A13), `residual_risk`, `defeaters[]` and counterexamples (A30), `reviewer_ref`, `review_date`, `validity_limits` (A31).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has provenance (BCSOR:031) BCSO:0109 Provenance record: test reports, validation studies and incident data, each with origin and date.
- reviewed by (BCSOR:055) BCSO:0175 Human review: the clinical safety officer, independent assessor or regulator.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the case holds for adult emergency department use, not paediatrics; for the deployed version, not the next.
- has counterexample (BCSOR:067) BCSO:0212 Counterexample: an incident or test result that undermines a claim.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: residual risk and the confidence of each argument step.
- Incoming: Rollback BCSO:0298 is supported by it; governed deployments and high-consequence interventions link to it through BCSOR:100.

## 7. Domain profile bindings
Systems and software assurance profile: ISO/IEC/IEEE 15026-2 "assurance case" (claims, arguments and evidence) is a close match, of which a safety case is the safety-specific instance [S1, moderate]. UK defence standard Def Stan 00-56 defines a safety case as a structured argument, supported by a body of evidence, that a system is safe for a given application in a given environment, which matches the release definition closely [S2, moderate].

## 8. Physiological exemplar
No physiological structure argues for safety, so the honest instance is clinical-practice. Under the UK standards DCB0129 and DCB0160, the manufacturer and the deploying hospital of a clinical decision support system each keep a hazard log and a clinical safety case report signed by a clinical safety officer, arguing that clinical risks are reduced as low as reasonably practicable for the declared use [S3, moderate]. For a massive-haemorrhage decision aid in the emergency department, the case would argue against hazards such as a missed shock signal, including a requirement that effort is not inferred from heart rate alone [authoring judgment].

## 9. Failure and pathophysiology
Safety cases fail when they become paperwork: written to satisfy a regulator after design, with confirmation bias toward the conclusion, untested assumptions and no update after incidents. The Nimrod review found such failures in an aircraft safety case [S4, moderate]. A case also fails when used outside its declared scope (A31). [authoring judgment]

## 10. Observables and measurement
A safety case is assessed, not measured: coverage of declared hazards, traceability of each claim to evidence, freshness of evidence, open defeaters, and independent review status [S5, moderate].

## 11. Temporal behaviour
Created before deployment, revised at each change, incident or new hazard, and invalidated when its context or subject version changes. A case without a review date is stale by default. [authoring judgment]

## 12. Clinical reasoning use
Question for a hospital deploying a clinical algorithm: what is the argument that this is acceptably safe here, what evidence supports it, and what would make it wrong? The error from ignoring the class is to deploy on vendor accuracy figures with no hazard analysis for local use. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a safety case is an argument about a system, and no clinical or pharmacological intervention acts on it; its use is required by governance standards rather than tested as a treatment.

## 14. Non-biological realization
A Goal Structuring Notation argument for an aircraft system, with goals, strategies, solutions (evidence), context and assumptions [S5, moderate]. Mapping kind: identity/reuse within safety engineering; TM0 for other uses.

## 15. Mathematical representation
A directed acyclic graph G = (C ∪ E, A), with claims C, evidence E and support edges A, rooted at the top claim c0, each claim annotated with scope s, context k and confidence. The case is complete for hazard set H if every h ∈ H is addressed by some claim with a path to evidence, and valid while no unresolved defeater d attacks a claim on every supporting path to c0 [S5, moderate]. [authoring judgment]

## 16. Parameters and ranges
Not warranted: safety cases have no numeric parameters of their own; residual-risk targets belong to the hazards and the risk tolerance of the profile.

## 17. Computational realization
A versioned `SafetyCase` graph stored with provenance (A35). RT09 (assurance kernel) checks that a high-consequence deployment or action has a current, reviewed case whose scope covers the context, and blocks optimization claims otherwise (A57). RT05 (semantic validator) refuses a case with unaddressed declared hazards or claims without evidence paths, and treats evidence that fails P006 as no support. RT11 (monitor) reopens the case when an incident counterexample is recorded. [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient(E, Use, Profile): each evidence node in the case must satisfy P006 for the use the case supports; a case whose evidence fails P006 does not support its claim [S6, high]. No release predicate names this class. [authoring judgment]

## 19. Executable check
`safety_case_valid(sc, context)` refuses a case with no declared scope or hazard set, with a declared hazard that no claim addresses, with a claim that has no path to evidence, with no independent review, or used in a context outside its boundary conditions. Open defeaters return UNKNOWN validity, not valid.

## 20. Falsifier
If a deployment covered by a valid, reviewed safety case suffered harms from a declared hazard at rates above the case's residual-risk claim, the case's argument or evidence was wrong.

## 21. Competency questions
- Does this deployment have a current, reviewed safety case covering this context?
- Which declared hazards lack an evidenced claim?
- Which incidents or counterexamples undermine the case?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: claims and arguments are kept separate from the evidence that supports them.
- A13 Provenance requirement: evidence in the case carries provenance.
- A30 Counterexample obligation: the case records what would count against it.
- A31 Boundary-condition obligation: the case states its validity limits.
- A35 Version provenance: the case and its subject are versioned.
- A57 Hazard primacy: high-consequence deployment requires hazards and their handling to be argued before optimization claims.

## 23. Source register
- S1: ISO/IEC/IEEE 15026-2:2022, Systems and software engineering: systems and software assurance, Part 2: Assurance case (2nd edition; replaces the 2011 edition); clause not verified; verified 2026-12-18.
- S2: UK Ministry of Defence, Defence Standard 00-56, Safety Management Requirements for Defence Systems, issue 4, 2007, definition of safety case (page to confirm).
- S3: NHS England (formerly NHS Digital), DCB0129 Clinical Risk Management: its Application in the Manufacture of Health IT Systems, and DCB0160 Clinical Risk Management: its Application in the Deployment and Use of Health IT Systems (version and clause to confirm).
- S4: Haddon-Cave C, 2009, The Nimrod Review: an independent review into the broader issues surrounding the loss of the RAF Nimrod MR2 aircraft XV230 in Afghanistan in 2006, HC 1025, The Stationery Office (chapter to confirm).
- S5: Kelly T and Weaver R, 2004, The Goal Structuring Notation: a safety argument notation, Proceedings of the Dependable Systems and Networks 2004 Workshop on Assurance Cases.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006.

## 24. Known gaps and limitations
Finding: BCSOR has no relation from a safety case to the hazards it addresses ("addresses hazard") or to the evidence it uses ("supported by evidence"); BCSOR:029 evidence for runs from evidence to proposition, so the case's internal structure is carried in attributes. Finding: no UBSRL predicate evaluates a safety case as a whole (a "SafetyCaseValid" would sit beside P006 and P012). The heart-rate requirement in the exemplar is an authoring illustration drawn from the M05 case-test finding.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
