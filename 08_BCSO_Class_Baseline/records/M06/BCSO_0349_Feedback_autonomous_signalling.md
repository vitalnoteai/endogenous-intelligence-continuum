---
id: BCSO:0349
label: Feedback-autonomous signalling
module: M06
parent: BCSO:0078
constraints: A03, A04, A09, A12
predicates: none
links:
  - BCSOR:111 BCSO:0035 | inhibits: autonomous secretion defeats the negative feedback loop that should suppress the emitter
  - BCSOR:028 BCSO:0095 | manifests as excess messenger effect, such as hypertension with hypokalaemia in primary aldosteronism
  - BCSOR:102 BCSO:0098 | indicated by: a messenger level that is not suppressed despite a high regulated variable, such as PTH with hypercalcaemia
  - BCSOR:112 BCSO:0119 | tested by: a suppression test (dexamethasone suppression, saline infusion) checks whether feedback still acts
  - BCSOR:025 BCSO:0093 | autonomous secretion suppresses the normal emitters of the axis and so contributes to secondary dysfunction of them
  - BCSOR:025 BCSO:0080 | contributes to a pathological state such as Cushing's syndrome or primary hyperparathyroidism
  - BCSOR:126 BCSO:0524 | counteracted by: a mechanism of action at the receiver, such as mineralocorticoid receptor antagonism
---
# BCSO:0349 Feedback-autonomous signalling

## 1. Identity
ID BCSO:0349, label Feedback-autonomous signalling, module M06 Dysfunction & Pathology, release parent BCSO:0078 Dysfunction, tier 2.
Release definition (RC-3.0 draft): "Dysfunctional state in which an emitter secretes independently of the feedback that normally regulates it."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A dysfunctional state of an emitter in a signalling axis: its output has lost dependence on the feedback signal. Parent Dysfunction fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the emitter, its messenger, the feedback that normally regulates it, and evidence that secretion persists when feedback should suppress it. Primary aldosteronism, primary hyperparathyroidism, cortisol-secreting adrenal adenoma and ectopic ACTH secretion are instances.
- Appropriate driven excess (secondary hyperaldosteronism in haemorrhage, secondary hyperparathyroidism in kidney disease): high output that follows its upstream drive. Test: is the upstream driver (renin, low calcium) high or suppressed?
- Exogenous feedback suppression BCSO:0332: the axis is suppressed by an external messenger. Test: there the normal emitters are suppressed and obeying feedback; here one emitter ignores it.
- Autonomous proliferation BCSO:0345: replication without control. Test: a secreting adenoma can show both; this class concerns secretion only.
- Signal resistance BCSO:0652: receivers fail to respond, so the emitter is driven high appropriately. Test: feedback acts on the emitter but not at receivers.

## 4. Necessary conditions
- A named emitter whose secretion is normally regulated by a declared feedback signal.
- Secretion that is not suppressed (or not proportionately suppressed) when the feedback signal is high.
- Evidence that the excess is not explained by an upstream driver.

## 5. Required attributes
- `emitter_ref`, `messenger_ref`, `feedback_signal_ref`, paired measurements of messenger and feedback signal at the same time (A02), `suppression_test` with result and thresholds, `upstream_driver_level`, `source` (eutopic, ectopic).

## 6. Connections
- is_a BCSO:0078 Dysfunction (release parent).
- inhibits (BCSOR:111) BCSO:0035 Negative feedback: the loop is open at the emitter.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: hypertension, hypokalaemia, hypercalcaemia, Cushingoid features.
- indicated by (BCSOR:102) BCSO:0098 Finding: non-suppressed messenger with high regulated variable.
- tested by (BCSOR:112) BCSO:0119 Diagnostic test: suppression tests.
- contributes to (BCSOR:025) BCSO:0093 Secondary dysfunction: suppressed contralateral adrenal, adrenal insufficiency after adenoma removal.
- contributes to (BCSOR:025) BCSO:0080 Pathological state.
- counteracted by (BCSOR:126) BCSO:0524 Mechanism of action: receptor antagonism or calcium-sensing receptor agonism.

## 7. Domain profile bindings
Not warranted: the class is domain-neutral; specific endocrine disorders and their laboratory tests have codes (SNOMED CT, LOINC) that belong in an endocrine profile.

## 8. Physiological exemplar
In haemorrhage, falling renal perfusion raises renin, angiotensin II and aldosterone: high aldosterone with high renin, an appropriate driven excess [S4, high]. In primary aldosteronism, aldosterone is secreted autonomously by an adenoma or bilateral hyperplasia, renin is suppressed and the aldosterone-to-renin ratio is raised; confirmation shows aldosterone failing to suppress after saline or fludrocortisone loading [S1, high]. In primary hyperparathyroidism, PTH is raised or inappropriately normal despite hypercalcaemia [S3, high].

## 9. Failure and pathophysiology
The emitter loses its set point (for example a parathyroid adenoma with a right-shifted calcium set point) or becomes constitutive (ectopic ACTH from a tumour) [S3, moderate]. Its messenger then suppresses the rest of the axis: a cortisol-secreting adenoma suppresses ACTH and the contralateral adrenal, so removal causes adrenal insufficiency [S2, high]. The reasoning failure is to judge a hormone level against a reference interval alone instead of against its feedback signal: a "normal" PTH with high calcium is abnormal (A03, A12) [authoring judgment].

## 10. Observables and measurement
Paired values: PTH with calcium, aldosterone with renin, cortisol with ACTH [S1, high] [S3, high]. Suppression tests: overnight 1 mg dexamethasone with morning cortisol above 50 nmol/L (1.8 microgram/dL) as failure to suppress [S2, high]; saline infusion test for aldosterone [S1, high]. Interfering drugs (beta-blockers, diuretics, MR antagonists alter renin and aldosterone) must be recorded [S1, high].

## 11. Temporal behaviour
Persistent until the emitter is removed or blocked; feedback-suppressed normal tissue recovers over weeks to months after removal, the reason for glucocorticoid cover after adrenalectomy for cortisol-secreting adenoma [S2, high].

## 12. Clinical reasoning use
Question: is this excess driven by its upstream signal or independent of it? Driven excess calls for treating the driver (restore volume in haemorrhage); autonomous excess calls for removing or blocking the emitter. Ignoring it leads to blocking an appropriate compensation, such as giving an aldosterone antagonist to a hypovolaemic patient. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Unilateral primary aldosteronism: laparoscopic adrenalectomy; bilateral disease: mineralocorticoid receptor antagonist [Evidence: guideline] [S1, high].
- Symptomatic or qualifying primary hyperparathyroidism: parathyroidectomy; cinacalcet lowers calcium when surgery is not possible [Evidence: guideline] [S3, moderate].
- After removal of a cortisol-secreting adenoma, give glucocorticoid replacement until the suppressed axis recovers [Evidence: guideline] [S2, high].

## 14. Non-biological realization
A module that keeps emitting control signals (retries, scale-up requests, alerts) regardless of the global back-pressure signal meant to throttle it [authoring judgment]. Mapping kind: control (loss of feedback dependence at one emitter); TM0.

## 15. Mathematical representation
Emitter output u = u_0 + g · (y* − y), where y is the regulated variable and g the feedback gain at the emitter. Feedback autonomy: g → 0, so u ≈ u_0 regardless of y, and the loop gain (Loop gain BCSO:0313) at that emitter falls to near zero. The diagnostic test estimates ∂u/∂y: a suppression test raises y (or its proxy) and checks whether u falls [authoring judgment].

## 16. Parameters and ranges
- morning cortisol after 1 mg overnight dexamethasone, normal suppression | cortisol_DST | below 50 | nmol/L | [S2, high]
- feedback gain at emitter in autonomous secretion | g_emit | about 0 | output units per unit of regulated variable | [authoring judgment]

## 17. Computational realization
A `FeedbackAutonomy` assessment over paired, time-aligned measurements of messenger and feedback signal. RT04 (type and unit checker) refuses pairs that are not time-aligned; RT05 (semantic validator) refuses to label a hormone value normal or abnormal without its paired feedback signal; RT07 (reasoning engine) keeps driven excess in the differential until the upstream driver is measured. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Feedback-autonomous signalling in its source basis; it enters P018 MechanismMatched as a mechanism that a receptor-level or surgical intervention is matched to.

## 19. Executable check
`check_autonomy(pair, test)` refuses an autonomy claim from an unpaired hormone value, refuses one where the upstream driver was high and not considered, and refuses a suppression test result recorded without interfering drugs.

## 20. Falsifier
If emitter output fell in proportion to the feedback signal on a valid suppression test, feedback still acted and the excess was driven, not autonomous.

## 21. Competency questions
- Is the messenger level appropriate for its feedback signal measured at the same time?
- Is the upstream driver high or suppressed?
- Will removing the emitter leave the rest of the axis suppressed?

## 22. Axiom bindings
- A03 Observation-state separation: a hormone value is interpreted only against the state of its feedback signal.
- A04 Targeted regulation: autonomy is defined by loss of dependence on the target-seeking feedback.
- A09 Many-to-many manifestation: hypertension with hypokalaemia has autonomous and driven causes.
- A12 Uncertainty explicitness: an "inappropriately normal" value is not collapsed into normal.

## 23. Source register
- S1: Funder JW, Carey RM, Mantero F et al., 2016, The management of primary aldosteronism: case detection, diagnosis, and treatment: an Endocrine Society clinical practice guideline, Journal of Clinical Endocrinology and Metabolism 101(5):1889 to 1916.
- S2: Nieman LK, Biller BMK, Findling JW et al., 2008, The diagnosis of Cushing's syndrome: an Endocrine Society clinical practice guideline, Journal of Clinical Endocrinology and Metabolism 93(5):1526 to 1540.
- S3: Bilezikian JP, Khan AA, Silverberg SJ et al., 2022, Evaluation and management of primary hyperparathyroidism: summary statement and guidelines from the Fifth International Workshop, Journal of Bone and Mineral Research 37(11):2293 to 2314; volume and pages to confirm.
- S4: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on the renin-angiotensin system and circulatory shock; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: "independently of" is absolute; parathyroid adenomas keep partial, set-point-shifted feedback. Profiles need a gain threshold. Ectopic secretion has no normal feedback to escape, so it fits by extension only. Wanted relation: "escapes regulation by" from a dysfunction to a feedback loop; BCSOR:111 inhibits is the nearest. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
