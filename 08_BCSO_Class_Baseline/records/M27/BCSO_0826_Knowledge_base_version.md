---
id: BCSO:0826
label: Knowledge base version
module: M27
parent: Information content entity
constraints: A13, A26, A33, A35
predicates: P013, P014
links:
  - BCSOR:118 BCSO:0812 | has member: the knowledge claims, with their statuses, that make up this state
  - BCSOR:101 BCSO:0813 | derived from: the knowledge update that produced this state from the prior version
  - BCSOR:031 BCSO:0109 | has provenance: who released it, when, from which prior version and by which process
  - BCSOR:060 BCSO:0182 | recorded in: the audit trail through which any earlier version can be recovered
  - BCSOR:066 BCSO:0213 | has boundary condition: the declared scope of the collection (domain, population, sources)
---
# BCSO:0826 Knowledge base version

## 1. Identity
ID BCSO:0826, label Knowledge base version, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 2).
Definition: "An identified, time-stamped state of a curated collection of knowledge claims, with declared scope and lineage to prior versions."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: an immutable snapshot. The knowledge base as a continuant changes; each version does not. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a hospital's sepsis decision-support rule base pinned to Surviving Sepsis Campaign 2016 recommendations, and its successor pinned to 2021; a release of an ontology such as this BCSO release; a model checkpoint treated as a knowledge state.
- Knowledge claim BCSO:0812: a member; the version is the whole set at one time.
- Knowledge update BCSO:0813: the change process; a version is its product.
- Guideline (BCSO:0822, Tier 2): a curated recommendation set with its own versions; a knowledge base version may include several guideline versions.
- Dataset BCSO:0474: data, not claims; a dataset version is a sibling notion.
- Audit trail BCSO:0182: records changes and events; the version is a reconstructable state.
- Provenance record BCSO:0109: metadata about the version, not the version.

## 4. Necessary conditions
- A curated collection of knowledge claims.
- A unique identifier and a time stamp.
- Declared scope and a pointer to the prior version (or a declaration that it is the first). Without the identifier, a decision cannot cite it; without lineage, change cannot be audited.

## 5. Required attributes
- `kb_id`, `version_id` (for example semantic version or content hash), `released_at` (A02), `scope`, `prior_version`, `change_summary` (claims added, revised, superseded, retracted), `released_by` and authority, `content_hash`, `member_count`, `status` (draft, released, withdrawn).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has member (BCSOR:118) BCSO:0812 Knowledge claim.
- derived from (BCSOR:101) BCSO:0813 Knowledge update: the update that produced it (the wanted link in BCSO:0813 field 24).
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: scope.

## 7. Domain profile bindings
In a W3C provenance profile, a version is a prov:Entity and lineage is prov:wasRevisionOf [S1, high]; version identifiers can follow semantic versioning in a software profile [S2, high]. Biomedical ontologies in the OBO Foundry are expected to carry version identifiers [S3, high].

## 8. Physiological exemplar
A sepsis decision-support rule base pinned to the 2016 Surviving Sepsis Campaign guideline advised an initial 30 mL/kg crystalloid bolus as a strong recommendation [S4, high]. After the 2021 guideline graded that advice weak [S5, high], a new knowledge base version was released with the revised claim and a pointer to the prior version. A 2020 decision to give a full bolus is audited against the 2016-based version in force at the time, not the 2021 one. [authoring judgment] on the decision-support scenario.

## 9. Failure and pathophysiology
Versions fail by mutation in place (the "same" version changes), by unrecorded lineage, by decisions that do not record the version used, and by partial deployment (some services on one version, some on another). Each breaks replay of decisions (P013, P014). [authoring judgment]

## 10. Observables and measurement
Version identifier and content hash (equal hashes mean identical content), member count, diff against prior version, and the fraction of logged decisions that record a resolvable version. [authoring judgment]

## 11. Temporal behaviour
Each version is created at a release time and never changes; it may be withdrawn but stays recoverable. Release cadence is set by policy or by updates (living knowledge bases release often). [authoring judgment]

## 12. Clinical reasoning use
Question: which state of knowledge did this decision use, and what has changed since? The error from ignoring the class is judging a past decision by knowledge that did not exist then, or failing to find which decisions rested on a claim later retracted. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a knowledge base version is a snapshot of claims; interventions and their evidence live in the claims it contains, not in the version.

## 14. Non-biological realization
A versioned knowledge graph release, a model checkpoint or weight snapshot with lineage to its parent run, a tagged release of a rule repository. Mapping kind: functional; TM2, since version control works the same way for claims, rules and weights. [authoring judgment]

## 15. Mathematical representation
A version V_k = ⟨id_k, t_k, scope Σ, K_k ⊆ claims, parent V_{k−1}, hash h(K_k)⟩, with K_k = U_k(K_{k−1}) for the update U_k. Lineage is a chain (or DAG for merges). A decision d records V(d); replay: evaluate d under K_{V(d)}. [authoring judgment]

## 16. Parameters and ranges
Not warranted: release cadence and size depend on each knowledge base's scope and policy, with no sourced class-level value to state.

## 17. Computational realization
An immutable `KBVersion` object held by RT03 (ontology and profile resolver), with lineage in RT06 (event-sourced state store). RT09 (assurance kernel) refuses a decision record without a resolvable version; RT12 replays decisions against the pinned version (P013) and checks version closure (P014); RT05 (semantic validator) refuses writes to a released version. [authoring judgment]

## 18. Predicate roles
- P013 ReplayValid: a pinned knowledge base version is one of the versioned inputs replay must reproduce. P013's source basis names BCSO:0182; the binding is by role. [authoring judgment]
- P014 VersionClosed: the knowledge base version material to a decision must be resolvable. P014's source basis names BCSO:0182; the binding is by role. [authoring judgment]

## 19. Executable check
`validate_kb_version(v)` requires identifier, time stamp, scope, prior version (or first-version flag), content hash and releasing authority. It refuses a released version whose content hash changes, refuses a version with no lineage, and refuses a decision record citing a version that cannot be resolved.

## 20. Falsifier
If audits of decisions made with versioned knowledge bases reconstructed the knowledge used no more accurately than audits of decisions made with unversioned, continuously edited ones, the class would add nothing.

## 21. Competency questions
- Which knowledge base version did decision D use?
- What changed between versions k and k+1?
- Which decisions used a version containing claim X before it was retracted?

## 22. Axiom bindings
- A13 Provenance requirement: each version records its origin and producing update.
- A26 Audit reconstructability: the knowledge state behind each decision is reconstructable.
- A33 No hidden semantic mutation: released versions are immutable; change produces a new version under authority.
- A35 Version provenance: the version used in a decision remains identifiable after later revisions.

## 23. Source register
- S1: Lebo T, Sahoo S and McGuinness D (eds), 2013, PROV-O: The PROV Ontology, W3C Recommendation, 30 April 2013.
- S2: Preston-Werner T, 2013, Semantic Versioning 2.0.0, semver.org.
- S3: Smith B et al., 2007, The OBO Foundry: coordinated evolution of ontologies to support biomedical data integration, Nature Biotechnology 25(11):1251 to 1255.
- S4: Rhodes A et al., 2017, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock: 2016, Critical Care Medicine 45(3):486 to 552.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: lineage to the prior version is part of the definition but cannot be a link, since a version-to-prior-version link is a self link at class level (wanted relation: revision of / revised by, as prov:wasRevisionOf). The link to Knowledge update uses BCSOR:101 derived from, whose range is an information artifact or observation act; a knowledge update is a process, so the use is a slight stretch (it is the reading BCSO:0813 asked for). No relation lets a Decision record BCSO:0184 cite the version it used; that is an attribute. P013 and P014 are bound by role, not by source basis.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
