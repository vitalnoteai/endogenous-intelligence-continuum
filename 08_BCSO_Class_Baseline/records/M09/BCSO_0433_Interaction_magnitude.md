---
id: BCSO:0433
label: Interaction magnitude
module: M09
parent: BCSO:0580
constraints: A31, A43, A45, A49
predicates: none
links:
  - BCSOR:101 BCSO:0580 | derived from: it is computed as the ratio of two exposure metric values of the victim, with and without the perpetrator
  - BCSOR:102 BCSO:0408 | indicator of: the ratio is the quantitative statement of a pharmacokinetic interaction
  - BCSOR:103 BCSO:0416 | is about: the magnitude is attributed to a named perpetrator acting on a named victim
  - BCSOR:025 BCSO:0401 | contributes to: the fold change sizes the dose adjustment of the victim agent
  - BCSOR:066 BCSO:0213 | has boundary condition: the ratio holds only for the dose, route, duration, population and victim probe under which it was measured
---
# BCSO:0433 Interaction magnitude

## 1. Identity
ID BCSO:0433, label Interaction magnitude, module M09 Intervention & Treatment Logic, release parent BCSO:0580 Exposure metric, tier 3.
Release definition (RC-3.0 draft): "Ratio of a victim's exposure metric with versus without the perpetrator under declared conditions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a dimensionless ratio of two exposure metric values, carried with the conditions under which it was measured. The release parent Exposure metric BCSO:0580 fits only loosely, because the instance is a ratio of two such metrics rather than one exposure value; this is recorded as a release finding in field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the victim agent and its exposure metric (AUC, C_max or trough), the perpetrator with its dose, route and duration, the study design, the population, and the geometric mean ratio with a 90 percent confidence interval. Regulatory practice classifies perpetrators by this ratio: for an inhibitor, a 5-fold or greater increase in victim AUC is strong, 2-fold to less than 5-fold moderate, and 1.25-fold to less than 2-fold weak; for an inducer, decreases of 80 percent or more, 50 to less than 80 percent, and 20 to less than 50 percent are strong, moderate and weak respectively [S2, high] [S3, moderate].
- Pharmacokinetic interaction BCSO:0408: the interaction itself. This class is its size.
- Pharmacodynamic interaction BCSO:0407: effect-level interaction at unchanged exposure; an exposure ratio says nothing about it, and the two must not be mixed in one number.
- Interaction perpetrator BCSO:0416 and Interaction victim BCSO:0417: the two roles the ratio is indexed to. The ratio is not symmetric and swapping the roles is a different quantity.
- Exposure metric BCSO:0580 and Cumulative exposure BCSO:0592: single-agent exposure quantities, the inputs to the ratio.
- Bioequivalence BCSO:0615: the same ratio machinery with an equivalence rather than a difference question, and with acceptance limits instead of a classification.
- A fold change in effect, as opposed to exposure, is Interaction magnitude only if the profile declares an effect metric; the release definition is written on exposure.

## 4. Necessary conditions
- A named victim agent with a declared exposure metric and unit (A43).
- A named perpetrator with its dose, route and duration of co-administration.
- Exposure measured, or modelled, in both the presence and absence of the perpetrator in comparable subjects or periods (A45).
- Declared conditions: study design, population, co-medications, timing of administration relative to the victim dose.
- An uncertainty statement, conventionally a 90 percent confidence interval on the geometric mean ratio.

## 5. Required attributes
- `victim_ref`, `perpetrator_ref`, `metric` (AUC, C_max, C_trough), `ratio` with 90 percent interval, `design` (crossover, parallel, modelled), `n`, `population_ref`, `perpetrator_dose` and `duration`, `timing_offset`, `pathway` (enzyme or transporter), `source_evidence_ref`.

## 6. Connections
- is_a BCSO:0580 Exposure metric (release parent, M21).
- derived from (BCSOR:101) BCSO:0580 Exposure metric: the two exposure values it divides are themselves exposure metrics, which is why its parent is that class.
- indicator of (BCSOR:102) BCSO:0408 Pharmacokinetic interaction: the ratio is how the interaction is stated quantitatively and how it is classified as weak, moderate or strong.
- is about (BCSOR:103) BCSO:0416 Interaction perpetrator: the magnitude is always attributed to a named perpetrator in a named direction.
- contributes to (BCSOR:025) BCSO:0401 Dose adjustment: a ratio outside the declared tolerance is what justifies a dose change or a change of agent.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the conditions of measurement limit its transport to other doses, routes, populations and victim substrates.
- Incoming: Pathway inhibition BCSO:0606 and Pathway induction BCSO:0605 are the mechanisms whose size this ratio reports; Interaction victim BCSO:0417 is the role whose exposure is measured.

## 7. Domain profile bindings
Not warranted: the ratio is a study-derived quantity rather than a coded concept; the agents it names carry drug codes in a profile, while the ratio itself is a typed numeric result with its conditions.

## 8. Physiological exemplar
Enzyme-mediated interaction sizing is the canonical case: a strong CYP3A4 inhibitor raises the AUC of a sensitive CYP3A4 substrate by 5-fold or more, a classification regulators use to set labelling and dose advice [S2, high]. In the shock case the class applies to the critically ill patient whose clearance has fallen for other reasons: reduced hepatic and renal perfusion in shock changes victim exposure without any perpetrator, so a measured ratio in such a patient confounds the interaction with the illness unless the comparison period is matched [S4, moderate] [authoring judgment]. Noradrenaline itself is a poor victim example because it is cleared by rapid enzymatic degradation with a half-life of about 2 to 3 minutes and is titrated to effect, so an exposure ratio is neither measured nor needed at the bedside [S5, moderate].

## 9. Failure and pathophysiology
The ratio misleads when the comparison arms differ in anything but the perpetrator, which is routine in intensive care where clearance moves with perfusion and organ support [S4, moderate]. It fails when the probe substrate is not representative of the victim of interest, since substrates differ in the fraction of their clearance passing through the affected pathway [S2, high]. It fails when C_max and AUC move in different directions, as with a change in absorption rate, and only one is reported [S2, high]. Reasoning fails when a ratio from healthy volunteers is transported to a patient with reduced organ function without a transport argument (A50) [authoring judgment].

## 10. Observables and measurement
Measured as the geometric mean ratio of victim AUC, C_max or trough concentration between the co-administered and control conditions, conventionally with a 90 percent confidence interval, from a crossover study, a parallel study, or a physiologically based pharmacokinetic simulation that has been verified against clinical data [S2, high] [S3, moderate].

## 11. Temporal behaviour
Magnitude depends on time: inhibition appears within one to a few doses of the perpetrator and tracks its own exposure, while induction develops over days as enzyme protein accumulates and resolves over a similar period after withdrawal; a ratio measured before the induction steady state understates the eventual magnitude [S2, high] [S6, high].

## 12. Clinical reasoning use
Question: how much does this co-medication change the victim's exposure, and is that enough to change the dose, the monitoring or the agent? The error from ignoring the class is treating interactions as a yes-or-no list, which gives the same weight to a 1.3-fold and a 10-fold change; the release row's why_needed, that the ratio classifies interactions and sizes dose changes, holds [S1, high].

## 13. Intervention and pharmacological evidence
Regulatory classification of perpetrators into strong, moderate and weak by fold change in substrate AUC, and the use of index substrates and index perpetrators, is established guidance [Evidence: guideline] [S2, high] [S3, moderate]. Dose adjustment recommendations in product labelling are derived from these ratios, with physiologically based modelling accepted for some untested combinations [Evidence: guideline] [S2, high]. In critical illness, exposure changes arising from altered clearance rather than from a perpetrator are substantial and are not interactions [Evidence: observational] [S4, moderate].

## 14. Non-biological realization
The fold change in a service's load or latency caused by a co-tenant, measured with and without the co-tenant under declared traffic. The release row's translation note names exactly this fold change in influence caused by a co-input, and the same conditionality applies: a ratio measured at one traffic level does not transfer to another [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
R = M_victim(with perpetrator) / M_victim(without perpetrator), where M is a declared exposure metric of one quantity kind, reported as a geometric mean ratio with a 90 percent interval; R = 1 is no interaction. For a victim whose clearance is a sum of pathways, the AUC ratio under complete inhibition of one pathway is R = 1/(1 − f_m), where f_m is the fraction of clearance through that pathway, so sensitivity to a perpetrator is set by f_m [S2, high] [S6, high]. A required dose scaling to restore the original exposure is 1/R for a linear victim (A43 on the dose unit).

## 16. Parameters and ranges
- AUC ratio defining a strong inhibitor of a pathway | R_AUC_strong | 5 or above | dimensionless | [S2, high]
- AUC ratio defining a moderate inhibitor | R_AUC_moderate | 2 to below 5 | dimensionless | [S2, high]
- AUC ratio defining a weak inhibitor | R_AUC_weak | 1.25 to below 2 | dimensionless | [S2, high]
- AUC reduction defining a strong inducer | dAUC_strong_ind | 80 or more | percent decrease | [S2, high]
- interaction magnitude under no interaction | R_null | 1 | dimensionless | [S2, high]
- AUC ratio under complete inhibition of one clearance pathway | R_fm | 1/(1 − f_m) | dimensionless | [S6, high]
- noradrenaline elimination half-life, for why exposure ratios are not used for titrated pressors | t_half_NE | about 2 to 3 | min | [S5, moderate]

## 17. Computational realization
An `InteractionMagnitude` value object: victim, perpetrator, metric, ratio with interval, conditions, evidence reference. RT04 (type and unit checker) refuses a ratio whose numerator and denominator are different metrics or units (A43); RT05 (semantic validator) refuses a ratio with no declared perpetrator dose, duration and population, and refuses to apply a healthy-volunteer ratio to a patient record whose organ-function covariates fall outside the source population (A45, A50); RT08 (planner) derives a dose-adjustment proposal of 1/R only for a victim declared linear over the exposure range. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class; a magnitude large enough to breach an exposure target reaches P007 ActionAdmissible only through the dosing and safety terms that cite it.

## 19. Executable check
`interaction_magnitude(victim, perpetrator, metric, conditions)` returns the ratio with its interval and refuses to compute when the two exposure values use different metrics or units, when the perpetrator dose or duration is missing, when the control and treatment periods differ in a declared covariate such as renal or hepatic function, and refuses to return a classification of strong, moderate or weak when the confidence interval spans two adjacent categories.

## 20. Falsifier
If, for a victim whose clearance is known to pass almost entirely through one pathway, complete inhibition of that pathway produced an AUC ratio near 1 under well-controlled conditions, the fraction-metabolized account in field 15 would be wrong for that victim; and if replicate studies under the same declared conditions produced ratios whose intervals did not overlap, the conditions listed in field 4 would be insufficient to make the quantity reproducible.

## 21. Competency questions
- By how much does this perpetrator change the victim's exposure, on which metric, and with what interval?
- Does the magnitude cross a threshold that requires a dose change, closer monitoring or a different agent?
- Do the conditions of the source study match this patient well enough to use the number?

## 22. Axiom bindings
- A31 Boundary-condition obligation: dose, route, duration, population and probe are the declared limits of the ratio.
- A43 Unit compatibility: the ratio is formed only from two values of the same quantity kind and unit.
- A45 Reference contextuality: the "without perpetrator" denominator is a baseline that must name its population and conditions.
- A49 Estimand declaration: the exposure contrast, metric, population and horizon are part of the quantity, not commentary on it.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0433.
- S2: US Food and Drug Administration, 2020, Clinical Drug Interaction Studies: Cytochrome P450 Enzyme- and Transporter-Mediated Drug Interactions, guidance for industry; section and page to confirm.
- S3: European Medicines Agency, 2012, Guideline on the investigation of drug interactions, CPMP/EWP/560/95/Rev. 1; section and page to confirm.
- S4: Smith BS, Yogaratnam D, Levasseur-Franklin KE, Forni A and Fong J, 2012, Introduction to drug pharmacokinetics in the critically ill patient, Chest 141(5):1327 to 1336.
- S5: Levy B, Fritz C, Tahon E, Jacquot A, Auchet T and Kimmoun A, 2018, Vasoplegia treatments: the past, the present, and the future, Critical Care 22(1):52, doi:10.1186/s13054-018-1967-3.
- S6: Brunton LL and Knollmann BC (editors), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapters on drug metabolism and drug interactions; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the parent Exposure metric BCSO:0580 does not fit cleanly, because an instance is a dimensionless ratio of two exposure metrics with its own conditions and uncertainty, not an exposure value; a parent such as Effect measure BCSO:0481 or a dedicated ratio class would fit better, and the mismatch shows in field 5, where almost no attribute of an exposure metric applies. Release finding: the definition says "exposure metric" and so excludes effect-level fold changes, which leaves pharmacodynamic interaction magnitude without a class; this is probably right but should be stated. The half-life for noradrenaline in field 16 is cited from a review rather than from a label. The regulatory cut-points were quoted from the author's knowledge of the 2020 FDA guidance; the section and page were not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
