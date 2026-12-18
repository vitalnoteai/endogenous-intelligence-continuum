---
id: BCSO:0335
label: Physical dependence
module: M05
parent: Disposition
constraints: A07, A36, A45
predicates: none
links:
  - BCSOR:005 BCSO:0337 | realized in: the disposition is realized in the rebound or withdrawal syndrome that follows removal
  - BCSOR:026 BCSO:0340 | mediated by: counter-adaptation such as target up-regulation is what makes continued presence necessary
  - BCSOR:041 BCSO:0579 | requires precondition: a sustained exposure long enough for counter-adaptation must have occurred
  - BCSOR:064 BCSO:0440 | maps to: physical dependence is the agent-level case of support dependence
  - BCSOR:028 BCSO:0190 | manifests as: it is recognised at the bedside through withdrawal symptoms on dose reduction or removal
---
# BCSO:0335 Physical dependence

## 1. Identity
ID BCSO:0335, label Physical dependence, module M05 Stress, Adaptation & Compensation, release parent Disposition (upper level), tier 2.
Release definition (RC-3.0 draft): "A disposition in which adaptation to an agent makes its continued presence necessary for normal function, revealed by withdrawal on removal."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A disposition, as the release parent states: a latent property of a system that is realized only when the agent is removed or reduced. Before removal it is inferred from exposure history and from counter-adaptive changes, not observed; this is why the definition pairs the disposition with its realizing event. [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the agent, the exposure history, the adapted function, and the withdrawal phenomena observed or expected on removal, with their time course. Instances: opioid dependence after sustained mu agonism; benzodiazepine dependence; dependence on beta-blockade, where abrupt cessation unmasks up-regulated beta receptors; dependence on exogenous glucocorticoid through axis suppression.
- Addiction or substance use disorder is a different thing: a behavioural syndrome of compulsive use and loss of control. Physical dependence occurs in patients taking an agent exactly as prescribed and is neither necessary nor sufficient for addiction; collapsing the two is the clinically harmful error this class exists to prevent [S1, high] [S2, high].
- Tolerance BCSO:0076: reduced response to the same dose. Dependence is the need for the dose to avoid a deficit. They usually travel together and are dissociable, which is the separating test.
- Rebound effect BCSO:0337: the process that realizes the disposition. This class is the disposition, that class is the overshoot.
- Exogenous feedback suppression BCSO:0332: one mechanism, specific to hormonal axes.
- Support dependence BCSO:0440 (M10): dependence on an external support such as a vasopressor or ventilator; the structure is the same and the agent case is this class.
- Adaptation BCSO:0064: the process that creates the disposition; the disposition itself is not a process.

## 4. Necessary conditions
- Sustained exposure sufficient for counter-adaptation: a single dose cannot produce it.
- An adapted function whose normal operation now presupposes the agent's presence.
- Withdrawal phenomena on removal or reduction, as the realizing event; the definition makes this the test, and a claimed dependence with no withdrawal on full removal is unsupported.
- Attribution to the agent rather than to the underlying condition returning, which is the main confounder and is settled by the time course and by the character of the phenomena (A45 requires the comparison baseline to be declared).

## 5. Required attributes
- `system_ref`, `agent_ref`, `exposure_history` (dose, duration, route), `adapted_function`, `withdrawal_features[]` with onset and duration, `taper_plan_ref`, `recovery_horizon`, `population_context` (A45), `time` (A02).

## 6. Connections
- is_a Disposition (release parent, upper level).
- realized in (BCSOR:005) BCSO:0337 Rebound effect: the withdrawal overshoot is the realization of the disposition.
- mediated by (BCSOR:026) BCSO:0340 Target up-regulation: counter-adaptation at the target is one mechanism that makes the agent necessary.
- requires precondition (BCSOR:041) BCSO:0579 Exposure: sustained exposure is the precondition.
- maps to (BCSOR:064) BCSO:0440 Support dependence: the same structure where the external thing is a support rather than an agent.
- manifests as (BCSOR:028) BCSO:0190 Symptom: withdrawal symptoms are how it is recognised clinically.
- Incoming: Exogenous feedback suppression BCSO:0332 maps to this class as its endocrine form; Weaning BCSO:0442 and Titration rule BCSO:0409 read it before a stop.

## 7. Domain profile bindings
A clinical profile can bind the withdrawal state: ICD-10 F11.3 and its siblings code withdrawal states by substance class, and SNOMED CT carries drug withdrawal syndrome concepts [S3, moderate]. The disposition before withdrawal has no code, which is itself the problem: the information that matters for a safe stop is the exposure history, which binds to the medication administration record rather than to a diagnosis.

## 8. Physiological exemplar
Opioids: sustained mu agonism produces compensatory up-regulation of adenylyl cyclase signalling and adaptations in locus coeruleus and other noradrenergic neurons, so removal leaves unopposed noradrenergic output; the clinical syndrome is lacrimation, rhinorrhoea, yawning, piloerection, mydriasis, sweating, abdominal cramps, diarrhoea, myalgia, anxiety and restlessness, scored at the bedside with the Clinical Opiate Withdrawal Scale [S1, high] [S4, moderate]. Onset follows the agent's half-life: within 6 to 12 hours for morphine or heroin, 24 to 48 hours for methadone, peaking at about 36 to 72 hours for short-acting agents [S1, high]. The pressor-case counterpart is beta-blockade: a patient on chronic metoprolol has up-regulated beta receptors, and abrupt cessation can precipitate tachycardia, hypertension, angina or myocardial infarction, which is why the label directs gradual reduction [S5, high] (label section to confirm) [S6, moderate].

## 9. Failure and pathophysiology
First failure: equating dependence with addiction, which drives abrupt discontinuation of an analgesic in a patient with no behavioural disorder and produces a withdrawal syndrome plus uncontrolled pain [S2, high]. Second: stopping an agent at a transition of care (admission, surgery, discharge) with no reconciliation of the exposure history, so the withdrawal presents as a new illness in a patient nobody connects to the stopped drug [authoring judgment]. Third: attributing withdrawal to relapse of the original condition and restarting at the full dose, which stabilizes the dependence without ever testing whether it has resolved.

## 10. Observables and measurement
Before removal, only the exposure history and mechanistic markers are available. On reduction, structured scales measure the realizing event: the Clinical Opiate Withdrawal Scale with its 11 items, and equivalents for alcohol (CIWA-Ar) and neonatal abstinence [S4, moderate]. The objective observables are the autonomic ones: heart rate, blood pressure, pupil size, sweating, gooseflesh, tremor. The key measurement discipline is matching the time course to the agent's half-life, which is what separates withdrawal from recurrence of the underlying condition (A44: the procedure and timing are part of the result).

## 11. Temporal behaviour
Development over days to weeks of exposure, depending on agent and dose. Realization is set by elimination kinetics: onset within a few half-lives, peak over the following day or two, resolution over days for most autonomic features, with protracted features over weeks for some agents [S1, high]. Resolution of the underlying disposition takes longer than resolution of the syndrome, which is why a taper that has reached zero is not the same as a system that no longer needs the agent (A36).

## 12. Clinical reasoning use
Question: if this agent is stopped or reduced, what will the system do, and over what time course? The error from ignoring the class is an abrupt stop, with withdrawal that is then investigated as a new disease; the error from over-applying it is continuing an agent indefinitely because a taper is inconvenient, leaving the dependence in place and the original indication untested [S2, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Gradual dose reduction rather than abrupt cessation is standard for opioids, benzodiazepines, beta-blockers and glucocorticoids, resting on pharmacology and observational series rather than randomized schedules [Evidence: expert consensus] [S2, high]. Agonist substitution works for opioid withdrawal: methadone and buprenorphine suppress withdrawal and are the mainstay of medically supervised withdrawal and maintenance [Evidence: RCT] [S7, high]. Alpha-2 agonists (clonidine, lofexidine) reduce the noradrenergic features of opioid withdrawal, which is the mechanism in field 8 treated directly [Evidence: RCT] [S7, high]. Beta-blocker labels direct gradual reduction over one to two weeks where possible, with advice to monitor and to restart if symptoms recur [Evidence: guideline] [S5, high] (label section to confirm).

## 14. Non-biological realization
A system whose calibration presupposes a component: a controller tuned with a filter in the loop oscillates when the filter is removed, a model fine-tuned against a safety classifier regresses when the classifier is taken away, a service sized against a cache fails when the cache is cold. The dependence is invisible while the component is present and is revealed only by removal, which is the structure the definition names. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Let the regulated output be y = f(u, a), where u is endogenous drive and a the agent's effect. Counter-adaptation shifts endogenous drive so that the steady state holds with the agent present: u* satisfies f(u*, a) = y_target with du*/dt = -g * (y - y_target) over the slow adaptation time constant. Dependence is the condition that f(u*, 0) is outside the target range: the adapted drive without the agent gives a displaced output. The magnitude of the withdrawal excursion is approximately |f(u*, 0) - y_target| and decays as u* re-adapts with the slow time constant, so the taper is the schedule a(t) that keeps |y - y_target| under a tolerance while u* returns to its unadapted value. This also gives the rule of thumb: the slower the adaptation time constant relative to the agent's elimination, the larger the withdrawal.

## 16. Parameters and ranges
- onset of opioid withdrawal after the last dose of a short-acting agonist | T_onset_opioid | about 6 to 12 | h | [S1, high]
- peak of opioid withdrawal for short-acting agonists | T_peak_opioid | about 36 to 72 | h | [S1, high]
- onset of withdrawal after a long-acting agonist (methadone) | T_onset_methadone | about 24 to 48 | h | [S1, high]
- Clinical Opiate Withdrawal Scale item count | N_COWS | 11 | items | [S4, moderate]
- beta-blocker withdrawal period advised before full cessation | T_taper_BB | about 7 to 14 | d | [S5, high]
- relation between adaptation and elimination time constants that sets withdrawal magnitude | ratio_tau | tau_adaptation divided by tau_elimination; large values give a large excursion | dimensionless | [authoring judgment]

## 17. Computational realization
A `PhysicalDependence` assertion `{system, agent, exposure_history, adapted_function, expected_withdrawal[], taper_ref, recovery_horizon}` derived automatically from the administration record where exposure crosses declared thresholds. RT05 (semantic validator) refuses a discontinuation order for such an agent without an attached taper or substitution plan; RT07 (reasoning engine) places withdrawal in the differential whenever the time course after a stop matches the agent's kinetics; RT11 (monitor) keeps the withdrawal window open across transitions of care rather than closing it at discharge. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It is a standing counterexample for P009 Recovered, since a system on a stable dose can meet every visible criterion while the disposition remains, and it constrains P007 ActionAdmissible, where "stop the drug" is inadmissible without a schedule. [authoring judgment]

## 19. Executable check
`validate_dependence(assertion)` refuses an assertion with no exposure history, refuses to infer dependence from the diagnosis of a substance use disorder alone, and refuses to attribute post-stop features to withdrawal when their onset does not fit the agent's elimination kinetics. It returns UNKNOWN rather than FALSE when the agent has never been reduced, because the disposition is only realized on removal.

## 20. Falsifier
If full and abrupt removal of the agent, after a documented sustained exposure, produced no withdrawal phenomena and no loss of the adapted function over several elimination half-lives, the system was not physically dependent on it. If the phenomena appeared on a time course unrelated to the agent's kinetics and matched the natural history of the underlying condition instead, the attribution is wrong.

## 21. Competency questions
- Can this agent be stopped abruptly, and if not, what schedule keeps the system inside its target range?
- Are the features after this dose reduction withdrawal, or is the original condition returning?
- Does dependence here imply anything about addiction, and what evidence would separate them?

## 22. Axiom bindings
- A07 Compensation distinction: the agent is holding normal function over a deficit, so stable function on the agent is not evidence that the deficit has resolved.
- A36 Reversibility awareness: the disposition resolves more slowly than the withdrawal syndrome, so reaching zero dose is not the end of the adaptation.
- A45 Reference contextuality: "normal function" and the withdrawal comparison are relative to a declared baseline for that system, not to a population mean.

## 23. Source register
- S1: Brunton LL, Hilal-Dandan R and Knollmann BC (editors), 2017, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; opioid analgesics, tolerance, physical dependence and withdrawal; edition and page to confirm.
- S2: Dowell D, Ragan KR, Jones CM, Baldwin GT and Chou R, 2022, CDC clinical practice guideline for prescribing opioids for pain, MMWR Recommendations and Reports 71(3):1 to 95.
- S3: World Health Organization, International Statistical Classification of Diseases and Related Health Problems, 10th revision, F1x.3 withdrawal state; version and page to confirm.
- S4: Wesson DR and Ling W, 2003, The Clinical Opiate Withdrawal Scale (COWS), Journal of Psychoactive Drugs 35(2):253 to 259.
- S5: Metoprolol tartrate product labelling, as published on DailyMed (US National Library of Medicine); warning on ischaemic heart disease and abrupt cessation; label version and section to confirm.
- S6: Aarons RD, Nies AS, Gal J, Hegstrand LR and Molinoff PB, 1980, Elevation of beta-adrenergic receptor density in human lymphocytes after propranolol administration, Journal of Clinical Investigation 65(5):949 to 957.
- S7: Gowing L, Ali R, White JM and Mbewe D, 2017, Buprenorphine for managing opioid withdrawal, Cochrane Database of Systematic Reviews, CD002025.

## 24. Known gaps and limitations
Release finding: the parent is the upper-level Disposition rather than a BCSO class, so this record has no BCSO parent to inherit required attributes from, and the neighbouring classes it is most like (Tolerance BCSO:0076, Adaptation BCSO:0064) sit under different parents; that is consistent with the ontology but makes the M05 adaptation family structurally uneven, which a reviewer may wish to harmonize. The definition's "revealed by withdrawal on removal" makes the disposition untestable while the agent is present, so a record can only ever assert it as expected, and the executable check in field 19 has to return UNKNOWN rather than FALSE in that case. The definition also says nothing about the dependence-addiction distinction, which is the single most consequential clinical point about the class and is carried here in field 3 only. Wanted relation: an "unmasked by / unmasks" relation between a disposition and the act that reveals it; BCSOR:005 realized in is used instead and is weaker, since the removal act is not itself in the link.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
