---
id: BCSO:0397
label: Endotype
module: M08
parent: BCSO:0188
constraints: A09, A14, A53, A59
predicates: none
links:
  - BCSOR:103 BCSO:0116 | is about: the subtype is defined by a distinct mechanism rather than by its observable features
  - BCSOR:028 BCSO:0366 | manifests as: several endotypes can present with one phenotype, and one endotype with several (A09)
  - BCSOR:025 BCSO:0404 | contributes to: a mechanism-defined subtype is what makes a targeted indication specific
  - BCSOR:102 BCSO:0191 | indicated by: a biomarker stands in for the endotype when the mechanism cannot be measured directly
  - BCSOR:035 BCSO:0115 | discriminates among: endotyping splits a differential that phenotype alone leaves undivided
---
# BCSO:0397 Endotype

## 1. Identity
ID BCSO:0397, label Endotype, module M08 Diagnostic Reasoning, release parent BCSO:0188 Clinical condition, tier 3.
Release definition (RC-3.0 draft): "A subtype of a condition defined by a distinct causal mechanism rather than by shared observable features."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A clinical condition class, individuated by mechanism rather than by presentation. The release parent Clinical condition BCSO:0188 fits: an endotype is a condition, not a description of one. Its defining criterion, however, lives in M08's mechanism vocabulary, which is why the class sits in the diagnostic reasoning module rather than in M12. [authoring judgment]

## 3. Scope and distinctions
An instance names the parent condition, the defining mechanism, the evidence that the mechanism is operative, the markers used to assign a patient to it, and the treatment implication that follows. Instances: type 2-high asthma, defined by type 2 inflammation and marked by blood or sputum eosinophils, fractional exhaled nitric oxide and IgE, against type 2-low asthma [S2, moderate] [S3, moderate]; the hyperinflammatory and hypoinflammatory subphenotypes of acute respiratory distress syndrome, identified by latent class analysis of inflammatory markers and differing in mortality and in response to therapy [S4, moderate]; cystic fibrosis mutation classes, which are endotypes in the strict sense because the mechanism is known and the treatment is chosen by mutation class [S5, moderate].
- Clinical condition BCSO:0188: the parent. An endotype is a subclass whose membership criterion is mechanistic.
- Phenotype BCSO:0366: the observable feature set. The pair is the point of the class: phenotype groups what can be seen, endotype groups what is happening, and they cross-cut (A09).
- Mechanism BCSO:0116 and Mechanism hypothesis BCSO:0114: a proposed endotype rests on a mechanism hypothesis until the mechanism is established; the record keeps those separate as A10 requires.
- Axis-level localisation BCSO:0382: localisation within an axis, which answers "where" rather than "by what mechanism".
- Case definition BCSO:0384: an operational inclusion rule. Many endotypes are used through a case definition on markers, but the definition is the proxy and the endotype is the thing.
- Biomarker BCSO:0191 and Predictive indicator BCSO:0367: the markers used to assign patients. A marker-defined group is only an endotype if the marker stands for a mechanism, which is the frequently unmet condition.
- Subpopulation BCSO:0800 and Special population BCSO:0626: groupings by demographic or organ function, not by mechanism.

## 4. Necessary conditions
- A parent condition that the subtype divides.
- A distinct causal mechanism, stated well enough to be wrong, which defines membership (remove this and the group is a phenotype or a cluster).
- Evidence that the mechanism differs between the subtype and the rest of the parent condition, not merely that a marker differs.
- An assignment procedure for patients, with its operating characteristics, since the mechanism itself is usually not directly measurable.
- A declared scale: a mechanism established in cells does not by itself define a clinical endotype (A53).

## 5. Required attributes
- `parent_condition_ref`, `defining_mechanism_ref`, `mechanism_evidence_ref` with strength, `assignment_markers[]` with thresholds and operating characteristics, `prevalence_within_parent`, `treatment_implication_ref`, `stability` (whether a patient can move between endotypes), `scale` (A53).

## 6. Connections
- is_a BCSO:0188 Clinical condition (release parent, M12).
- is about (BCSOR:103) BCSO:0116 Mechanism: the mechanism is the subtype's definition, not one of its features.
- manifests as (BCSOR:028) BCSO:0366 Phenotype: endotype and phenotype cross-cut, which is the many-to-many relation A09 requires to stay representable.
- contributes to (BCSOR:025) BCSO:0404 Indication: a targeted therapy's indication is written on the endotype or on its marker.
- indicated by (BCSOR:102) BCSO:0191 Biomarker: assignment is usually by marker, with the marker's error rate inherited by the assignment.
- discriminates among (BCSOR:035) BCSO:0115 Differential set: endotyping splits a differential whose members are indistinguishable on presentation.
- Incoming: Mechanism hypothesis BCSO:0114 is what a proposed endotype is until established; Condition schema BCSO:0386 is how an endotype becomes recognizable in practice; Model-informed dose individualization BCSO:0422 and targeted agents in M09 act on the mechanism it names.

## 7. Domain profile bindings
A profile can bind established mechanism-defined subtypes that have their own terminology entries, as cystic fibrosis mutation classes do through variant nomenclature, while emerging endotypes such as the ARDS subphenotypes have no codes and must be carried as a structured subtype assertion with its markers [authoring judgment].

## 8. Physiological exemplar
Type 2-high asthma. The mechanism is type 2 inflammation driven by interleukins 4, 5 and 13 with eosinophilic airway infiltration; it is marked in practice by blood eosinophil count, fractional exhaled nitric oxide and allergen-specific IgE, and it predicts response to agents directed at those pathways, so that patients with higher blood eosinophil counts derive greater exacerbation reduction from anti-interleukin-5 therapy while patients with type 2-low disease do not [S2, moderate] [S3, moderate] [S6, moderate]. Severe asthma was for decades treated as one condition by phenotype, with escalating corticosteroids; the endotype is what made the treatment choice specific, which is the release row's why_needed stated as a clinical fact [S1, high]. In the critical care exemplar, the ARDS subphenotypes are the same move at an earlier stage of evidence: two classes separable by inflammatory markers and clinical variables, with different mortality and different apparent response to fluid strategy and possibly to corticosteroids, but without a single established mechanism for either class [S4, moderate].

## 9. Failure and pathophysiology
The characteristic failure is a marker-defined cluster presented as a mechanism-defined subtype. A latent class derived from available variables is reproducible without being mechanistic, and treating it as an endotype licenses a mechanistic treatment choice that the evidence does not support [S4, moderate] [authoring judgment]. The second failure is instability: blood eosinophil counts vary with corticosteroid exposure, infection and time of day, so an assignment made once can be wrong later, and a patient may be assigned to different endotypes on different days [S3, moderate]. The third is reification across scales: a pathway demonstrated in cells is not an endotype until it is shown to divide patients and to predict response (A53, A59). A fourth is premature closure, in which assignment to an endotype ends the differential although the parent condition's other mechanisms remain possible (A11).

## 10. Observables and measurement
Assignment markers with their thresholds and operating characteristics: blood or sputum eosinophil count in cells per microlitre, fractional exhaled nitric oxide in parts per billion, specific IgE, inflammatory cytokine panels, genotype where the mechanism is genetic, and model-based class membership probabilities in latent class approaches, which should be reported as probabilities rather than hard labels [S3, moderate] [S4, moderate]. The outcome measure that validates an endotype is differential treatment response, not marker separation.

## 11. Temporal behaviour
Endotype stability varies by mechanism. A genetic endotype is fixed for life; an inflammatory endotype can shift with treatment, intercurrent infection and adherence, so assignment has a validity period; and the ARDS subphenotypes are assigned at a point in the illness and may change within it [S3, moderate] [S4, moderate]. A record of an endotype therefore needs a time index and, for the unstable kinds, a reassessment interval (A02).

## 12. Clinical reasoning use
Question: within this diagnosis, which mechanism is operating in this patient, and does that change the treatment? The error from ignoring the class is uniform treatment of a heterogeneous condition, with the average effect of a targeted therapy diluted across patients it cannot help; the error from over-applying it is choosing a mechanism-directed treatment on a marker that stands for no established mechanism [S1, high] [S2, moderate].

## 13. Intervention and pharmacological evidence
Anti-interleukin-5 therapy reduces exacerbations in severe eosinophilic asthma, with benefit related to baseline blood eosinophil count, which is the clearest trial evidence that a mechanism-defined subtype selects treatment [Evidence: RCT] [S6, moderate]. Endotype thinking in asthma was proposed explicitly to replace phenotype-based classification for treatment selection [Evidence: expert consensus] [S2, moderate] [S3, moderate]. CFTR modulator therapy is chosen by mutation class, the strongest case of mechanism-directed treatment within one diagnosis [Evidence: guideline] [S5, moderate]. The ARDS subphenotypes show differential outcomes and suggest differential treatment response in secondary analyses, which is hypothesis-generating rather than practice-defining [Evidence: observational] [S4, moderate].

## 14. Non-biological realization
A root-cause class grouping incidents by mechanism rather than by symptom, as the release row's translation note has it: two outages both presenting as elevated latency, one caused by lock contention and one by a saturated upstream, are different endotypes of the same phenotype, and only the mechanism tells you which remedy works [S1, high]. The same two failures transfer: clusters derived from telemetry are not mechanisms, and an incident's class can change during the incident. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A partition of the parent condition's population by a latent mechanism variable M with classes m_1 … m_k, where assignment is a posterior P(M = m_j | markers, context) rather than a label, and the endotype's value is the interaction between class and treatment: E[Y | do(T = t), M = m_j] differs across j, which is an effect modification claim with M as the modifier (BCSO:0257, A48). Validation is therefore a test of treatment-by-class interaction, not of class separation; a partition can be perfectly separable on markers and have no interaction, in which case it is a phenotype and not an actionable endotype [authoring judgment] [S4, moderate].

## 16. Parameters and ranges
- blood eosinophil threshold commonly used to identify the type 2-high asthma endotype | E_eos | 150 to 300 | cells per microlitre | [S3, moderate]
- fractional exhaled nitric oxide threshold used as a type 2 marker in adults | FeNO_thr | about 25 to 50 | parts per billion | [S3, moderate]
- number of latent classes identified in the referenced ARDS analyses | k_ARDS | 2 | count | [S4, moderate]
- quantity that validates an endotype | interaction_TxM | treatment-by-class interaction effect, declared with its interval | effect-measure unit | [authoring judgment]

## 17. Computational realization
An `Endotype` assertion on a condition record: parent condition, mechanism reference, assignment markers with thresholds, posterior class probability, validity period, treatment implication. RT03 (profile loader) carries the assignment rule and its operating characteristics; RT05 (semantic validator) refuses an endotype assertion whose defining mechanism reference is absent or is a marker rather than a mechanism, and refuses a hard class label where only a class probability exists (A12); RT07 schedules reassessment for endotypes declared unstable; RT08 (planner) may offer a mechanism-directed therapy only when P018 MechanismMatched holds on the endotype's mechanism, not on its marker alone. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, but it is the usual subject of P018 MechanismMatched, which is where an endotype assignment does its work in the runtime.

## 19. Executable check
`assign_endotype(patient, scheme)` returns class probabilities with the evidence used. It refuses a scheme whose classes have no declared mechanism, refuses to return a hard label when the maximum posterior is below the scheme's declared threshold, refuses to use an assignment older than the declared validity period for an unstable endotype, and refuses to license a mechanism-directed treatment from marker separation alone when no treatment-by-class interaction has been demonstrated.

## 20. Falsifier
If a proposed endotype showed no treatment-by-class interaction in an adequately powered trial, while separating cleanly on its markers, it would be a phenotype and not an endotype as this record uses the term. For type 2-high asthma specifically, if exacerbation reduction from anti-interleukin-5 therapy were independent of baseline eosinophil count across the range studied, the mechanistic basis of that endotype's treatment claim would be refuted.

## 21. Competency questions
- Within this diagnosis, which mechanism is operating, and on what evidence?
- Does assignment to this subtype change the treatment, and has that change been demonstrated rather than inferred?
- Is the assignment still valid, or does this endotype move over time?

## 22. Axiom bindings
- A09 Many-to-many manifestation: one phenotype may arise from several endotypes and one endotype produce several phenotypes; the record keeps both directions open.
- A14 Causal-claim burden: the defining mechanism is a causal claim and names the model and evidence it rests on.
- A53 Scale binding: a mechanism shown at cellular scale does not define a clinical endotype without evidence at patient scale.
- A59 Maturity-gated use: an endotype supported only by clustering may inform research, not a consequence-bearing treatment choice.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0397.
- S2: Anderson GP, 2008, Endotyping asthma: new insights into key pathogenic mechanisms in a complex, heterogeneous disease, The Lancet 372(9643):1107 to 1119.
- S3: Lötvall J, Akdis CA, Bacharier LB, Bjermer L, Casale TB, Custovic A, Lemanske RF, Wardlaw AJ, Wenzel SE and Greenberger PA, 2011, Asthma endotypes: a new approach to classification of disease entities within the asthma syndrome, Journal of Allergy and Clinical Immunology 127(2):355 to 360.
- S4: Calfee CS, Delucchi K, Parsons PE, Thompson BT, Ware LB and Matthay MA, 2014, Subphenotypes in acute respiratory distress syndrome: latent class analysis of data from two randomised controlled trials, The Lancet Respiratory Medicine 2(8):611 to 620.
- S5: Cystic Fibrosis Foundation clinical practice guidelines on CFTR modulator therapy by mutation class; year, journal and page to confirm.
- S6: Ortega HG, Liu MC, Pavord ID et al., 2014, Mepolizumab treatment in patients with severe eosinophilic asthma (MENSA), New England Journal of Medicine 371(13):1198 to 1207.

## 24. Known gaps and limitations
Release finding: the definition says "defined by a distinct causal mechanism" but does not require evidence that the mechanism differs from the rest of the parent condition, nor that assignment changes management; without those, any marker-derived cluster satisfies the definition, which is the most common misuse of the term in the literature. Field 4 and field 19 add both conditions as authoring judgment. Release finding: the parent Clinical condition BCSO:0188 is in M12 while this class is in M08, so the class is filed by the reasoning it supports rather than by what it is; that is defensible but means a condition-centred query will not find it in M12. Release finding: nothing in the release distinguishes an established endotype from a proposed one, although A59 makes the difference decision-relevant; the record carries it as a mechanism-evidence strength attribute. The cystic fibrosis guideline is cited by scope only, as the author could not confirm the specific document in this session, and the asthma marker thresholds are those in common use rather than a single sourced cut-point.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
