---
id: BCSO:0843
label: Unmet need
module: M27
parent: Information content entity
constraints: A13, A31, A38
predicates: none
links:
  - BCSOR:103 BCSO:0188 | is about: the clinical condition or problem for which available means fall short
  - BCSOR:103 BCSO:0024 | is about: the required or desired outcome that available interventions or capabilities cannot achieve
  - BCSOR:101 BCSO:0101 | derived from: the evidence that existing interventions fail, are unavailable or are inadequate for the outcome
  - BCSOR:101 BCSO:0838 | derivation of: research questions are derived from the declared need
  - BCSOR:105 BCSO:0823 | triggers: a declared need starts hypothesis generation toward new explanations, methods or inventions
---
# BCSO:0843 Unmet need

## 1. Identity
ID BCSO:0843, label Unmet need, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 2).
Definition: "An information content entity describing a gap between a required or desired outcome and what available interventions or capabilities can achieve."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a description of a gap, asserted by an agent, with evidence and scope. The gap itself is a relation between a target outcome and current capability; the class is its description. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: non-compressible torso haemorrhage, a leading cause of potentially survivable death, for which no field intervention controls bleeding; septic shock refractory to high-dose vasopressors; a regulator's finding of "unmet medical need" for conditional approval; a capability gap in an AI system that drives a research agenda.
- Resource deficit BCSO:0057: a quality of a system lacking a resource at a time; an unmet need is a description of a gap between required outcomes and what any available means can achieve.
- Care goal BCSO:0192: the target state for one patient; an unmet need concerns what current means cannot reach, usually for a population.
- Research question BCSO:0838: specifies what to find out; the need motivates it.
- Invention BCSO:0825 (Tier 2): a proposed solution that addresses a need.
- Functional loss BCSO:0026 and Impairment BCSO:0775: describe what a patient has lost, not what interventions fail to restore.

## 4. Necessary conditions
- A required or desired outcome, stated for a population or use.
- An assessment of what available interventions or capabilities achieve.
- A gap between the two, supported by evidence. Remove the evidence of shortfall and the statement is a wish, not a need in this sense.

## 5. Required attributes
- `id`, `condition_or_problem`, `population`, `target_outcome`, `current_best_achievable` with evidence, `gap_magnitude` (burden: deaths, disability, cost), `evidence_refs[]`, `declared_by` (regulator, priority-setting partnership, organization), `date`, `scope` (A31), `status` (open, partly met, met).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0188 Clinical condition.
- is about (BCSOR:103) BCSO:0024 Outcome specification.
- derived from (BCSOR:101) BCSO:0101 Evidence set.
- derivation of (BCSOR:101) BCSO:0838 Research question.
- triggers (BCSOR:105) BCSO:0823 Hypothesis generation.

## 7. Domain profile bindings
Not warranted: unmet need is a regulatory and research-priority concept defined in legislation and guidance, with no terminology code that identifies it as a class.

## 8. Physiological exemplar
An analysis of US battlefield deaths from 2001 to 2011 judged about a quarter potentially survivable; about 90 percent of these deaths were from haemorrhage, and most of that haemorrhage was truncal, where tourniquets and direct pressure cannot reach [S3, moderate]. Non-compressible torso haemorrhage was therefore an unmet need, which motivated research on endovascular balloon occlusion and other bridging interventions. [authoring judgment]

## 9. Failure and pathophysiology
Needs are misdeclared when stated without evidence of shortfall, when they reflect commercial or advocacy interest rather than burden, when they ignore existing effective but underused interventions (an implementation gap, not an unmet need), and when they are framed by researchers rather than patients and clinicians. [authoring judgment]

## 10. Observables and measurement
Burden of the condition (incidence, mortality, disability), effectiveness and availability of current interventions, and the gap between them; regulatory tests compare a candidate with available therapy [S1, high] [S2, high].

## 11. Temporal behaviour
A need persists until interventions close the gap; it can be partly met, and can reopen when an intervention fails, is withdrawn or loses effect (resistance). [authoring judgment]

## 12. Clinical reasoning use
Question: for this condition, is the shortfall in what any available means can achieve, or in how existing means are delivered? The error from ignoring the distinction is investing in invention where the gap is implementation, or accepting poor outcomes as fixed where no adequate intervention exists. [authoring judgment]

## 13. Intervention and pharmacological evidence
In the EU, conditional marketing authorization requires that a medicine fulfil an unmet medical need, defined as a condition with no satisfactory authorized method of diagnosis, prevention or treatment, or one where the medicine offers major therapeutic advantage [Evidence: guideline] [S1, high]. FDA expedited programs use a similar concept for serious conditions not adequately addressed by available therapy [Evidence: guideline] [S2, high].

## 14. Non-biological realization
A capability gap driving a research agenda for an AI or engineering system: a required task performance that no current method achieves, documented with benchmark evidence, from which research questions and design efforts follow. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Need = ⟨condition c, population P, target outcome O*, best achievable outcome Ô = max over available interventions i of E[O | i, P], gap g = d(O*, Ô) > 0 under a declared distance, evidence E, declared by agent a at time t⟩. Need is met when some newly available i' gives d(O*, E[O | i', P]) ≤ tolerance. [authoring judgment]

## 16. Parameters and ranges
- potentially survivable battlefield deaths, US 2001 to 2011 | p_survivable_Eastridge | about 0.24 | proportion | [S3, moderate]
- haemorrhage share of potentially survivable deaths | p_haem_Eastridge | about 0.9 | proportion | [S3, moderate]

## 17. Computational realization
An `UnmetNeed` record in a research-portfolio or innovation store, linked to conditions, outcome targets and evidence. RT07 (reasoning engine) uses it to prioritize hypothesis generation and research questions; RT05 (semantic validator) refuses a need with no evidence of shortfall or no target outcome; RT11 (monitor) re-evaluates it as new interventions are validated. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0843 in its source basis, and unmet needs steer research priorities rather than consequence-bearing runtime decisions.

## 19. Executable check
`validate_unmet_need(n)` requires condition, population, target outcome, current achievable outcome with evidence and a declaring agent. It refuses a need with no evidence of shortfall, refuses a need whose gap is explained by non-use of an available effective intervention unless labelled an implementation gap, and flags a need with no review date.

## 20. Falsifier
If research priorities set from evidence-based declarations of unmet need led to no more burden reduction than priorities set without them, the class's role in steering inquiry would be unsupported.

## 21. Competency questions
- For which conditions and outcomes do available interventions fall short, and by how much?
- Is the gap one of capability or of implementation?
- Which research questions and inventions address this need?

## 22. Axiom bindings
- A13 Provenance requirement: a need traces to the evidence and agent that declared it.
- A31 Boundary-condition obligation: a need is stated for a population and outcome.
- A38 Goal plurality: needs are judged against several outcomes (survival, function, burden) that may conflict.

## 23. Source register
- S1: European Commission, 2006, Commission Regulation (EC) No 507/2006 on the conditional marketing authorisation for medicinal products for human use, Article 4(2).
- S2: US Food and Drug Administration, 2014, Guidance for industry: expedited programs for serious conditions, drugs and biologics.
- S3: Eastridge BJ et al., 2012, Death on the battlefield (2001 to 2011): implications for the future of combat casualty care, Journal of Trauma and Acute Care Surgery 73(6 Suppl 5):S431 to S437; percentages to confirm.

## 24. Known gaps and limitations
Release finding: the definition is clear; the parent is fine, though the gap is a relation between outcome and capability that the ICE describes. No relation says "addressed by" (need to invention or intervention); wanted link to Invention BCSO:0825 and Innovation pipeline BCSO:0824 via such a relation. Implementation gaps (effective interventions not used) need a distinct class or attribute; Knowledge implementation BCSO:0827 addresses them.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
