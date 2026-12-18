---
id: BCSO:0764
label: Remodeling
module: M25
parent: BCSO:0064
constraints: A02, A08, A22, A56
predicates: none
links:
  - BCSOR:019 BCSO:0053 | perturbed by: sustained load is the stimulus that drives remodeling
  - BCSOR:024 BCSO:0026 | maladaptive remodeling causes functional loss by changing the architecture
  - BCSOR:025 BCSO:0751 | contributes to: persistent defense activation is one driver, and remodeling sustains it
  - BCSOR:111 BCSO:0045 | inhibits: structural reorganization reduces the adaptability of the architecture it fixes
  - BCSOR:097 BCSO:0012 | coupled to: remodeling changes the system architecture it is coupled to
  - BCSOR:126 BCSO:0524 | counteracted by: renin-angiotensin blockade is chosen to oppose the signalling that drives maladaptive remodeling
---
# BCSO:0764 Remodeling

## 1. Identity
ID BCSO:0764, label Remodeling, module M25 Defense, Immunity & Repair, parent BCSO:0064 Adaptation (RC-3.0 draft addition, Tier 2).
Definition: "Structural reorganization of a system's architecture in response to sustained load or injury that changes its function."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process whose product is a changed architecture. Parent Adaptation BCSO:0064 is defined as change that improves fit to persistent conditions, which does not hold of maladaptive remodeling; the release's own why_needed says remodeling "can be adaptive or maladaptive", so the parent is narrower than the class (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: concentric left ventricular hypertrophy in pressure overload and eccentric dilatation in volume overload, vascular remodeling in hypertension and pulmonary hypertension, airway remodeling in chronic asthma, bone remodeling under altered mechanical load, post-infarct ventricular dilatation [S1, high] [S2, high].
- Adaptation BCSO:0064 (parent): the genus, but only for the adaptive cases.
- Maladaptation BCSO:0075: a net harmful response pattern; maladaptive remodeling is the overlap, and the two classes give no rule for choosing between them.
- Repair BCSO:0747 and Substitutive repair BCSO:0767: restore continuity at a damaged component. Remodeling reorganizes architecture whether or not there is damage, and continues long after repair ends.
- Regeneration BCSO:0762: restores the original architecture; remodeling produces a different one.
- Structural plasticity BCSO:0711 (M23): activity-driven network rewiring; the M23 record flags the overlap with this class for post-injury rewiring, and the boundary offered there (activity-dependent network topology versus load- or injury-driven tissue architecture) is adopted here.
- Hypertrophy without reorganization (an enlarged component in an unchanged architecture) is a borderline case the definition does not settle.

## 4. Necessary conditions
- Reorganization of architecture, not merely a change in size or in a state variable.
- A sustained stimulus: load, injury, or persistent mediator exposure; an acute response is not remodeling.
- A resulting change in function, in either direction; the definition makes this constitutive.

## 5. Required attributes
- `architecture_ref`, `stimulus` (load, injury, mediator), `direction` (concentric, eccentric, fibrotic, rarefying), `functional_change` with a measure, `reversibility`, `duration` (A02, A22).

## 6. Connections
- is_a BCSO:0064 Adaptation (parent).
- perturbed by (BCSOR:019) BCSO:0053 Load: sustained load is the canonical stimulus, read as the architecture being perturbed by it.
- causes (BCSOR:024) BCSO:0026 Functional loss: in the maladaptive direction, under a declared model, the reorganized architecture performs worse (diastolic dysfunction, reduced compliance, fixed airflow obstruction).
- contributes to (BCSOR:025) BCSO:0751 Chronic defense activation: remodeled tissue sustains the activation that helped produce it, closing a loop.
- inhibits (BCSOR:111) BCSO:0045 Adaptability: a reorganized, stiffer architecture has fewer available responses to the next perturbation.
- coupled to (BCSOR:097) BCSO:0012 System architecture: remodeling is the process by which that architecture changes, so the two are dependent across time.
- counteracted by (BCSOR:126) BCSO:0524 Mechanism of action: angiotensin-converting enzyme inhibition, mineralocorticoid receptor antagonism and beta-blockade are chosen to oppose the neurohormonal drive that maintains maladaptive cardiac remodeling [S3, high].

## 7. Domain profile bindings
Clinical profiles bind the cardiac and vascular cases: echocardiographic measures of left ventricular mass index, relative wall thickness and end-diastolic volume are standardized with reference ranges by the chamber quantification guideline, and SNOMED CT codes ventricular hypertrophy and dilatation [S4, high] [S5, moderate].

## 8. Physiological exemplar
Cardiac remodeling after myocardial infarction fits the running case. Loss of contractile myocardium raises wall stress in the remaining wall; the ventricle dilates and the non-infarcted wall hypertrophies, which normalizes wall stress in the short term and worsens efficiency and arrhythmia risk over months to years [S1, high]. Chronic haemorrhage and anaemia give the volume-overload form: sustained high output produces eccentric hypertrophy. The pharmacological lesson of the programme's exemplar applies directly: a patient on chronic beta-blockade has both a blunted baroreflex response in acute shock and, over years, less maladaptive remodeling, which is the same drug acting on two time scales [S3, high] [authoring judgment].

## 9. Failure and pathophysiology
Maladaptive remodeling is the usual clinical instance: post-infarct dilatation progressing to heart failure, concentric hypertrophy producing diastolic dysfunction, pulmonary vascular remodeling fixing pulmonary hypertension, airway remodeling fixing airflow obstruction [S1, high] [S2, high]. Much of it is only partly reversible, and some crosses a threshold past which load reduction no longer reverses it, which is regime behaviour (A56) [S3, high]. The reasoning error is reading the compensating phase as success: the architecture that normalizes wall stress this month is the architecture that fails next year (A08) [authoring judgment].

## 10. Observables and measurement
Echocardiography or cardiac magnetic resonance for left ventricular mass index (g/m2), relative wall thickness, end-diastolic and end-systolic volume index (mL/m2) and ejection fraction (percent); imaging and histology for vascular and airway wall thickness; biomarkers of matrix turnover and natriuretic peptides as indirect indicators [S4, high] [S1, moderate]. Remodeling is defined by change between studies, so a single measurement cannot show it (A02).

## 11. Temporal behaviour
Weeks to years. Post-infarct remodeling begins within days and continues over months to years; hypertensive hypertrophy develops over years; airway remodeling over years of uncontrolled disease [S1, high] [S2, high]. Reverse remodeling on effective therapy takes months and is often incomplete, so the horizon for judging it must be declared (A22) [S3, high].

## 12. Clinical reasoning use
Question: has the architecture changed, in which direction, and is the change still reversible? It converts a stable-looking patient into one with an active process, justifies starting disease-modifying therapy before symptoms, and explains why treatment that reduces load yields benefit over months rather than days [S3, high].

## 13. Intervention and pharmacological evidence
Angiotensin-converting enzyme inhibition after myocardial infarction with left ventricular dysfunction reduces mortality and attenuates ventricular dilatation [Evidence: RCT] [S6, high]. Beta-blockade in heart failure with reduced ejection fraction improves survival and produces reverse remodeling with a rise in ejection fraction over months [Evidence: RCT] [S7, high]. Mineralocorticoid receptor antagonism adds further mortality benefit in heart failure with reduced ejection fraction [Evidence: RCT] [S8, high]. Inhaled corticosteroids reduce the inflammation driving airway remodeling but do not reverse established structural change [Evidence: guideline] [S2, moderate].

## 14. Non-biological realization
Architecture refactoring under sustained load: sharding a database that outgrew one node, splitting a monolith into services under traffic growth, or adding caching layers so that the system's structure, not just its configuration, differs afterward [authoring judgment]. Mapping kind: structural, since the mapping is about topology and composition; TM0. The counterpart carries the stimulus-to-structure causation, the functional change in both directions, and the loss of adaptability (an architecture optimized for one load is harder to change again); it does not carry the mediator-driven, partly autonomous continuation that makes cardiac remodeling progress after the load is removed.

## 15. Mathematical representation
Architecture parameter h (wall thickness, chamber radius, wall area) driven by a stress error: dh/dt = alpha·(sigma − sigma_target), where wall stress sigma = P·r/(2·h) by the Laplace relation, so thickening lowers stress and closes the loop; this is a regulator whose controlled variable is stress and whose actuator is structure. Function F(h) is non-monotonic: it improves while h corrects stress and deteriorates as stiffness rises, F = F_0 − beta·(h − h_opt)^2, which is why remodeling helps then harms. Hysteresis in alpha across a threshold gives the irreversible regime (A56).

## 16. Parameters and ranges
- left ventricular mass index upper reference limit, women | LVMI_f | 95 | g/m2 | [S4, high]
- left ventricular mass index upper reference limit, men | LVMI_m | 115 | g/m2 | [S4, high]
- relative wall thickness threshold separating concentric from eccentric geometry | RWT | 0.42 | dimensionless | [S4, high]
- time scale of post-infarct remodeling | t_remodel_LV | months to years | months | [S1, high]
- time scale of reverse remodeling on effective therapy | t_reverse | about 3 to 12 | months | [S3, moderate]

## 17. Computational realization
A `Remodeling` process record `{architecture_ref, stimulus, direction, functional_change, reversibility, interval}`. RT05 refuses a remodeling assertion from a single measurement (A02) and refuses to record it as adaptive without a functional measure supporting that direction; RT11 keeps the architecture series across episodes so that compensation now and failure later are visibly the same process (A08); RT09 raises the evidence threshold for actions once the reversibility attribute says a threshold has been crossed (A56); RT08 schedules reassessment at the reverse-remodeling horizon rather than at symptom change. [authoring judgment]

## 18. Predicate roles
No predicate names Remodeling in its source basis. Ongoing maladaptive remodeling with normal output is a paradigm of P010 ApparentRecovery, and it is one of the states P002 Compensated is true in while the underlying process advances [authoring judgment].

## 19. Executable check
`validate_remodeling(x)` refuses an instance supported by one time point, refuses one with no named sustained stimulus, refuses a direction label with no functional measure, and refuses to treat size change alone, with architecture unchanged, as remodeling.

## 20. Falsifier
If a sustained load were applied within the physiological range and the architecture did not reorganize over the declared horizon in a system with intact remodeling capacity, the stimulus-response claim would fail for that system. Clinically the reverse test is used: reverse remodeling on load reduction, measured as a rise in ejection fraction and a fall in volumes over months, is the standing evidence that the process is load-driven and partly reversible [S7, high].

## 21. Competency questions
- Has the architecture changed between studies, and in which direction?
- Is the change still reversible, and over what horizon?
- Is today's compensation tomorrow's failure mode?

## 22. Axiom bindings
- A02 State-time binding: remodeling is a difference between time-indexed architectures.
- A08 Health beyond output: an adequate output from a remodeled architecture is not health.
- A22 Recovery persistence: reverse remodeling horizons are months, and must be declared.
- A56 Regime awareness: past a threshold, load reduction no longer reverses the structure.

## 23. Source register
- S1: Konstam MA, Kramer DG, Patel AR, Maron MS and Udelson JE, 2011, Left ventricular remodeling in heart failure: current concepts in clinical significance and assessment, JACC Cardiovascular Imaging 4(1):98 to 108.
- S2: Global Initiative for Asthma, Global Strategy for Asthma Management and Prevention, https://ginasthma.org; airway remodeling sections; report year and page to confirm.
- S3: McDonagh TA et al., 2021, 2021 ESC Guidelines for the diagnosis and treatment of acute and chronic heart failure, European Heart Journal 42(36):3599 to 3726.
- S4: Lang RM et al., 2015, Recommendations for cardiac chamber quantification by echocardiography in adults, Journal of the American Society of Echocardiography 28(1):1 to 39.
- S5: SNOMED International, SNOMED CT, ventricular hypertrophy and dilatation concepts; https://browser.ihtsdotools.org.
- S6: Pfeffer MA et al., 1992, Effect of captopril on mortality and morbidity in patients with left ventricular dysfunction after myocardial infarction (SAVE), New England Journal of Medicine 327(10):669 to 677.
- S7: Packer M et al., 2001, Effect of carvedilol on survival in severe chronic heart failure (COPERNICUS), New England Journal of Medicine 344(22):1651 to 1658.
- S8: Pitt B et al., 1999, The effect of spironolactone on morbidity and mortality in patients with severe heart failure (RALES), New England Journal of Medicine 341(10):709 to 717.

## 24. Known gaps and limitations
Release finding: the parent Adaptation BCSO:0064 is defined as change that improves fit, while the release's own note for this class says remodeling may be adaptive or maladaptive; maladaptive instances therefore sit under a parent whose definition they contradict, and Process BCSO:0014 or a neutral "structural change" parent would be honest. The class also sits in M25 Defense, Immunity and Repair while its leading instances are cardiac and vascular responses to mechanical load with no defense content, which will surprise anyone navigating by module. Structural plasticity BCSO:0711 in M23 overlaps for post-injury rewiring, and the boundary exists only in the two records' prose, not in the release. The definition requires a functional change but gives no way to record its direction, so the record carries direction as an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
