---
id: BCSO:0332
label: Exogenous feedback suppression
module: M05
parent: BCSO:0064
constraints: A07, A36, A45
predicates: none
links:
  - BCSOR:121 BCSO:0655 | modulates: the externally supplied messenger suppresses the axis that normally produces it
  - BCSOR:026 BCSO:0035 | mediated by: the suppression is carried by the axis's own negative feedback, working as designed on a signal of external origin
  - BCSOR:024 BCSO:0440 | causes: the system becomes dependent on continued external supply for normal function
  - BCSOR:028 BCSO:0088 | manifests as: abrupt withdrawal after suppression manifests as an acute failure of the axis, such as adrenal crisis
  - BCSOR:041 BCSO:0579 | requires precondition: a sustained supra-physiological exposure to the external messenger must have occurred
  - BCSOR:025 BCSO:0409 | contributes to: the existence of suppression is why a titration rule for these agents is a taper rather than a stop
  - BCSOR:064 BCSO:0335 | maps to: axis suppression is the endocrine form of physical dependence
---
# BCSO:0332 Exogenous feedback suppression

## 1. Identity
ID BCSO:0332, label Exogenous feedback suppression, module M05 Stress, Adaptation & Compensation, release parent BCSO:0064 Adaptation, tier 2.
Release definition (RC-3.0 draft): "Adaptation in which an externally supplied messenger engages axis feedback, downregulating endogenous emitters so that abrupt withdrawal leaves a deficient axis."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process (an adaptation occurring over time), consistent with the parent Adaptation BCSO:0064. The resulting state, a suppressed axis with reduced output capacity, is a distinct thing and is held as a system state; conflating the two makes it impossible to say when the suppression has resolved. [authoring judgment]

## 3. Scope and distinctions
An instance names the axis, the externally supplied messenger, the exposure (dose, duration, route), the suppressed endogenous emitters, and the evidence of reduced endogenous output. The canonical instance is hypothalamic-pituitary-adrenal suppression by exogenous glucocorticoid; others are gonadal axis suppression by exogenous androgens or combined oral contraceptives, and thyroid axis suppression by exogenous levothyroxine.
- Adaptation BCSO:0064: the parent. This is adaptation of a regulatory axis to a signal whose source is outside the loop.
- Target down-regulation BCSO:0339: a change in receptor number at the effector. Here the change is in the upstream emitters (CRH, ACTH) and eventually in the gland itself, not in the receptors for the agent, which is the separating test.
- Tolerance BCSO:0076 and Desensitization BCSO:0328: loss of response to the agent. In axis suppression the response to the agent is preserved; what is lost is the system's ability to supply the signal itself.
- Physical dependence BCSO:0335: the generic disposition revealed by withdrawal; this class is its axis-level mechanism and supplies the explanation that dependence alone does not.
- Rebound effect BCSO:0337: an overshoot above baseline after withdrawal. Axis suppression gives the opposite, an undershoot, which is why the two are separate classes.
- Counter-regulatory signalling BCSO:0311: opposing signals mobilized against a perturbation; axis suppression is the quietening of a signal, not the recruitment of an opposing one.

## 4. Necessary conditions
- An axis with negative feedback from the messenger to its own upstream emitters: without that loop there is nothing for an external supply to engage.
- External supply of the messenger, or of an agonist the feedback sensor cannot distinguish from it.
- Exposure sufficient in amount and duration to reduce endogenous production: a single dose does not suppress a healthy axis measurably.
- A demonstrable or presumed deficit on withdrawal, which is what makes the adaptation clinically consequential (A36: reversibility is not symmetric in time).

## 5. Required attributes
- `axis_ref`, `agent_ref`, `dose_equivalent`, `duration`, `route`, `suppressed_emitters[]`, `recovery_evidence` (stimulation test result or clinical course), `expected_recovery_horizon`, `population_context` (A45), `time` (A02).

## 6. Connections
- is_a BCSO:0064 Adaptation (release parent).
- modulates (BCSOR:121) BCSO:0655 Signalling axis: the external messenger changes the axis's own output, which is the defining action.
- mediated by (BCSOR:026) BCSO:0035 Negative feedback: the loop does exactly what it is for; the pathology is in the source of the signal, not in the loop.
- causes (BCSOR:024) BCSO:0440 Support dependence: asserted under the mechanistic model in field 8 (A14); the system now needs the external supply to meet demand.
- manifests as (BCSOR:028) BCSO:0088 Acute failure: adrenal crisis on abrupt withdrawal or under stress.
- requires precondition (BCSOR:041) BCSO:0579 Exposure: sustained supra-physiological exposure.
- contributes to (BCSOR:025) BCSO:0409 Titration rule: the taper exists because of this class.
- maps to (BCSOR:064) BCSO:0335 Physical dependence: the endocrine instance of that disposition.
- Incoming: Weaning BCSO:0442 and De-escalation BCSO:0415 in M10 and M09 must read this class before stopping an agent.

## 7. Domain profile bindings
A clinical profile can bind the resulting state: SNOMED CT and ICD-10 carry drug-induced adrenocortical insufficiency (ICD-10 E27.3, drug-induced adrenocortical insufficiency), which codes the deficit rather than the adaptation process [S1, moderate]. The process itself has no code, and the agent and exposure bind through medication and administration resources.

## 8. Physiological exemplar
Hypothalamic-pituitary-adrenal axis: cortisol normally exerts negative feedback on hypothalamic CRH and pituitary ACTH. Exogenous glucocorticoid is sensed by the same receptors, so CRH and ACTH output falls, and with prolonged exposure the adrenal cortex itself atrophies; on abrupt withdrawal the axis cannot produce cortisol, and demand rises exactly when the patient is stressed [S2, high] [S3, high]. A systematic review and meta-analysis of adrenal insufficiency after corticosteroid use found a substantial pooled percentage of patients with biochemical adrenal insufficiency across routes and indications, with risk rising with dose and duration and present even with inhaled and topical administration, and no dose or duration below which the risk is zero [S4, high]. The gonadal analogue is suppression of LH and FSH and of spermatogenesis by exogenous androgen [S2, high].

## 9. Failure and pathophysiology
Three failures. First, abrupt withdrawal: hypotension, hyponatraemia, hypoglycaemia and shock, which is a hypoadrenal crisis and can be fatal, and which presents as a shock state whose cause is invisible unless the drug history is taken [S3, high]. Second, insufficient stress-dose cover during an intercurrent illness or surgery in a patient on long-term steroid [S3, high]. Third, the reasoning failure: a patient in shock on chronic steroid whose pressor requirement is attributed entirely to sepsis, when axis suppression is a treatable contributor [S5, moderate] [authoring judgment].

## 10. Observables and measurement
Endogenous output is measured directly (morning serum cortisol, ACTH) and dynamically with a stimulation test: the short Synacthen test uses 250 micrograms of cosyntropin with cortisol measured at 30 and 60 minutes, and an adequate peak response excludes significant adrenal insufficiency, with laboratory- and assay-specific thresholds that must be declared with the result [S3, high] [S6, moderate]. The agent itself interferes: most glucocorticoids cross-react in cortisol assays or suppress the measurement, so the sampling conditions have to be stated (A44).

## 11. Temporal behaviour
Onset over days to weeks of exposure; recovery takes much longer and in an asymmetric order: CRH and ACTH output recovers before adrenal responsiveness, so the axis can take months, occasionally up to a year, to normalize after prolonged suppression [S2, high] [S3, high]. This asymmetry is the practical core of the class: suppression is fast and recovery is slow, so a taper cannot be the time-reverse of the build-up (A36).

## 12. Clinical reasoning use
Question: can this agent be stopped, and if not, what does the system still need from outside? The error from ignoring the class is stopping a steroid at discharge, or failing to give stress-dose cover, in a patient whose axis cannot answer the demand; the error from over-applying it is indefinite continuation of a drug on the assumption that the axis will never recover, which keeps the suppression in place [S3, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Tapering rather than abrupt cessation after sustained therapy, and stress-dose cover during intercurrent illness, are recommended practice resting on physiology and observational data rather than randomized comparison; no single taper schedule is established [Evidence: expert consensus] [S3, high]. Glucocorticoid product labels carry an explicit warning that abrupt withdrawal after prolonged therapy may produce adrenal insufficiency and that withdrawal should be gradual [Evidence: guideline] [S7, high] (label section to confirm). In septic shock, hydrocortisone improves time to shock reversal and, in the APROCCHSS trial with fludrocortisone, reduced mortality, which is the therapeutic counterpart when the axis cannot answer the demand [Evidence: RCT] [S5, moderate].

## 14. Non-biological realization
An internal regulator that atrophies while an external override supplies its signal: an autoscaler left pinned by a manual capacity floor stops learning the demand pattern, a human skill maintained only by a decision-support tool decays, a cache warmed only by an external job fails when the job is removed. The signature is the same, that removing the override exposes a deficit built up while it was in place. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A two-level axis with feedback: dE/dt = k_E * g(S_total) - lambda_E * E for the emitter output E, where S_total = S_endogenous + S_exogenous is what the sensor reads and g is a decreasing function of it; and dG/dt = k_G * E - lambda_G * G for gland capacity G, which follows emitter drive with a long time constant. With S_exogenous held above the set point, g(S_total) falls towards zero, E decays to near zero with time constant 1/lambda_E, and G follows with 1/lambda_G, where 1/lambda_G is much larger than 1/lambda_E. On withdrawal, S_total collapses and the recovery is rate-limited by G, giving the observed asymmetry: suppression time scale 1/lambda_E, recovery time scale 1/lambda_G. The taper is the input schedule S_exogenous(t) that keeps S_total above the deficiency threshold while E and then G recover.

## 16. Parameters and ranges
- prednisolone-equivalent daily dose above which clinically important suppression becomes likely with sustained use | D_supp | about 5 to 7.5 (no threshold below which risk is zero) | mg prednisolone equivalent per day | [S4, high]
- duration of therapy beyond which tapering is conventionally advised | T_taper | about 3 | weeks | [S3, high]
- cosyntropin dose in the standard short stimulation test | D_ACTH | 250 | microgram | [S3, high]
- time to axis recovery after prolonged suppression | T_recovery | weeks to about 12 months | months | [S3, high]
- order of recovery | seq_recovery | ACTH before adrenal cortisol response (emitter before gland) | form | [S2, high]

## 17. Computational realization
An `AxisSuppression` assertion `{axis, agent, dose_equivalent, duration, route, evidence, expected_recovery_horizon}` attached to the medication record and surviving discharge. RT05 (semantic validator) refuses a stop order for an agent with a recorded suppressing exposure unless a taper or a stress-cover plan is attached; RT07 (reasoning engine) adds axis insufficiency to the differential for shock whenever such an exposure exists; RT11 (monitor) keeps the obligation open across the recovery horizon rather than closing it at discharge. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It is a counterexample generator for P009 Recovered: a patient can meet every visible recovery criterion while the axis remains suppressed, so the profile's reserve term must include axis capacity. It also constrains P007 ActionAdmissible, since stopping the agent is not admissible while the deficit stands. [authoring judgment]

## 19. Executable check
`validate_axis_suppression(record)` refuses an assertion with no axis, agent or exposure duration, and refuses to treat a single random cortisol drawn while the patient is on a cross-reacting glucocorticoid as evidence of recovery. `admissible_stop(agent, record)` refuses an abrupt stop when a suppressing exposure is documented and no taper or stress-cover plan exists, and returns UNKNOWN when the exposure history is incomplete.

## 20. Falsifier
If, after a documented suppressing exposure, endogenous emitter output and stimulated gland response were at reference level throughout and no deficit appeared on abrupt withdrawal under a stressor, the axis was not suppressed by that exposure. If recovery were routinely observed in the reverse order, with gland responsiveness returning before emitter output, the mechanism in field 15 is wrong.

## 21. Competency questions
- Can this agent be stopped now, and if not, what schedule returns the axis to self-supply?
- Does this patient need stress-dose cover for the current illness or procedure?
- Is the current shock state partly a deficit the axis can no longer answer?

## 22. Axiom bindings
- A07 Compensation distinction: external supply holds output while endogenous capacity is absent, which is not recovery and must not be read as one.
- A36 Reversibility awareness: suppression and recovery have different time constants, so a plan cannot assume the path back mirrors the path in.
- A45 Reference contextuality: cortisol thresholds and stimulation-test cut-offs are assay- and population-specific and must be declared with the result.

## 23. Source register
- S1: World Health Organization, International Statistical Classification of Diseases and Related Health Problems, 10th revision, code E27.3 drug-induced adrenocortical insufficiency; version and page to confirm.
- S2: Brunton LL, Hilal-Dandan R and Knollmann BC (editors), 2017, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; ACTH, adrenocortical steroids and their synthetic analogues, including withdrawal and axis suppression; edition and page to confirm.
- S3: Bornstein SR, Allolio B, Arlt W et al., 2016, Diagnosis and treatment of primary adrenal insufficiency: an Endocrine Society clinical practice guideline, Journal of Clinical Endocrinology and Metabolism 101(2):364 to 389.
- S4: Broersen LHA, Pereira AM, Jorgensen JOL and Dekkers OM, 2015, Adrenal insufficiency in corticosteroids use: systematic review and meta-analysis, Journal of Clinical Endocrinology and Metabolism 100(6):2171 to 2180.
- S5: Annane D, Renault A, Brun-Buisson C et al., 2018, Hydrocortisone plus fludrocortisone for adults with septic shock (APROCCHSS), New England Journal of Medicine 378(9):809 to 818.
- S6: Charmandari E, Nicolaides NC and Chrousos GP, 2014, Adrenal insufficiency, Lancet 383(9935):2152 to 2167.
- S7: Prednisone and prednisolone product labelling, as published on DailyMed (US National Library of Medicine); warnings on adrenal insufficiency and gradual withdrawal after prolonged therapy; label version and section to confirm.

## 24. Known gaps and limitations
Release finding: the label "Exogenous feedback suppression" and the definition both describe the glucocorticoid case well but the definition's "endogenous emitters" assumes a hierarchical axis, which leaves locally regulated systems (for example suppression of a paracrine signal) at the edge of the class; the record restricts itself to axis-level instances. The parent Adaptation BCSO:0064 again carries a connotation of improved fit that does not hold here, the same finding recorded in Desensitization BCSO:0328. The dose and duration thresholds in field 16 are conventions used to structure practice, not thresholds below which risk is absent, and the meta-analysis explicitly refuses to name a safe dose [S4, high]. Wanted relation: a "suppresses output of" relation distinguishing loss of signal supply from loss of response; BCSOR:121 modulates covers both and loses the direction.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
