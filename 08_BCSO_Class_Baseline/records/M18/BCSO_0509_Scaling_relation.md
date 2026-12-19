---
id: BCSO:0509
label: Scaling relation
module: M18
parent: Information content entity
constraints: A31, A37, A43, A50
predicates: none
links:
  - BCSOR:101 BCSO:0097 | derived from: a scaling relation is fitted from measurement records across sizes or resource levels
  - BCSOR:103 BCSO:0276 | is about: it describes how a quantity depends on scale
  - BCSOR:066 BCSO:0213 | has boundary condition: the exponent holds only over the size range and the population from which it was fitted
  - BCSOR:025 BCSO:0401 | contributes to: allometric scaling is the basis of size-based and body-surface-area dose adjustment
  - BCSOR:064 BCSO:0601 | maps to: in a pharmacokinetic model, body size enters as a kinetic covariate with a scaling exponent
  - BCSOR:032 BCSO:0104 | has uncertainty: the exponent is an estimate with a confidence interval, and its canonical value is contested
---
# BCSO:0509 Scaling relation

## 1. Identity
ID BCSO:0509, label Scaling relation, module M18 Multiscale, Network & Regime Dynamics, release parent Information content entity (upper level), tier 2.
Release definition (RC-3.0 draft): "A power-law or other systematic relation between a system quantity and system size or resource level."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a fitted or asserted relation between quantities, with an exponent, a coefficient, a range of validity and an uncertainty. The regularity in nature that it describes is not the relation; the relation is the model object, the same reading used for Attractor BCSO:0500 and Fixed point BCSO:0504. [authoring judgment]

## 3. Scope and distinctions
An instance names the dependent quantity with its unit, the size or resource variable with its unit, the functional form, the fitted parameters with uncertainty, the range of the size variable covered, and the population. Instances: Kleiber's relation between basal metabolic rate and body mass; the scaling of clearance and volume of distribution with body weight in pharmacokinetics; heart rate and lifespan against mass; neural scaling laws relating loss to compute and data.
- Scale BCSO:0276 and Aggregation rule BCSO:0277: the analytic machinery of levels. A scaling relation is empirical and quantitative, about how a quantity changes with size, while an aggregation rule is a declared method for combining values across a level, which is a different thing (A54 for one, A50 for the other).
- Emergent property BCSO:0280: a property not present in the parts. A scaling relation is a regularity in a quantity that exists at every size.
- Kinetic covariate BCSO:0601 (M21): the pharmacokinetic realization, where size enters a model as a covariate with an exponent; that class is how this one gets used in dosing.
- Functional unit BCSO:0505: counting repeated units. Unit number itself typically follows a scaling relation with body size, which is a link between the two classes and not an overlap.
- Surrogate endpoint BCSO:0309 and prediction: a scaling relation used outside its fitted range is extrapolation, and the class exists partly to make that extrapolation visible and refusable (A50).

## 4. Necessary conditions
- Two measured quantities, one of which is a size or resource measure, with declared units (A43).
- Data spanning a range of the size variable wide enough to estimate the exponent; a relation fitted over a narrow range is not a scaling relation but a local linearization.
- A declared functional form and fitted parameters with uncertainty, since the claim is quantitative.
- A declared population and range of validity, because exponents differ between taxa, between ontogeny and interspecies comparison, and between organ systems (A31).

## 5. Required attributes
- `dependent_quantity` with unit, `size_variable` with unit, `form` (power law, log-linear, saturating), `exponent` with confidence interval, `coefficient` with unit, `size_range_covered`, `population_ref`, `method` (regression type, whether on log axes), `residual_structure`, `scale` (A37).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- derived from (BCSOR:101) BCSO:0097 Measurement record: fitted from measurements across sizes, so the sampling and measurement procedure are part of the claim.
- is about (BCSOR:103) BCSO:0276 Scale: the relation's subject is how a quantity depends on scale.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the fitted range and population are the limits of use.
- contributes to (BCSOR:025) BCSO:0401 Dose adjustment: allometric scaling is the quantitative basis of weight-based and body-surface-area dosing.
- maps to (BCSOR:064) BCSO:0601 Kinetic covariate: the pharmacokinetic form in which it is actually applied.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the exponent is estimated and its canonical value is disputed.
- Incoming: Functional unit BCSO:0505 supplies one of the quantities that scales; Model development BCSO:0830 in M27 is where such a relation is fitted and validated.

## 7. Domain profile bindings
Not warranted: a scaling relation is a fitted quantitative model with no clinical terminology code; its variables carry unit and quantity-kind codes through the measurement classes, and the relation itself lives in the model layer of a profile.

## 8. Physiological exemplar
Kleiber's relation. Across species spanning many orders of magnitude of mass, basal metabolic rate scales approximately as body mass to the power 0.75 rather than the 0.67 that pure surface-area geometry predicts, a regularity first established systematically by Kleiber [S1, high] and given a widely cited mechanistic account in terms of space-filling fractal distribution networks by West, Brown and Enquist [S2, high]. The exponent is contested: re-analyses report values that differ between taxa and that are not always statistically distinguishable from 2/3, and the universality claim has been directly challenged [S3, moderate]. In pharmacokinetics the same form is used operationally: clearance is commonly scaled as body weight to the power 0.75 and volume of distribution as weight to the power 1, which is standard practice in paediatric and population pharmacokinetic modelling [S4, moderate]. Body surface area dosing in oncology is the older variant, which corresponds to an exponent near 0.67 and which has been criticized for reducing neither interindividual variability in exposure nor toxicity as intended [S5, moderate]. In the haemorrhage case the relation is what makes weight-based dosing of noradrenaline, transfusion volumes and fluid boluses transferable between a 60 kilogram and a 110 kilogram patient, and it is also why the transfer is only approximate: the weight-based noradrenaline range used at the bedside is not the dose range on the United States label, which is stated in micrograms per minute, and mixing the two is a unit error with a clinical consequence [S6, high] [authoring judgment].

## 9. Failure and pathophysiology
Three failures. Extrapolation beyond the fitted range: an exponent fitted across adults applied to neonates, where maturation of clearance pathways dominates size and a size-only model is wrong [S4, moderate]. Confusing within-individual with between-individual scaling: an interspecies exponent does not describe how one organism's metabolic rate changes as it grows, and the two are different relations (A50 transportability). Unit and form errors: fitting a power law by ordinary least squares on log axes estimates the geometric-mean relation and back-transformation introduces bias, and reporting an exponent without the coefficient and its unit makes the relation unusable (A43). The clinical version of the last is a weight-based dose quoted as if it were a label dose, which the RC-3.0 Tier 1 gate found for noradrenaline [S6, high].

## 10. Observables and measurement
The two quantities, measured by declared procedures across a size range, usually plotted and fitted on logarithmic axes where a power law is a straight line with slope equal to the exponent. What must be reported: the exponent with its confidence interval, the coefficient with its unit, the range of the size variable, the regression method, and the residual structure, since systematic curvature on log axes means the power law is the wrong form rather than a noisy fit [S3, moderate]. The common failure is reporting a fitted exponent as a constant of nature.

## 11. Temporal behaviour
A scaling relation is not a time-dependent object, but it has two temporal readings that must be kept apart: the cross-sectional relation across individuals or species at one time, and the ontogenetic relation as one individual grows, where maturation adds a time-dependent term. In paediatric pharmacokinetics the standard treatment is to multiply the size term by a maturation function of post-menstrual age, which is an explicit statement that size alone does not capture the growth trajectory [S4, moderate].

## 12. Clinical reasoning use
Question: how does this quantity change with the size of the system, and is the patient in front of me inside the range where that relation was established? The error from ignoring the class is dosing or predicting as if quantities were proportional to size when they are not, with an exponent of 0.75 and an assumed exponent of 1 differing by about 40 per cent over a four-fold weight range; the error from over-applying it is using a size relation where maturation, body composition or disease dominates [S4, moderate] [S5, moderate].

## 13. Intervention and pharmacological evidence
Allometric scaling of clearance with an exponent of 0.75 is the recommended default in paediatric population pharmacokinetic modelling and in regulatory guidance on paediatric dose selection, used with a maturation function in the young [Evidence: guideline] [S4, moderate]. Body surface area dosing in cytotoxic chemotherapy remains in use while the evidence that it reduces exposure variability is weak and some agents are now dosed on a flat or genotype-guided basis instead [Evidence: observational] [S5, moderate]. Weight-based dosing of vasoactive infusions is near-universal practice in critical care while the United States noradrenaline label states doses in micrograms per minute, so the two conventions coexist and must be distinguished in any order [Evidence: guideline] [S6, high].

## 14. Non-biological realization
Neural scaling laws relating loss to model parameters, data and compute, typically fitted as power laws with exponents estimated over several orders of magnitude and with an irreducible-loss term, and used to extrapolate; the same failure modes appear, with extrapolation beyond the fitted range the dominant one, and with the fitted exponent sensitive to the range and to the optimizer. The mathematical object is the same, so the mapping is reuse rather than analogy. Mapping kind: identity or reuse for the mathematical object; TM0. [authoring judgment]

## 15. Mathematical representation
Y = a * M^b, equivalently log Y = log a + b * log M, where Y is the dependent quantity, M the size or resource variable, b the scaling exponent and a the coefficient, whose unit is that of Y divided by that of M to the power b. Estimation is by regression on log axes, which estimates a multiplicative-error model; prediction intervals must be back-transformed accordingly. Diagnostics are the residual pattern on log axes, the confidence interval of b, and the comparison of b with the candidate theoretical values: 1 for isometry, 2/3 for surface-area scaling, 3/4 for Kleiber scaling.
Two derived forms are used in practice. Pharmacokinetic size scaling: CL_i = CL_std * (W_i / W_std)^0.75 and V_i = V_std * (W_i / W_std)^1, with W_std conventionally 70 kilograms, which makes clearance per kilogram fall as weight rises and is why children need higher per-kilogram doses than adults [S4, moderate]. Maturation: CL_i is multiplied by a sigmoidal function of post-menstrual age, so that size and maturation are separate terms rather than one fitted exponent. Saturating alternatives (log-linear, Michaelis-Menten-like, or a power law with an additive floor) should be compared, since reporting a power law without testing an alternative form is a common error.

## 16. Parameters and ranges
- Kleiber exponent for basal metabolic rate against body mass | b_Kleiber | about 0.75 (contested; re-analyses report values spanning roughly 0.67 to 0.78 and differing between taxa) | dimensionless | [S1, high]
- exponent conventionally used for clearance scaling with body weight | b_CL | 0.75 | dimensionless | [S4, moderate]
- exponent conventionally used for volume of distribution scaling with body weight | b_V | 1 | dimensionless | [S4, moderate]
- standard reference weight in allometric pharmacokinetic models | W_std | 70 | kg | [S4, moderate]
- exponent implied by pure surface-area (body surface area) dosing | b_BSA | about 0.67 | dimensionless | [S5, moderate]
- general power-law form | Y(M) | a multiplied by M raised to the power b | units of Y | [authoring judgment]

## 17. Computational realization
A `ScalingRelation` record `{dependent_quantity with unit, size_variable with unit, form, exponent with interval, coefficient with unit, size_range, population, method, residual_diagnostics}`. RT05 (semantic validator) refuses to apply a relation outside its declared size range or population (A50), refuses an exponent reported without its coefficient and units, and refuses to mix a weight-normalized and an absolute dose convention in one order (A43); RT07 (reasoning engine) propagates the exponent's uncertainty into any predicted quantity rather than treating the exponent as exact; RT13 (audit) records which relation a computed dose came from. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It is read by P012 MappingEntitled, since using a relation fitted in one population for another is precisely a mapping whose entitlement must be checked, and by P013 ReplayValid, since a dose computed from a scaling relation is reproducible only if the relation and its version are pinned. [authoring judgment]

## 19. Executable check
`validate_scaling(relation)` refuses a relation with no declared size range or population, refuses an exponent reported without a confidence interval, refuses a coefficient without a unit, and refuses a power-law claim whose residuals on log axes show systematic curvature, returning "wrong functional form" instead. `apply_scaling(relation, subject)` refuses to evaluate the relation for a subject outside the fitted size range and returns UNKNOWN with the distance outside the range.

## 20. Falsifier
If, with both quantities measured by the declared procedures across the declared range, the log-log relation showed systematic curvature or an exponent whose confidence interval excluded the stated value, the relation as stated is wrong for that population. If predictions made from an exponent fitted in one population were systematically biased in another, the transportability assumption attached to the relation is refuted for that pair (A50).

## 21. Competency questions
- How does this quantity change when the system is twice as large, and with what uncertainty?
- Is this patient, species or configuration inside the range where the exponent was estimated?
- Is the dose in front of me weight-normalized or absolute, and which convention does its source state?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the size range and population of validity are declared with the exponent.
- A37 Multi-scale consistency: a relation fitted across species is not used as a within-individual growth relation, and vice versa.
- A43 Unit compatibility: the coefficient carries a unit determined by the exponent, and weight-normalized and absolute quantities are never mixed.
- A50 Transportability burden: applying a relation to a new population is a transport claim that must be stated and justified.

## 23. Source register
- S1: Kleiber M, 1932, Body size and metabolism, Hilgardia 6(11):315 to 353.
- S2: West GB, Brown JH and Enquist BJ, 1997, A general model for the origin of allometric scaling laws in biology, Science 276(5309):122 to 126.
- S3: White CR and Seymour RS, 2003, Mammalian basal metabolic rate is proportional to body mass to the power two-thirds, Proceedings of the National Academy of Sciences USA 100(7):4046 to 4049.
- S4: Anderson BJ and Holford NHG, 2008, Mechanism-based concepts of size and maturity in pharmacokinetics, Annual Review of Pharmacology and Toxicology 48:303 to 332.
- S5: Felici A, Verweij J and Sparreboom A, 2002, Dosing strategies for anticancer drugs: the good, the bad and body-surface area, European Journal of Cancer 38(13):1677 to 1684.
- S6: Noradrenaline (norepinephrine) bitartrate injection product labelling, as published on DailyMed (US National Library of Medicine); dosage stated in micrograms per minute rather than per kilogram per minute; label version and section to confirm.

## 24. Known gaps and limitations
Release finding: the definition's "power-law or other systematic relation" is broad enough to include any fitted relation involving a size variable, which makes the class hard to bound; the record keeps the required attributes strict (exponent, coefficient with unit, range, population) so that an instance is at least checkable, but a reviewer may prefer to restrict the definition to power-law forms and let other functional forms sit with Prediction model BCSO:0376. The parent is the upper-level Information content entity, which is right for the model-object reading and means the class inherits no required attributes from a BCSO parent, the same structural point recorded for Attractor BCSO:0500. The canonical 0.75 exponent is contested in the literature and the record grades it as a high-confidence citation to Kleiber for the original finding while carrying the dispute explicitly in field 8 and in the parameter row, rather than presenting it as settled. Wanted relation: a "fitted over range" relation carrying an interval of the independent variable; BCSOR:066 has boundary condition points at Boundary condition BCSO:0213 and the interval itself has to live in the required attributes.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
