---
id: BCSO:0382
label: Axis-level localisation
module: M08
parent: BCSO:0124
constraints: A03, A09, A31, A44, A45
predicates: none
links:
  - BCSOR:103 BCSO:0655 | is about: the signalling axis whose fault is being located
  - BCSOR:036 BCSO:0078 | diagnoses: the dysfunction at the target, intermediate or top tier
  - BCSOR:101 BCSO:0097 | derived from: paired upstream and downstream messenger levels measured together
  - BCSOR:066 BCSO:0213 | has boundary condition: intact feedback, steady state, no assay interference and no exogenous hormone
  - BCSOR:086 BCSO:0263 | depends on assumption: negative feedback drives the upstream signal opposite to the downstream level
  - BCSOR:103 BCSO:0318 | is about: the hierarchical feedback loop whose expected response defines each tier pattern
---
# BCSO:0382 Axis-level localisation

## 1. Identity
ID BCSO:0382, label Axis-level localisation, module M08 Diagnostic Reasoning, release parent BCSO:0124 Diagnosis (RC-3.0 draft, Tier 2).
Definition: "Diagnosis assigning an axis dysfunction to the target (primary), intermediate (secondary) or top (tertiary) tier from paired upstream and downstream signal levels."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a diagnostic conclusion of a specific form (which tier of a serial signalling hierarchy has failed). Parent Diagnosis fits. [authoring judgment]

## 3. Scope and distinctions
Instances: primary hypothyroidism from high TSH with low free T4; central (secondary or tertiary) hypothyroidism from low free T4 with low or inappropriately normal TSH; primary adrenal insufficiency from low cortisol with high ACTH.
- Diagnosis BCSO:0124: the parent; this kind localises by tier, not by aetiology (autoimmune thyroiditis and iodine deficiency are both primary).
- Signalling axis BCSO:0655: the subsystem; localisation is a conclusion about it.
- Hierarchical feedback loop BCSO:0318: the mechanism that makes paired levels informative.
- Mechanism hypothesis BCSO:0114: localisation narrows the mechanism to a tier but does not name the mechanism.
- Autonomous secretion (feedback-autonomous signalling, a separate class) gives a pattern of high output with suppressed upstream signal; it is a hyperfunction localisation, handled by the same paired-level logic.

## 4. Necessary conditions
- A serial axis with at least two tiers whose messengers are measurable.
- Paired upstream and downstream levels taken under comparable conditions.
- A declared feedback model giving the expected upstream response to each tier failure. Without the feedback model, paired levels cannot be read as a tier.

## 5. Required attributes
- `axis` (for example hypothalamic-pituitary-thyroid), `upstream_measure` and `downstream_measure` with values, units, assay and time (A02, A44), `reference_intervals` (A45), `pattern` (high-low, low-low, inappropriately normal), `assigned_tier` (primary, secondary, tertiary, undetermined), `confounders_checked` (drugs, biotin, non-thyroidal illness, pregnancy), `confidence`.

## 6. Connections
- is_a BCSO:0124 Diagnosis (release parent).
- is about (BCSOR:103) BCSO:0655 Signalling axis.
- diagnoses (BCSOR:036) BCSO:0078 Dysfunction: the tier-level dysfunction.
- derived from (BCSOR:101) BCSO:0097 Measurement record: paired levels.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: when the pattern is unreadable.
- depends on assumption (BCSOR:086) BCSO:0263 Identification assumption: intact negative feedback.
- is about (BCSOR:103) BCSO:0318 Hierarchical feedback loop.

## 7. Domain profile bindings
Not warranted: localisation is a reasoning pattern across axes; the resulting diagnoses (primary or central hypothyroidism) carry their own SNOMED CT codes in the clinical profile, not this class.

## 8. Physiological exemplar
In primary hypothyroidism the failing thyroid lowers free T4 and loss of negative feedback raises TSH; in central hypothyroidism free T4 is low while TSH is low, normal or occasionally mildly raised with reduced bioactivity, so a "normal" TSH does not exclude it [S1, high] [S2, high]. The distinction between secondary (pituitary) and tertiary (hypothalamic) failure cannot be made from TSH and free T4 alone and needs imaging, other pituitary axes or dynamic testing [S2, high]. In the adrenal axis, low morning cortisol with high ACTH localises to the adrenal (primary insufficiency) [S3, high]. The shock exemplar does not fit this class; a related point is that critical illness itself suppresses the thyroid axis centrally (non-thyroidal illness), which breaks the boundary condition. [authoring judgment]

## 9. Failure and pathophysiology
Localisation fails when the feedback assumption fails: non-thyroidal illness in critical care, exogenous thyroxine or glucocorticoids, recovery phases (TSH lags free T4 by weeks), pregnancy, and assay interference. High-dose biotin interferes with streptavidin-biotin immunoassays and can produce a spurious pattern of low TSH with high free T4 [S4, high]. A TSH-only screening strategy misses central hypothyroidism by design [S2, high].

## 10. Observables and measurement
Upstream and downstream hormone concentrations by immunoassay with stated units (TSH in mIU/L, free T4 in pmol/L or ng/dL), taken together; dynamic tests (stimulation or suppression) when the static pattern is equivocal [S1, high] [S3, high]. Reference intervals are assay- and population-specific [S1, high].

## 11. Temporal behaviour
The pattern is a steady-state reading. After a change in thyroid output, TSH takes weeks to re-equilibrate, so readings within about six weeks of a dose change or recovery can mislocalise [S1, moderate]. Cortisol has a circadian rhythm; morning sampling is required for the adrenal pattern [S3, high].

## 12. Clinical reasoning use
Question: which tier of this axis has failed? It changes the next step (thyroid antibody testing versus pituitary MRI and assessment of other pituitary axes) and the treatment target (in central hypothyroidism, dose is titrated to free T4, not TSH) [S2, high]. The error from ignoring it is to read the downstream level alone or to treat a normal upstream signal as reassurance.

## 13. Intervention and pharmacological evidence
Exogenous hormone breaks the localisation: levothyroxine suppresses TSH and glucocorticoids suppress ACTH, so patterns must be read with the drug history [Evidence: mechanistic] [S1, high]. In central hypothyroidism, levothyroxine is titrated to free T4 in the upper half of the reference range because TSH is uninformative [Evidence: expert consensus] [S2, moderate]. Biotin should be stopped before immunoassay if interference is suspected [Evidence: guideline] [S4, high].

## 14. Non-biological realization
Fault localisation in a control hierarchy: comparing the command a planner sends with the output the executor produces, and the relay between, to decide whether the fault is in planner, relay or executor (a low command with low output points upstream; a high command with low output points to the executor). Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Tiers i = 1 (top) to n (target), messengers m_i. Under negative feedback, failure at tier k lowers m_k,…,m_n and, through feedback, raises m_1,…,m_(k−1) if their tiers are intact. Localisation: k̂ = argmax_k P(pattern(m) | failure at k, F) P(k), with F the feedback model; a pattern of low m_k with non-raised m_(k−1) points to a tier at or above k−1. [authoring judgment]

## 16. Parameters and ranges
- tier pattern for primary failure | pat_primary | upstream high, downstream low | categorical | [S1, high]
- tier pattern for central failure | pat_central | downstream low, upstream low or inappropriately normal | categorical | [S2, high]
- TSH re-equilibration time after thyroxine dose change | t_TSH_eq | about 6 | weeks | [S1, moderate]

## 17. Computational realization
A `TierLocalisation` rule in RT07 (reasoning engine) reads paired measurement records from RT06, checks the boundary conditions held in RT03 (ontology and profile resolver) for the axis, and outputs a diagnosis with an assigned tier or "undetermined". RT05 (semantic validator) refuses pairs taken at different times or by incompatible assays. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0382 in its source basis; the localisation enters predicates only as a diagnosis.

## 19. Executable check
`validate_localisation(l)` requires both measures, assays, times and reference intervals. It refuses a tier assignment from a single downstream level, refuses an assignment when a declared confounder (exogenous hormone, biotin, recent dose change, critical illness) is present and unaddressed, and refuses to distinguish secondary from tertiary failure on static levels alone.

## 20. Falsifier
If tier assignments from paired static levels agreed with the reference localisation (imaging, dynamic testing, surgical or histological findings) no better than assignments from the downstream level alone, paired-level localisation would add nothing and the class would be idle.

## 21. Competency questions
- From these paired levels, which tier has failed, and with what confidence?
- Which boundary conditions (drugs, assay, illness, timing) block the inference?
- What further test separates secondary from tertiary failure here?

## 22. Axiom bindings
- A03 Observation-state separation: hormone levels are observations of the axis state, not the state.
- A09 Many-to-many manifestation: low free T4 arises from failure at several tiers.
- A31 Boundary-condition obligation: the feedback assumption and confounders are declared.
- A44 Procedure dependence: assay method matters (immunoassay interference).
- A45 Reference contextuality: reference intervals are assay- and population-specific.

## 23. Source register
- S1: Jonklaas J et al., 2014, Guidelines for the treatment of hypothyroidism: prepared by the American Thyroid Association task force on thyroid hormone replacement, Thyroid 24(12):1670 to 1751.
- S2: Persani L, 2012, Clinical review: central hypothyroidism: pathogenic, diagnostic, and therapeutic challenges, Journal of Clinical Endocrinology and Metabolism 97(9):3068 to 3078.
- S3: Bornstein SR et al., 2016, Diagnosis and treatment of primary adrenal insufficiency: an Endocrine Society clinical practice guideline, Journal of Clinical Endocrinology and Metabolism 101(2):364 to 389.
- S4: US Food and Drug Administration, 2017 (updated 2019), Biotin (vitamin B7): safety communication, may interfere with lab tests, FDA safety communication; check current version.

## 24. Known gaps and limitations
Release finding: the definition fixes three tiers (target, intermediate, top), which fits the hypothalamic-pituitary axes but not two-tier or longer axes; the record treats the tier count as axis-specific. The definition covers hypofunction wording ("dysfunction") but the same logic localises autonomous hyperfunction; the record includes it. No relation expresses "reads a pattern from paired measurements"; derived from BCSOR:101 is used. The non-thyroidal illness case means that in shock and sepsis, the main exemplar of this project, the class is mostly a source of false localisation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
