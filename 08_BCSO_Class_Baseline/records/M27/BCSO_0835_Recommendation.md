---
id: BCSO:0835
label: Recommendation
module: M27
parent: Information content entity
constraints: A12, A13, A16, A31, A35, A52
predicates: P006
links:
  - BCSOR:103 BCSO:0133 | is about: the action, test or intervention advised for or against
  - BCSOR:103 BCSO:0485 | is about: the population and context in which the advice applies
  - BCSOR:101 BCSO:0101 | derived from: the body of evidence, usually a systematic review, on benefits and harms
  - BCSOR:101 BCSO:0271 | derived from: the values and preferences of those affected, weighed in the evidence-to-decision step
  - BCSOR:117 BCSO:0836 | has quality: its strength, strong or conditional
  - BCSOR:032 BCSO:0104 | has uncertainty: the certainty of the evidence behind it, rated separately from strength
  - BCSOR:118 BCSO:0822 | member of: recommendations are published as members of a versioned guideline
  - BCSOR:056 BCSO:0176 | overridden by: a documented clinical decision may depart from it for an individual patient, especially when it is conditional
---
# BCSO:0835 Recommendation

## 1. Identity
ID BCSO:0835, label Recommendation, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 2).
Definition: "An information content entity advising for or against an action in a specified population and context, derived from evidence, values and resource considerations."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity with directive content (advice), a direction (for or against), a scope and a strength. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: "For adults with septic shock, we recommend norepinephrine as the first-line vasopressor"; "we recommend an initial target mean arterial pressure of 65 mmHg"; a recommendation to give tranexamic acid within 3 hours to bleeding trauma patients; an AI system's advisory output carrying its evidence base and certainty.
- Guideline BCSO:0822 (Tier 2): the curated set; a recommendation is one member.
- Knowledge claim BCSO:0812: asserts what is the case (tranexamic acid reduces bleeding death); a recommendation advises what to do, and also depends on values and resources.
- Decision rule BCSO:0273 and Policy BCSO:0179: binding or executable rules; a recommendation advises and may be departed from with reasons. A recommendation becomes a rule only when an authority adopts it (Knowledge implementation BCSO:0827).
- Order BCSO:0194: a directive for one patient; a recommendation is for a population.
- Indication BCSO:0404: the condition that makes an intervention appropriate; a recommendation is the graded advice that may state the indication.
- Alert BCSO:0373: a time-bound notification to act now; it may cite a recommendation.

## 4. Necessary conditions
- An action and a direction (for or against).
- A specified population and context (remove it and the advice has no scope).
- A derivation from evidence together with values and resource considerations; advice from opinion alone is expert opinion, which GRADE handles as very low certainty evidence, not a separate kind. [authoring judgment]

## 5. Required attributes
- `id`, `text`, `action_ref`, `direction` (for, against), `population` and `setting`, `comparator`, `strength` (strong, conditional), `certainty_of_evidence` (high, moderate, low, very low), `evidence_refs[]` (systematic review), `values_and_preferences` statement, `resource_considerations`, `guideline_ref` and version, `issued` and `review_due` dates, `remarks` (implementation, subgroup notes).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0133 Intervention.
- is about (BCSOR:103) BCSO:0485 Target population.
- derived from (BCSOR:101) BCSO:0101 Evidence set.
- derived from (BCSOR:101) BCSO:0271 Preference.
- has quality (BCSOR:117) BCSO:0836 Recommendation strength.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty (certainty of evidence).
- member of (BCSOR:118) BCSO:0822 Guideline.
- overridden by (BCSOR:056) BCSO:0176 Override.

## 7. Domain profile bindings
Not warranted: recommendations are identified within each guideline's own numbering, and no shared terminology code identifies a recommendation as a class.

## 8. Physiological exemplar
The Surviving Sepsis Campaign 2021 recommends, for adults with septic shock on vasopressors, an initial target mean arterial pressure of 65 mmHg over higher targets (strong recommendation, moderate-quality evidence), and recommends norepinephrine as first-line vasopressor (strong recommendation) [S3, moderate]. Each recommendation names population (adults with septic shock), action (norepinephrine, MAP target), comparator (other vasopressors, higher targets), direction, strength and certainty, which is the structure this class requires.

## 9. Failure and pathophysiology
Recommendations fail when evidence is misread or outdated, when panels have conflicts of interest, when strength is not justified by the balance of effects and certainty (strong recommendations on low-certainty evidence outside the recognized paradigmatic situations), when scope is too broad for the evidence, and when they are applied as rigid rules to patients outside the population [S2, moderate] [S5, high]. Recommendations based on surrogate outcomes can mislead when the surrogate does not track patient outcomes. [authoring judgment]

## 10. Observables and measurement
Direction, strength and certainty are stated in the guideline text; trustworthiness of the development process is appraised against standards such as those of the Institute of Medicine [S5, high]. Adherence to a recommendation in practice is measured by audit (proportion of eligible patients who received the advised action). [authoring judgment]

## 11. Temporal behaviour
Issued at a date, valid until reviewed or superseded; living guidelines update individual recommendations as evidence arrives. Recommendations age as evidence and practice change. [authoring judgment]

## 12. Clinical reasoning use
Question: what is the advised action for a patient like this one, how firmly, and on what evidence? The error from ignoring the class's structure is treating every guideline sentence as equally binding, so that conditional advice is followed where values or context argue otherwise, or strong advice is ignored [S2, moderate].

## 13. Intervention and pharmacological evidence
Norepinephrine as first-line vasopressor and an initial MAP target of 65 mmHg in septic shock are guideline recommendations resting on randomized trials and meta-analyses [Evidence: guideline] [S3, moderate]. The GRADE approach separates certainty of evidence from strength of recommendation and has been adopted by many guideline organizations [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
An advisory output of an AI agent that names the action, the scope in which it applies, its supporting evidence and certainty, and how strongly it is advised, so that a human or a downstream policy can accept, adapt or override it. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Rec = ⟨action a, direction d ∈ {for, against}, population P, context C, comparator c, strength s ∈ {strong, conditional}, certainty q ∈ {high, moderate, low, very low}, evidence E, values V, resources R, version v, valid interval [t_issue, t_review]⟩. Applicable(Rec, patient, t) iff patient ∈ P, context ∈ C and t ∈ [t_issue, t_review]. [authoring judgment]

## 16. Parameters and ranges
- initial mean arterial pressure target recommended in septic shock | MAP_target_SSC | 65 | mmHg | [S3, moderate]
- strength levels in GRADE | s_levels | 2 (strong, conditional) | categories | [S1, high]
- certainty levels in GRADE | q_levels | 4 (high, moderate, low, very low) | categories | [S1, high]

## 17. Computational realization
A `Recommendation` record in a versioned guideline store, read by RT08 (planner) when proposing actions and by RT05 (semantic validator), which refuses a recommendation without population, direction, strength and evidence links. RT09 (assurance kernel) may allow a strong recommendation to set a default action, while a conditional one only produces a suggestion that needs human review; departures are recorded as overrides in RT06 (event-sourced state store). [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient: when a recommendation supports a proposed action, P006 checks that its evidence set is current, in scope for the patient and adequately certain for the use. P006 names Evidence set BCSO:0101, not BCSO:0835; the binding is by role. [authoring judgment]

## 19. Executable check
`validate_recommendation(r)` requires action, direction, population, strength, certainty and at least one evidence reference. It refuses a recommendation with no population or context, refuses a strength without a certainty rating, refuses application to a patient outside the declared population without an explicit override, and flags a recommendation past its review date.

## 20. Falsifier
If guideline users followed strong and conditional recommendations to the same degree and patient outcomes were unaffected by whether recommendations stated population, strength and certainty, the structured fields of this class would do no work.

## 21. Competency questions
- Which recommendation applies to this patient, in which guideline version?
- How strong is it, and how certain is the evidence behind it?
- Was it followed, and if not, who overrode it and why?

## 22. Axiom bindings
- A12 Uncertainty explicitness: the certainty of evidence is stated with each recommendation.
- A13 Provenance requirement: each recommendation traces to its evidence, panel and guideline version.
- A16 Intervention rationale: an action advised by a recommendation carries that rationale.
- A31 Boundary-condition obligation: population and context bound where the advice applies.
- A35 Version provenance: recommendations are versioned within guidelines.
- A52 Value plurality: values and preferences enter the recommendation explicitly.

## 23. Source register
- S1: Guyatt GH et al., 2008, GRADE: an emerging consensus on rating quality of evidence and strength of recommendations, BMJ 336(7650):924 to 926.
- S2: Andrews J et al., 2013, GRADE guidelines: 14. Going from evidence to recommendations: the significance and presentation of recommendations, Journal of Clinical Epidemiology 66(7):719 to 725.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143; recommendation strength and certainty wording to confirm.
- S4: Alonso-Coello P et al., 2016, GRADE Evidence to Decision (EtD) frameworks: a systematic and transparent approach to making well informed healthcare choices. 1: Introduction, BMJ 353:i2016.
- S5: Institute of Medicine, 2011, Clinical Practice Guidelines We Can Trust, National Academies Press.

## 24. Known gaps and limitations
Release finding: the definition is good, but recommendations also exist outside health (policy, engineering standards), where "population" is a set of systems or users; the record keeps the health reading. Values and resource considerations are derived inputs; resource use is a Quality (Cost BCSO:0487), which BCSOR:101 derived from cannot target. The evidence-to-decision framework [S4, moderate] structures these inputs but has no class. No relation states "advises" (recommendation to action with direction); BCSOR:103 is about loses the direction, which is carried as an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
