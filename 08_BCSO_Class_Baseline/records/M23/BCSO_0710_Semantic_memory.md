---
id: BCSO:0710
label: Semantic memory
module: M23
parent: BCSO:0697
constraints: A35, A44, A53
predicates: none
links:
  - BCSOR:004 BCSO:0308 | has function: the system realizes the cognitive function of storing and using general knowledge of facts and concepts
  - BCSOR:025 BCSO:0386 | in clinicians, semantic memory holds the knowledge that is organized as condition schemas (illness scripts)
  - BCSOR:019 BCSO:0348 | perturbed by: anterior temporal lobe degeneration erodes semantic memory selectively (semantic dementia)
  - BCSOR:064 BCSO:0826 | maps to: a curated, versioned knowledge base is the artifact counterpart of semantic memory (heuristic)
---
# BCSO:0710 Semantic memory

## 1. Identity
ID BCSO:0710, label Semantic memory, module M23 Cognition & Learning, parent BCSO:0697 Memory system. Tier 2, RC-3.0 draft addition.
Definition: "A declarative memory system storing general, context-independent knowledge of facts, concepts and their relations."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A functional subsystem (distributed cortical networks with an anterior temporal hub in humans; model weights or a knowledge graph in machines). Parent Memory system fits. The facts and concepts are its contents, not the system. [authoring judgment]

## 3. Scope and distinctions
An instance needs a bearer subsystem, stored knowledge that is general (not tied to the episode of learning), declarative (can be stated or recognized), and organized by concepts and relations. Knowing that noradrenaline is an alpha-1 agonist, without remembering when one learned it; a clinician's illness script for septic shock [S1, moderate]; facts recoverable from a language model's weights [S2, moderate] are instances.
- Episodic memory BCSO:0685: specific experienced events with time and place. Test: can the person state the fact without recalling when or where they learned it? Then semantic [S3, high].
- Procedural memory BCSO:0704: nondeclarative, expressed in performance.
- Knowledge claim BCSO:0812 and Knowledge base version BCSO:0826: explicit artifacts with provenance; semantic memory holds knowledge without per-item provenance, which is why recalled facts need checking.
- Condition schema BCSO:0386: a structured information artifact; in a person's head, its content is held in semantic memory.

## 4. Necessary conditions
- Declarative content (stateable or recognizable). Skills shown only in performance are procedural.
- Generality: the content is detached from the episode of acquisition. Content bound to a specific time and place is episodic.
- Conceptual organization (categories, relations). An unstructured list of items held for seconds is working memory.

## 5. Required attributes
- `bearer_subsystem`, `scale` (region, person, team, model) (A53).
- `domain` (what knowledge), `assessment_procedure` (naming, word-picture matching, category fluency) (A44).
- For artifacts mapped to it: `version` and `source` (A35).

## 6. Connections
- is_a BCSO:0697 Memory system.
- has function (BCSOR:004) BCSO:0308 Cognitive function.
- contributes to (BCSOR:025) BCSO:0386 Condition schema: illness scripts.
- perturbed by (BCSOR:019) BCSO:0348 Degeneration: semantic dementia.
- maps to (BCSOR:064) BCSO:0826 Knowledge base version.

## 7. Domain profile bindings
Not warranted: semantic memory is assessed with neuropsychological tests, but no domain profile in this release binds those tests, and the class also covers machine knowledge stores.

## 8. Physiological exemplar
Tulving distinguished semantic from episodic memory as knowledge of the world independent of personal experience [S3, high]. Patients with selective impairment of semantic memory lost knowledge of objects and words while day-to-day episodic memory was relatively preserved [S4, high]. Semantic dementia, with progressive anterior temporal lobe atrophy, produces fluent speech with loss of word meaning and object knowledge [S5, high]; an anterior temporal "hub" is proposed to integrate modality-specific features into concepts [S6, moderate]. Children with early bilateral hippocampal damage had severe episodic amnesia but acquired near-normal language and factual knowledge, dissociating the two systems [S7, high].

## 9. Failure and pathophysiology
Semantic dementia (semantic variant primary progressive aphasia): loss of word and object meaning, with surface dyslexia and impaired naming and single-word comprehension [S5, high] [S8, high]. Herpes simplex encephalitis can damage anterior temporal regions and semantic knowledge [S4, moderate]. Reasoning failure: a clinician's outdated semantic knowledge (a superseded dose or guideline) is recalled fluently and without source, so it is not checked [authoring judgment]. In machines, facts stored in weights are not versioned and can be stale or wrong ("hallucination") [S2, moderate].

## 10. Observables and measurement
Confrontation naming, single-word comprehension, word-picture matching, category fluency, and semantic association tests [S8, high]; anterior temporal atrophy on MRI in semantic dementia [S5, high]. In machines: cloze-style factual probes [S2, moderate]. [authoring judgment]

## 11. Temporal behaviour
Semantic knowledge accumulates over the lifespan and is relatively stable in healthy ageing [authoring judgment]. In semantic dementia, loss progresses over years, with less frequent and less typical knowledge lost first [S6, moderate].

## 12. Clinical reasoning use
Question: is a patient's language or object-use problem a loss of meaning (semantic) or of access, episode memory or articulation? It defines semantic variant PPA. For clinicians and systems, it marks recalled knowledge as unversioned: important facts (doses, contraindications) should be checked against a versioned source. Ignoring it misclassifies semantic dementia as Alzheimer disease or trusts unsourced recall. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Word relearning therapy in semantic dementia improved naming of trained items in small case series, with limited generalization to untrained items and decline without practice [Evidence: observational] [S9, low].

## 14. Non-biological realization
Knowledge graphs and curated knowledge bases (explicit, versioned); facts stored implicitly in language model weights, retrievable by cloze probes but without provenance [S2, moderate]; semantic networks with inheritance [S10, moderate]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Semantic network: graph G = (V, E) with concepts V and typed relations E; retrieval as spreading activation a_j(t+1) = Σ_i w_ij·a_i(t), or as traversal with inheritance along is-a links [S10, moderate]. Distributed account: concept c as a vector in a feature space, with similarity sim(c₁, c₂) = cosine of the vectors; the hub maps modality-specific features to a shared space [S6, moderate].

## 16. Parameters and ranges
- core features required for semantic variant PPA (impaired confrontation naming and impaired single-word comprehension) | n_core_svPPA | 2 | criteria (both required) | [S8, high]
- supporting features for semantic variant PPA, at least three of four | n_support_svPPA | 3 | criteria | [S8, high]
- concept similarity | sim_c | form: cosine of concept feature vectors | dimensionless | [S6, moderate]

## 17. Computational realization
A `SemanticStore` component: concepts, relations and facts. When the store is an explicit knowledge base, RT03 (ontology and profile resolver) holds it with version and provenance (A35); when knowledge sits in model weights, RT05 (semantic validator) refuses to use a fact as evidence unless it is matched to a versioned source. RT07 (reasoning engine) reads it to generate hypotheses. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P006 EvidenceSufficient requires provenance; knowledge recalled from semantic memory or model weights has none until it is linked to a source.

## 19. Executable check
Given an instance, verify a bearer, a knowledge domain and an assessment procedure. It refuses a semantic-memory deficit claim based on a single test that also depends on articulation or access, refuses to treat a fact recalled from weights or memory as sourced evidence, and refuses to classify content bound to a specific time and place as semantic.

## 20. Falsifier
If selective semantic loss with relatively preserved episodic memory (and the reverse) were never found, the separation of semantic from episodic memory would be wrong [S4, high] [S7, high].

## 21. Competency questions
- Is this deficit a loss of meaning, of episodic memory or of access?
- Is a recalled fact backed by a versioned source?
- Which knowledge is held only in weights or heads, without provenance?

## 22. Axiom bindings
- A35 Version provenance: knowledge used for decisions must be tied to a versioned source; semantic memory itself has none.
- A44 Procedure dependence: naming, comprehension and fluency tests measure different aspects.
- A53 Scale binding: a regional hub, an individual's knowledge and a team's shared knowledge are different claims.

## 23. Source register
- S1: Schmidt HG, Norman GR and Boshuizen HPA, 1990, A cognitive perspective on medical expertise: theory and implications, Academic Medicine 65(10):611 to 621.
- S2: Petroni F et al., 2019, Language models as knowledge bases?, Proceedings of EMNLP-IJCNLP 2019, pages 2463 to 2473.
- S3: Tulving E, 1972, Episodic and semantic memory, in Tulving E and Donaldson W (eds), Organization of Memory, Academic Press, pages 381 to 403.
- S4: Warrington EK, 1975, The selective impairment of semantic memory, Quarterly Journal of Experimental Psychology 27(4):635 to 657.
- S5: Hodges JR, Patterson K, Oxbury S and Funnell E, 1992, Semantic dementia: progressive fluent aphasia with temporal lobe atrophy, Brain 115(6):1783 to 1806.
- S6: Patterson K, Nestor PJ and Rogers TT, 2007, Where do you know what you know? The representation of semantic knowledge in the human brain, Nature Reviews Neuroscience 8(12):976 to 987.
- S7: Vargha-Khadem F et al., 1997, Differential effects of early hippocampal pathology on episodic and semantic memory, Science 277(5324):376 to 380.
- S8: Gorno-Tempini ML et al., 2011, Classification of primary progressive aphasia and its variants, Neurology 76(11):1006 to 1014.
- S9: Jokel R, Rochon E and Leonard C, 2006, Treating anomia in semantic dementia: improvement, maintenance, or both?, Neuropsychological Rehabilitation 16(3):241 to 256.
- S10: Collins AM and Quillian MR, 1969, Retrieval time from semantic memory, Journal of Verbal Learning and Verbal Behavior 8(2):240 to 247.

## 24. Known gaps and limitations
- Release finding: "context-independent" is too strong; semantic knowledge has context-dependent access, and the boundary with episodic memory is graded (semanticization of episodes). "Not bound to the episode of acquisition" is the testable criterion used here.
- Wanted relation: "stores / stored in" between a memory system and its contents (as for Procedural memory BCSO:0704).
- S2 page range and S9 details are to confirm; S9 graded low as a small series.
- The svPPA counts in field 16 are from the 2011 consensus criteria as remembered; confirm before a test reads them.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
