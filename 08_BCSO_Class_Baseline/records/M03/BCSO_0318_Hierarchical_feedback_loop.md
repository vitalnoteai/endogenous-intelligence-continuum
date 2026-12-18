---
id: BCSO:0318
label: Hierarchical feedback loop
module: M03
parent: BCSO:0034
constraints: A04, A09, A37
predicates: none
links:
  - BCSOR:014 BCSO:0010 | feeds back to: the downstream tier's output returns to one or more upstream hierarchy levels
  - BCSOR:002 BCSO:0655 | process of: the loop is a process of a signalling axis
  - BCSOR:026 BCSO:0643 | mediated by: long-loop feedback is carried by the end-organ hormone
  - BCSOR:008 BCSO:0019 | has target: the loop holds the end-organ hormone within a target range
  - BCSOR:019 BCSO:0332 | perturbed by: an exogenous messenger engages the loop and suppresses the upstream tiers
  - BCSOR:025 BCSO:0382 | contributes to: the tier pattern the loop produces is what axis-level localisation reasons over
---
# BCSO:0318 Hierarchical feedback loop

## 1. Identity
ID BCSO:0318, label Hierarchical feedback loop, module M03 Regulation & Control, parent BCSO:0034 Feedback.
Definition: "Feedback in a signalling axis from a downstream tier to one or more upstream tiers, classified by span as long-, short- or ultrashort-loop."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
An information flow within a process, as its parent BCSO:0034 Feedback; the class adds a tiered structure and a span classification. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the axis, the source tier, the target tier or tiers, the messenger, the sign, and the span. Hypothalamic-pituitary-adrenal axis: cortisol inhibits CRH and ACTH release (long loop); ACTH inhibits CRH (short loop); CRH acting on its own neurons is the ultrashort loop [S1, high] [S2, high].
- Feedback BCSO:0034 and Negative feedback BCSO:0035: any loop; this class requires at least two tiers and declares the span. Most endocrine instances are negative; positive instances exist (oestradiol on LH before ovulation) [S2, high].
- Signalling axis BCSO:0655: the structure; the loop is the return path within it.
- Exogenous feedback suppression BCSO:0332: what happens when an external messenger engages the loop.

## 4. Necessary conditions
- A signalling axis with at least two tiers in series.
- A return signal from a downstream tier to an upstream tier.
- A declared span (long: end organ to hypothalamus or pituitary; short: pituitary to hypothalamus; ultrashort: a tier on itself).

## 5. Required attributes
- `axis_ref`, `source_tier`, `target_tiers`, `messenger`, `sign`, `span` (long, short, ultrashort), `target_range` of the end hormone (A04), `time` constant of the loop.

## 6. Connections
- is_a BCSO:0034 Feedback (parent).
- feeds back to (BCSOR:014) BCSO:0010 Hierarchy level: the loop is defined by the levels it spans.
- process of (BCSOR:002) BCSO:0655 Signalling axis.
- mediated by (BCSOR:026) BCSO:0643 Hormone: cortisol, thyroxine, sex steroids in long loops [S2, high].
- has target (BCSOR:008) BCSO:0019 Target range: the end-hormone level the axis holds.
- perturbed by (BCSOR:019) BCSO:0332 Exogenous feedback suppression: exogenous glucocorticoid suppresses CRH and ACTH and leads to adrenal atrophy [S2, high].
- contributes to (BCSOR:025) BCSO:0382 Axis-level localisation: the pattern of tier hormones (high TSH with low T4 versus low TSH with low T4) localises the lesion [S2, high].

## 7. Domain profile bindings
Not warranted: profiles code the hormones and tests, not the loop; there is no terminology concept for a feedback span.

## 8. Physiological exemplar
HPA axis in shock: haemorrhage and sepsis drive CRH and ACTH release and raise cortisol; cortisol's long-loop feedback normally limits the rise [S1, high]. The overnight 1 mg dexamethasone suppression test probes the long loop: in an intact axis the synthetic glucocorticoid suppresses ACTH and morning cortisol falls below 1.8 microgram/dL (50 nmol/L); failure to suppress points to autonomous cortisol production [S3, high].

## 9. Failure and pathophysiology
Lesion below the loop: primary hypothyroidism removes T4 feedback, so TSH rises (disinhibition of upstream tiers). Lesion above: secondary hypothyroidism gives low TSH with low T4 [S2, high]. Exogenous messenger: chronic glucocorticoid therapy suppresses the axis and abrupt withdrawal risks adrenal crisis [S2, high]. Autonomy: a tumour that escapes feedback (Cushing disease partly, ectopic ACTH fully) [S3, high].

## 10. Observables and measurement
Paired measurement of tier hormones (TSH and free T4; ACTH and cortisol), dynamic suppression tests (dexamethasone) and stimulation tests (synacthen) [S3, high] [S2, high].

## 11. Temporal behaviour
Fast feedback within minutes (rate-sensitive cortisol feedback) and delayed feedback over hours; axis recovery after prolonged glucocorticoid suppression can take months [S2, high].

## 12. Clinical reasoning use
Question: which tier is suppressed or disinhibited, and is the loop intact? Ignoring the hierarchy reads a single hormone level without its upstream signal and misplaces the lesion [S2, high].

## 13. Intervention and pharmacological evidence
Exogenous glucocorticoids engage the long loop and suppress ACTH, so prolonged therapy is tapered rather than stopped abruptly [Evidence: expert consensus] [S2, high]. Dexamethasone suppression is used diagnostically because it engages the loop without cross-reacting in most cortisol assays [Evidence: guideline] [S3, high].

## 14. Non-biological realization
Nested controllers in which a plant output is fed back both to a relay controller (short loop) and to a top-level policy (long loop), for example a cascade temperature controller or a service whose latency metric adjusts both a load balancer and a capacity planner. Mapping kind: formal; TM0. [authoring judgment]

## 15. Mathematical representation
Axis as a chain H → P → E with forward gains g_HP, g_PE and feedback terms: dH/dt = f_H(input) − k_E^H·E − k_P^H·P − k_H^H·H − d_H·H; dP/dt = g_HP·H − k_E^P·E − d_P·P; dE/dt = g_PE·P − d_E·E, where k_E^H and k_E^P are long-loop, k_P^H short-loop and k_H^H ultrashort-loop feedback strengths [authoring judgment]. Loop gain around each span follows BCSO:0313.

## 16. Parameters and ranges
- morning cortisol after 1 mg overnight dexamethasone, normal suppression | F_DST | below 1.8 | microgram/dL | [S3, high]

## 17. Computational realization
A `HierarchicalLoop` record per axis: tiers, messengers, spans, signs and expected tier patterns for each lesion site. RT05 uses it to check paired hormone results against expected patterns and to flag an exogenous messenger (from the medication list) that will suppress upstream tiers. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. Under P018 MechanismMatched, replacement therapy is matched to the tier that failed; the loop structure supplies that mechanism. [authoring judgment]

## 19. Executable check
`loop_pattern(axis, results)` returns the lesion tiers consistent with paired results. It refuses to localise from a single tier's hormone without its upstream signal, and refuses an interpretation of suppression tests when an exogenous messenger on the same axis is active and undeclared.

## 20. Falsifier
If removing the downstream hormone (adrenalectomy, thyroid ablation) did not raise the upstream tier, negative long-loop feedback would be absent in that axis.

## 21. Competency questions
- Which tier is suppressed or disinhibited, and why?
- Will this exogenous hormone suppress the axis, and what follows its withdrawal?
- Is the end organ escaping feedback?

## 22. Axiom bindings
- A04 Targeted regulation: the loop holds a hormone within a target range.
- A09 Many-to-many manifestation: one hormone level can arise from lesions at several tiers.
- A37 Multi-scale consistency: tiers are distinct levels; a claim about one is not projected to another without the loop model.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; adrenocortical hormones and stress response; page to confirm.
- S2: Melmed S, Auchus RJ, Goldfine AB, Koenig RJ and Rosen CJ (eds), 2020, Williams Textbook of Endocrinology, 14th edition, Elsevier; principles of feedback in endocrine axes; page to confirm.
- S3: Nieman LK et al., 2008, The diagnosis of Cushing's syndrome: an Endocrine Society clinical practice guideline, Journal of Clinical Endocrinology and Metabolism 93(5):1526 to 1540, doi:10.1210/jc.2008-0125.

## 24. Known gaps and limitations
Release finding: the definition restricts the class to signalling axes; cascade controllers outside signalling have the same structure, and field 14 carries them by translation. The span classes are endocrine conventions; a profile outside endocrinology must define tiers. Relation wished for: "disinhibits" from a lesion or suppressed tier to the upstream tier whose output rises when feedback is lost; BCSOR:111 inhibits covers only the intact direction.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
