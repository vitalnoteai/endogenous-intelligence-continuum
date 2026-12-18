---
id: BCSO:0822
label: Guideline
module: M27
parent: Information content entity
constraints: A13, A31, A35, A51
predicates: none
links:
  - BCSOR:118 BCSO:0835 | has member: the graded recommendations the guideline contains
  - BCSOR:101 BCSO:0101 | derived from: the systematically reviewed evidence on which the recommendations rest
  - BCSOR:066 BCSO:0213 | has boundary condition: the declared scope (population, setting, condition, resources) in which it applies
  - BCSOR:031 BCSO:0109 | has provenance: development process, panel, conflict-of-interest declarations, dates and version
  - BCSOR:053 BCSO:0174 | authorized by: the issuing or endorsing body
  - BCSOR:101 BCSO:0179 | derivation of: institutional policies, protocols and order sets are derived from the guideline
---
# BCSO:0822 Guideline

## 1. Identity
ID BCSO:0822, label Guideline, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 2).
Definition: "An information content entity comprising a curated, versioned set of recommendations produced by a declared development process for a defined scope."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a versioned document or structured bundle whose members are recommendations. It is not the practice it guides and not the policy an institution adopts from it. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: Surviving Sepsis Campaign guidelines 2016 and 2021 (two versions); a national guideline on major trauma; a structured, computable guideline in a decision-support system.
- Recommendation (BCSO:0835, Tier 2): one member; the guideline is the curated, versioned set.
- Policy BCSO:0179: binding within an organization; a guideline advises and is adopted into policy by a local authority.
- Care plan BCSO:0193: for one patient.
- Intervention protocol (BCSO:0418, Tier 2): a plan specification for delivering one intervention; may be derived from a guideline.
- Systematic review (BCSO:0841, Tier 2): synthesizes evidence; a guideline adds values, resources and judgment to reach recommendations.
- Knowledge base version (BCSO:0826, Tier 2): a snapshot of claims; a guideline version is one kind of curated snapshot with recommendations rather than claims.

## 4. Necessary conditions
- A set of recommendations.
- A declared development process (how evidence was gathered and judged, who decided).
- A defined scope and a version identity. Without the process it is opinion; without scope and version it cannot be applied or cited reproducibly.

## 5. Required attributes
- `guideline_id`, `title`, `issuer`, `version` and `published_at`, `supersedes`, `scope` (population, setting, conditions, exclusions), `development_method` (for example GRADE), `panel` and conflict-of-interest declarations, `evidence_refs[]`, `recommendations[]` with strength and certainty, `review_due` or living-update policy, `endorsements[]`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has member (BCSOR:118) BCSO:0835 Recommendation.
- derived from (BCSOR:101) BCSO:0101 Evidence set.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: scope.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- authorized by (BCSOR:053) BCSO:0174 Authority: issuing body.
- derivation of (BCSOR:101) BCSO:0179 Policy: local policies derived from it.

## 7. Domain profile bindings
Computable guideline content binds to HL7 FHIR Clinical Practice Guidelines (CPG-on-FHIR) in a health-informatics profile; guideline reporting and quality appraisal bind to AGREE II [S3, high]. [authoring judgment] on the FHIR binding, whose page is not cited here.

## 8. Physiological exemplar
Surviving Sepsis Campaign. The 2016 version recommended at least 30 mL/kg of intravenous crystalloid within the first 3 hours for sepsis-induced hypoperfusion as a strong recommendation on low-quality evidence [S4, high]; the 2021 version kept the volume but graded it as a weak recommendation on low-quality evidence, and recommended an initial mean arterial pressure target of 65 mmHg and norepinephrine as first-line vasopressor [S5, high]. The same scope, a new version, and a changed strength for one member: the guideline's identity is the versioned set, not any one recommendation. Strong and weak are GRADE strength grades [S2, high].

## 9. Failure and pathophysiology
Guidelines fail by going stale, by scope creep (applied to populations not covered), by opaque development or conflicts of interest, by recommendations stronger than the evidence, and by conflicting guidelines on the same question. Standards for trustworthy guidelines address these: systematic review, management of conflicts, explicit links from evidence to recommendation, external review and updating [S1, high]. [authoring judgment] on conflict between guidelines.

## 10. Observables and measurement
Methodological quality is appraised with AGREE II's 23 items in six domains [S3, high]. Currency: time since publication and since last surveillance. Uptake is measured by adherence to member recommendations in practice. [authoring judgment] on currency and uptake metrics.

## 11. Temporal behaviour
Versioned: each edition has a publication date and supersedes the previous; the Surviving Sepsis Campaign issued editions in 2016 and 2021 [S4, high] [S5, high]. Living guidelines update individual recommendations continuously when surveillance finds material evidence. Decisions must cite the version in force. [authoring judgment]

## 12. Clinical reasoning use
Question: what does current codified practice advise for this population and setting, how strongly, on what evidence, and which version? The error from ignoring the class is citing a recommendation without its version and strength, for example treating the 2016 strong fluid recommendation as still strong. [S5, high]

## 13. Intervention and pharmacological evidence
In adults with septic shock, norepinephrine is recommended as first-line vasopressor and an initial mean arterial pressure target of 65 mmHg is recommended [Evidence: guideline] [S5, high]. A guideline is evidence about recommendations, not primary evidence about interventions. [authoring judgment]

## 14. Non-biological realization
A versioned policy bundle governing an AI agent's behaviour: a signed, scoped set of rules or a constitution with a development log, release number and change history, from which deployment configurations are derived. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Guideline G = ⟨id, version v, scope Σ, method M, R = {r_1..r_k}, E, prov, t_pub, supersedes⟩, where each r_j = ⟨action, population ⊆ Σ, direction, strength, certainty, E_j ⊆ E⟩. Applicability to case x: applies(r_j, x) ⇔ x ∈ population(r_j) ∧ v current at t. [authoring judgment]

## 16. Parameters and ranges
- initial crystalloid volume for sepsis-induced hypoperfusion | V_cryst_SSC | 30 | mL/kg within 3 h | [S5, high]
- mean arterial pressure target for titration in septic shock | MAP_target | 65 | mmHg | [S5, high]
- AGREE II appraisal items | n_AGREE | 23 | items | [S3, high]

## 17. Computational realization
A `Guideline` record in RT03 (ontology and profile resolver) with members as `Recommendation` records, each versioned. RT05 (semantic validator) refuses a recommendation reference without guideline version; RT08 (planner) reads applicable recommendations when proposing actions; RT09 (assurance kernel) refuses actions justified by a superseded version; RT12 replays which version a decision used. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0822 in its source basis; a guideline enters predicates through the recommendations and evidence it carries, checked by P006 and P018.

## 19. Executable check
`validate_guideline(g)` requires issuer, version, publication date, scope, development method and at least one recommendation with strength and certainty. It refuses a guideline with no declared method or no version, refuses a recommendation whose population lies outside the guideline's scope, and refuses use of a superseded version as current.

## 20. Falsifier
If practice guided by versioned guidelines with declared development processes showed no better outcomes or adherence to evidence than practice guided by undeclared expert opinion, the class's distinguishing conditions would not matter.

## 21. Competency questions
- Which version of which guideline was in force when this decision was made?
- What does it recommend for this population, how strongly and on what certainty?
- What changed between two versions?

## 22. Axiom bindings
- A13 Provenance requirement: the development process, panel and evidence are traceable.
- A31 Boundary-condition obligation: the guideline declares its scope.
- A35 Version provenance: the version used in a decision is identifiable.
- A51 Decision objective explicitness: recommendations weigh named benefits, harms and values.

## 23. Source register
- S1: Institute of Medicine, 2011, Clinical Practice Guidelines We Can Trust, National Academies Press, Washington DC.
- S2: Guyatt GH et al., 2008, GRADE: an emerging consensus on rating quality of evidence and strength of recommendations, BMJ 336(7650):924 to 926.
- S3: Brouwers MC et al., 2010, AGREE II: advancing guideline development, reporting and evaluation in health care, Canadian Medical Association Journal 182(18):E839 to E842.
- S4: Rhodes A et al., 2017, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock: 2016, Critical Care Medicine 45(3):486 to 552.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: the definition says "produced by a declared development process" but does not require an evidence review; the IOM standard does [S1, high]. A profile may want that stricter reading. There is no "supersedes" relation, so version succession is an attribute (wanted relation: supersedes / superseded by). Local adoption into policy uses BCSOR:101 derivation of; the domain range fits (information artifact to information artifact). Recommendation strength (BCSO:0836) is a member-level quality, not a guideline quality.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
