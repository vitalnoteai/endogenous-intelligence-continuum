---
id: BCSO:0121
label: Likelihood
module: M08
parent: Information content entity
constraints: A31, A34, A39, A45
predicates: none
links:
  - BCSOR:066 BCSO:0213 | has boundary condition: the population, spectrum and setting in which the likelihood was estimated
  - BCSOR:032 BCSO:0104 | has uncertainty: the estimation uncertainty of the likelihood itself
  - BCSOR:031 BCSO:0109 | has provenance: the study, dataset or model version it came from
  - BCSOR:068 BCSO:0209 | valid in domain profile: the profile in which it has been validated
---
# BCSO:0121 Likelihood

## 1. Identity
ID BCSO:0121, label Likelihood, module M08 Diagnostic Reasoning, RC-3.0 parent Information content entity.
RC-3.0 definition: "A declared measure of compatibility between evidence and a hypothesis under a specified inferential model."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a number or function, P(evidence | hypothesis, model), or a ratio of two such terms. It belongs to the model, not to the patient. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a declared compatibility value with its model: "P(FAST positive | intra-abdominal haemorrhage) ≈ 0.74 in adult blunt trauma", or the likelihood ratio of a positive FAST for that hypothesis.
- Prior belief BCSO:0122 and Posterior belief BCSO:0123: belief states. Likelihood is not a belief about the hypothesis; it is how probable the evidence is if the hypothesis holds.
- Diagnostic confidence BCSO:0125: support for a conclusion. Confusing P(E | H) with P(H | E) is the inverse-probability error.
- Diagnostic result BCSO:0120: the evidence. The likelihood says how compatible that evidence is with each hypothesis.
- Sensitivity and specificity are likelihoods for a binary test; a likelihood ratio is a ratio of two likelihoods.

## 4. Necessary conditions
- A named evidence item or evidence type.
- A named hypothesis (and, for a ratio, its alternative).
- A specified inferential model, including the population or spectrum in which it was estimated. Remove the model and the number has no meaning.

## 5. Required attributes
- `evidence_type`, `hypothesis_ref`, `alternative_ref` (for ratios), `form` (probability | density | ratio), `value` or function, `model_ref`, `population` and spectrum (A45), `estimation_uncertainty` (for example, confidence interval), `source_ref`, `profile_ref`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the spectrum in which it holds.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: for example, a confidence interval on sensitivity.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile.
- Combined with Prior belief BCSO:0122 it yields Posterior belief BCSO:0123; the release relation set has no "computed from" relation, so this is stated here and not as a link.

## 7. Domain profile bindings
Not warranted: likelihoods are model parameters with no clinical terminology code; diagnostic accuracy is reported in studies, not coded in records.

## 8. Physiological exemplar
For FAST in blunt trauma (studies of adults and children pooled), pooled sensitivity 0.74 and specificity 0.96 give a positive likelihood ratio near 18 (18.5) and a negative likelihood ratio near 0.27 for any thoracoabdominal injury [S1, moderate]. A positive FAST in a hypotensive patient strongly raises the probability of intraperitoneal bleeding; a negative one lowers it but not enough to exclude it, and says little about retroperitoneal or pelvic bleeding. [authoring judgment] Heart rate is a weak, non-monotonic likelihood source in haemorrhage: tachycardia is often absent in the elderly or beta-blocked, and heart rate can fall near 30 percent blood loss [S2, moderate].

## 9. Failure and pathophysiology
Likelihoods fail when transported across spectra: a test's sensitivity measured in severely injured patients overstates its sensitivity in mild cases (spectrum effect) [S3, high]. Treating several correlated findings as independent and multiplying their likelihood ratios overstates the evidence. [authoring judgment] Reading sensitivity as "the probability of disease given a positive test" is the classic inverse-probability error [S3, high].

## 10. Observables and measurement
Estimated from diagnostic accuracy studies against a reference standard, reported with confidence intervals and population description [S4, high]. Common heuristic bands for likelihood ratios: above 10 or below 0.1 generate large and often conclusive changes; 5 to 10 and 0.1 to 0.2 moderate; 2 to 5 and 0.2 to 0.5 small; 1 to 2 and 0.5 to 1 rarely important [S5, high].

## 11. Temporal behaviour
A likelihood can depend on timing: FAST early after injury may miss small or slowly accumulating haemoperitoneum, and haemoglobin's likelihood ratio for major haemorrhage is near 1 early and rises as haemodilution develops [S6, high]. Likelihoods are versioned when updated evidence changes them. [authoring judgment]

## 12. Clinical reasoning use
Question: how much should this result move belief in each hypothesis? The error from ignoring the class is treating every positive result as confirmation and every negative one as exclusion, regardless of test performance and spectrum [S3, high].

## 13. Intervention and pharmacological evidence
Not warranted: a likelihood is an inferential quantity; no drug or procedure acts on it, and its evidence base is diagnostic accuracy, not intervention.

## 14. Non-biological realization
The per-signature likelihood ratios in a spam filter or an intrusion-detection rule, estimated on a labelled corpus and known to degrade on a different traffic mix. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
L(h; e) = P(e | h, M). For a binary hypothesis, LR(e) = P(e | h, M) / P(e | ¬h, M); posterior odds = prior odds × LR [S3, high]. For a binary test, LR+ = Se / (1 − Sp) and LR− = (1 − Se) / Sp [S3, high].

## 16. Parameters and ranges
- likelihood ratio band, large and often conclusive | LR_large | above 10 or below 0.1 | dimensionless | [S5, high]
- likelihood ratio band, moderate | LR_moderate | 5 to 10 or 0.1 to 0.2 | dimensionless | [S5, high]
- likelihood ratio band, small | LR_small | 2 to 5 or 0.2 to 0.5 | dimensionless | [S5, high]
- FAST positive likelihood ratio, blunt trauma, all ages, derived | LR+_FAST | about 18 | dimensionless | [S1, moderate]
- FAST negative likelihood ratio, blunt trauma, all ages, derived | LR-_FAST | about 0.27 | dimensionless | [S1, moderate]

## 17. Computational realization
A `Likelihood` parameter object keyed by (evidence type, hypothesis, model, population). RT03 (ontology and profile resolver) stores and versions it; RT05 (semantic validator) refuses to apply it outside its declared population and refuses naive multiplication of likelihood ratios from evidence declared dependent. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0121 in its source basis, and no predicate takes a likelihood as an argument.

## 19. Executable check
`validate_likelihood(L)` requires evidence type, hypothesis, model, population and source. It refuses a likelihood with no declared model or population (A31, A45), refuses a value outside [0, 1] for a probability form, and refuses combination with another likelihood from the same evidence source unless dependence is modelled.

## 20. Falsifier
If posterior probabilities computed with these likelihoods were systematically miscalibrated against verified outcomes in the declared population (for example, patients with a positive FAST had intra-abdominal injury far less often than predicted), the likelihood values would be wrong for that population.

## 21. Competency questions
- How compatible is this result with each hypothesis, under which model and population?
- How far should it move the probability of the leading hypothesis?
- Is the likelihood being used outside the spectrum it was measured in?

## 22. Axiom bindings
- A31 Boundary-condition obligation: likelihoods state the population and spectrum where they hold.
- A34 Semantic determinacy: form, value domain and model are declared so validation is deterministic.
- A39 Model-error allowance: out-of-spectrum use is flagged as possible model inadequacy.
- A45 Reference contextuality: the population and method behind the likelihood are named.

## 23. Source register
- S1: Stengel D et al., 2018, Point-of-care ultrasonography for diagnosing thoracoabdominal injuries in patients with blunt trauma, Cochrane Database of Systematic Reviews 2018(12):CD012669, doi:10.1002/14651858.CD012669.pub2; 34 studies, 8635 participants of all ages, target condition any thoracoabdominal injury, pooled sensitivity 0.74 (95% CI 0.65 to 0.81) and specificity 0.96 (95% CI 0.94 to 0.98); children-only pooled sensitivity 0.62 and specificity 0.91; verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: Sox HC, Higgins MC and Owens DK, 2013, Medical Decision Making, 2nd edition, Wiley-Blackwell, ISBN 978-0-470-65866-6, chapter 4 (Understanding New Information: Bayes' Theorem, from p. 61) and chapter 5 (Measuring the Accuracy of Diagnostic Information, from p. 93); verified 2026-12-18.
- S4: Bossuyt PM et al., 2015, STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies, BMJ 351:h5527.
- S5: Jaeschke R, Guyatt GH and Sackett DL, 1994, Users' guides to the medical literature III. How to use an article about a diagnostic test. B. What are the results and will they help me in caring for my patients? JAMA 271(9):703 to 707.
- S6: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, shock and abdominal trauma chapters (chapter numbers and pages not verified); verified 2026-12-18.

## 24. Known gaps and limitations
The release relation set has no relation for "computed from" or "combined with", so the likelihood's role in producing a posterior is not a graph edge; it reaches the M08 cluster only through attributes. The term "likelihood" also appears in Risk BCSO:0129 ("structured likelihood"), in the everyday sense of probability, which conflicts with the statistical sense used here.
Source check 2026-12-18: S1 (Stengel 2018) values confirmed (sensitivity 0.74, specificity 0.96; derived LR+ 18.5, LR− 0.27), but the review pooled adults and children and its target condition was any thoracoabdominal injury, so the population wording "adult" and the target "intra-abdominal injury" were corrected; no adult-only pooled estimate is reported.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
