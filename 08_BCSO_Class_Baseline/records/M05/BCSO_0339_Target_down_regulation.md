---
id: BCSO:0339
label: Target down-regulation
module: M05
parent: BCSO:0064
constraints: A07, A20, A45
predicates: none
links:
  - BCSOR:064 BCSO:0328 | maps to: target down-regulation is one mechanism of desensitization
  - BCSOR:121 BCSO:0557 | modulates: loss of targets consumes receptor reserve before it changes the maximal effect
  - BCSOR:111 BCSO:0543 | inhibits: once reserve is gone, fewer targets lower the maximal attainable effect
  - BCSOR:041 BCSO:0579 | requires precondition: sustained exposure of the target to agonist is what drives the loss
  - BCSOR:027 BCSO:0742 | moderated by: target synthesis and degradation rates set how fast the loss develops and reverses
---
# BCSO:0339 Target down-regulation

## 1. Identity
ID BCSO:0339, label Target down-regulation, module M05 Stress, Adaptation & Compensation, release parent BCSO:0064 Adaptation, tier 2.
Release definition (RC-3.0 draft): "A reduction in the number or availability of targets after sustained stimulation, a mechanism of desensitization or tolerance."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process, consistent with the parent Adaptation BCSO:0064: the reduction itself, occurring over hours to days. The resulting reduced target density is a quality of the system at a time, and the distinction matters because recovery is a separate process with its own rate, not the reverse of this one. [authoring judgment]

## 3. Scope and distinctions
An instance names the target, the system or tissue, the agonist and exposure, the measured change in target number or availability, and the time course. Instances: beta-1 adrenergic receptor loss in the chronically sympathetically driven failing heart; insulin receptor down-regulation under chronic hyperinsulinaemia; mu-opioid receptor internalization and loss under sustained agonism.
- Desensitization BCSO:0328: the loss of responsiveness, of which this is one mechanism and the slowest. Uncoupling and internalization come first, over seconds to minutes; loss of receptor number takes hours to days, which is the separating test.
- Target up-regulation BCSO:0340: the opposite direction, driven by blockade or deprivation rather than by stimulation.
- Tolerance BCSO:0076: the system-level reduced response; this is one pathway to it.
- Signal termination BCSO:0654 (M22): the normal switching-off of a signal within a cycle, which is not an adaptation over exposures.
- Receptor reserve BCSO:0557 (M20): the spare capacity that absorbs an early loss of targets with no change in maximal effect; this is why down-regulation can be present and invisible for a while.
- Degeneration BCSO:0348 and Damage BCSO:0342 (M06): loss of the target through injury, which is not regulated and does not reverse on withdrawal.

## 4. Necessary conditions
- Sustained or repeated stimulation of the target: the definition makes this the driver, which separates it from loss by injury.
- A reduction in target number or availability, measured on the target rather than inferred only from a falling response.
- Regulation, meaning it is produced by the system's own trafficking and expression machinery and reverses when the stimulus is removed.
- A declared reference for target density in the same tissue and population (A45).

## 5. Required attributes
- `target_ref`, `tissue_ref`, `agonist_ref`, `exposure` (concentration or dose and duration), `density_before` and `density_after` with method, `mechanism` (internalization, degradation, reduced synthesis), `recovery_time`, `population_context` (A45), `time` (A02).

## 6. Connections
- is_a BCSO:0064 Adaptation (release parent).
- maps to (BCSOR:064) BCSO:0328 Desensitization: this is one of the mechanisms that class names, and the slowest of them.
- modulates (BCSOR:121) BCSO:0557 Receptor reserve: the first targets lost come out of reserve, so potency falls before maximal effect does.
- inhibits (BCSOR:111) BCSO:0543 Maximal effect: once reserve is exhausted, fewer targets mean a lower attainable maximum.
- requires precondition (BCSOR:041) BCSO:0579 Exposure: sustained agonist exposure.
- moderated by (BCSOR:027) BCSO:0742 Turnover: synthesis and degradation rates set both the onset and the recovery time constants.
- Incoming: Cross-tolerance BCSO:0331 and Physical dependence BCSO:0335 name this process as a mechanism; Desensitization BCSO:0328 in Tier 1 is the class it serves.

## 7. Domain profile bindings
Not warranted: receptor density is a laboratory and research quantity with no clinical terminology code, and profiles bind the agent, the exposure and the clinical response instead of the target count.

## 8. Physiological exemplar
Beta-adrenergic receptors in heart failure: chronic sympathetic drive reduces beta-1 receptor density in failing human myocardium, with reduced catecholamine sensitivity, while beta-2 receptors are relatively preserved and are uncoupled rather than lost, so the beta-1 to beta-2 ratio shifts [S1, high] [S2, high]. The sequence in receptor biology is general: agonist occupancy leads to kinase-mediated phosphorylation and arrestin binding within seconds to minutes, internalization within minutes to tens of minutes, and then a reduction in receptor number over hours through lysosomal degradation and reduced transcription [S3, high]. In the pressor case this is one contributor to the rising noradrenaline requirement over a prolonged infusion, alongside nitric-oxide-mediated vasoplegia, acidaemia and relative vasopressin deficiency, and attributing the whole clinical picture to receptor loss is not supported [S4, moderate].

## 9. Failure and pathophysiology
The failure of reasoning is escalation: a falling response is met with a higher dose, which raises exposure and deepens the loss, while the rival mechanisms go unexamined; A20 makes the nonresponse a reassessment obligation instead [S4, moderate] [authoring judgment]. The second failure is measurement by proxy: receptor loss is inferred from a falling clinical response without checking that the input was constant, so a pharmacokinetic change is read as a pharmacodynamic one. The third is assuming reversibility is immediate, when resynthesis takes hours to days and determines when a drug holiday could work.

## 10. Observables and measurement
Directly by radioligand binding (B_max for receptor density and K_d for affinity) in tissue or in surrogate cells such as lymphocytes, or by receptor protein and mRNA quantification [S1, high] [S3, high]. Functionally, by a fall in maximal response with no change in agonist affinity, which distinguishes loss of targets from a change in affinity or from competitive antagonism; where reserve exists, the early sign is a rightward shift of the concentration-response curve with E_max preserved [S3, high]. Surrogate tissues are a limitation: lymphocyte receptor density need not track myocardial density.

## 11. Temporal behaviour
Onset over hours, progressing over days of continued exposure; recovery over hours to days after withdrawal, rate-limited by synthesis, so the recovery time constant is set by turnover rather than by the agent's elimination [S3, high] [S2, high]. The sequence uncoupling, internalization, down-regulation is ordered and overlapping, and recovery follows roughly the reverse order.

## 12. Clinical reasoning use
Question: has the target itself been lost, and if so, will a pause or a different target restore response? The error from ignoring the class is indefinite escalation of an agonist; the error from over-applying it is attributing a rising requirement to receptor loss when the illness has worsened, which is the mirror error and equally dangerous [S4, moderate].

## 13. Intervention and pharmacological evidence
Intermittent rather than continuous agonist exposure is the general countermeasure, as in beta-2 agonist use in asthma and in nitrate-free intervals [Evidence: mechanistic] [S3, high]. In heart failure, beta-blockade reverses the receptor loss and improves survival, which is the therapeutic exploitation of the mechanism in the opposite direction: carvedilol and metoprolol succinate reduce mortality in chronic heart failure with reduced ejection fraction [Evidence: RCT] [S5, high]. In vasoplegic shock, adding an agent at a different target, such as vasopressin, is preferred to escalating catecholamines alone, which the Surviving Sepsis Campaign supports when noradrenaline requirements remain high [Evidence: guideline] [S6, high].

## 14. Non-biological realization
Pruning or deactivating units that are persistently overdriven: a message queue consumer pool reduced because a pathway is saturated, attention heads pruned where they are always at ceiling, a rate limiter that lowers an endpoint's quota under sustained load. The consequence is the same, that the capacity to respond to a future large signal has been traded away for protection against the present one. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Target number R follows synthesis and degradation with an exposure-dependent degradation term: dR/dt = k_syn - (k_deg + k_A * A) * R, where A is agonist concentration. The steady-state density is R_ss(A) = k_syn / (k_deg + k_A * A), falling hyperbolically with exposure, and the approach to it has time constant 1/(k_deg + k_A * A), so down-regulation is faster at higher exposure while recovery after withdrawal has the slower time constant 1/k_deg. The effect on the response function depends on reserve: with occupancy-effect coupling E = E_max * [R / (R + K_R)] * C/(EC50 + C), a fall in R first shifts EC50 to the right and only lowers E_max once R approaches K_R. That two-stage behaviour is the formal statement of why loss of targets is invisible while reserve lasts.

## 16. Parameters and ranges
- reduction in beta-1 receptor density in failing human myocardium | dR_beta1 | about 50 | percent of non-failing control | [S1, high]
- time scale of agonist-driven receptor down-regulation | tau_down | hours to days | h | [S3, high]
- time scale of receptor resynthesis after withdrawal | tau_resyn | hours to days, set by turnover rather than by drug elimination | h | [S3, high]
- order of the desensitization sequence | seq_desens | uncoupling (seconds to minutes), internalization (minutes), down-regulation (hours to days) | min | [S3, high]
- steady-state density under exposure | R_ss | k_syn / (k_deg + k_A * A) | receptors per cell | [authoring judgment]

## 17. Computational realization
A `TargetDownRegulation` assertion `{target, tissue, agonist, exposure, density_before, density_after, method, mechanism, recovery_time}`, usually inferred rather than measured in clinical use and flagged as such. RT05 (semantic validator) refuses to assert it from a falling response alone when the input was not held constant and refuses to carry a surrogate-tissue density to a target organ without a declared mapping; RT07 (reasoning engine) prefers a different-target option over escalation once this mechanism is asserted; RT11 (monitor) tracks required dose per unit effect rather than dose alone. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It supplies the mechanism that P018 MechanismMatched needs when the question is whether a failing agonist should be escalated or replaced, and it is one of the mechanisms behind the nonresponse pattern that triggers P017 ReassessmentRequired. [authoring judgment]

## 19. Executable check
`validate_down_regulation(assertion)` refuses an assertion with no measured or declared target quantity, refuses to infer it from a response fall without a constant verified input, and refuses to treat a loss that did not recover after a washout of several turnover time constants as down-regulation, returning structural loss or damage as candidates instead.

## 20. Falsifier
If target number and availability were measured as unchanged while the response fell at constant verified input, the loss is not down-regulation and the responsiveness change has another mechanism. If the reduction did not reverse after withdrawal over several turnover time constants, it is structural loss rather than regulated down-regulation.

## 21. Competency questions
- Is the fading response due to fewer targets, to uncoupled targets, or to something outside the target?
- How long must exposure be interrupted for target number to recover?
- Does receptor reserve still mask the loss, so that potency has fallen while maximal effect has not?

## 22. Axiom bindings
- A07 Compensation distinction: raising the dose to restore output while targets are being lost preserves output without resolving the adaptation.
- A20 Nonresponse reassessment: a falling response at adequate exposure obliges reassessment of mechanism and diagnosis rather than escalation.
- A45 Reference contextuality: target density is compared against a declared reference tissue, method and population, since absolute densities are method-dependent.

## 23. Source register
- S1: Bristow MR, Ginsburg R, Minobe W et al., 1982, Decreased catecholamine sensitivity and beta-adrenergic-receptor density in failing human hearts, New England Journal of Medicine 307(4):205 to 211.
- S2: Lohse MJ, Engelhardt S and Eschenhagen T, 2003, What is the role of beta-adrenergic signaling in heart failure?, Circulation Research 93(10):896 to 906.
- S3: Brunton LL, Hilal-Dandan R and Knollmann BC (editors), 2017, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; receptor desensitization, internalization and down-regulation; edition and page to confirm.
- S4: Levy B, Fritz C, Tahon E, Jacquot A, Auchet T and Kimmoun A, 2018, Vasoplegia treatments: the past, the present, and the future, Critical Care 22(1):52.
- S5: Packer M, Bristow MR, Cohn JN et al., 1996, The effect of carvedilol on morbidity and mortality in patients with chronic heart failure, New England Journal of Medicine 334(21):1349 to 1355.
- S6: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: the definition ends with "a mechanism of desensitization or tolerance", which puts a relational claim inside the definition and so makes the class partly about another class; that is convenient for authors and awkward for a formal reading, since a reduction in target number that produced no loss of response, because reserve absorbed it, still satisfies the first half of the definition while contradicting the second. The record resolves this by treating the mechanism clause as explanatory and the first clause as criterial. "Availability" in the definition covers both number and accessibility (internalized but not degraded receptors), which blurs the boundary with Desensitization BCSO:0328 that field 3 then has to redraw by time course. Parent Adaptation BCSO:0064 carries the same connotation problem recorded in BCSO:0328.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
