---
id: BCSO:0605
label: Pathway induction
module: M21
parent: BCSO:0408
constraints: A02, A14, A39, A45
predicates: none
links:
  - BCSOR:121 BCSO:0589 | modulates: induction modulates biotransformation by raising the capacity of a pathway without supplying the reaction itself
  - BCSOR:024 BCSO:0607 | causes: induction causes a rise in the pathway-specific clearance of substrates of that pathway
  - BCSOR:024 BCSO:0150 | causes: the resulting fall in exposure causes nonresponse to a substrate given at its usual dose
  - BCSOR:071 BCSO:0227 | has latency: induction has a latency of days, because new enzyme or transporter must be synthesised
  - BCSOR:070 BCSO:0222 | persists for: raised capacity persists for days after the inducer is stopped, while the extra protein turns over
  - BCSOR:098 BCSO:0288 | has hazard: loss of effect of a critical substrate (contraceptive, immunosuppressant, antiretroviral) is a recognised hazard
---
# BCSO:0605 Pathway induction

## 1. Identity
ID BCSO:0605, label Pathway induction, module M21 Pharmacokinetics & Exposure, release parent BCSO:0408 Pharmacokinetic interaction (RC-3.0 Tier 2 addition).
Release definition (RC-3.0 draft): "Increase in capacity of a biotransformation or transport pathway caused by an agent or state, with delayed onset and offset."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: a regulated increase in the amount or activity of the proteins that carry a pathway. Read as an interaction (the release parent) it is the perpetrator-side process of a pharmacokinetic interaction; read on its own it is an adaptive response of the system to an agent or state. [authoring judgment]

## 3. Scope and distinctions
An instance is the induction of one pathway in one system by one inducer over a declared interval: rifampicin inducing CYP3A4 and P-glycoprotein; carbamazepine inducing its own metabolism; tobacco smoke inducing CYP1A2.
- Pathway inhibition BCSO:0606: the opposite direction, and crucially a different time course; inhibition is immediate and induction is not.
- Pharmacokinetic interaction BCSO:0408 (parent): the general class, which also covers absorption and protein-binding interactions.
- Pathway capacity phenotype BCSO:0604: constitutive capacity; induction is acquired and reversible.
- Autoinduction: induction whose substrate is the inducer itself, so clearance rises over the first weeks of its own treatment.
- Pharmacodynamic interaction BCSO:0407: changes effect at the target without changing exposure; induction acts only through exposure.
- A single large dose of an inducer does not induce: a declared duration of exposure to the inducer is part of the instance.

## 4. Necessary conditions
- An inducer (agent or state) with declared exposure duration, and a named pathway (enzyme or transporter).
- An increase in that pathway's capacity, shown as higher clearance or lower substrate exposure, not merely higher enzyme messenger RNA.
- Delayed onset and delayed offset: a capacity change that appears and disappears within minutes is not induction.

## 5. Required attributes
- `inducer_ref`, `pathway_ref`, `substrate_refs[]`, `magnitude` (fold change in AUC or clearance), `onset_time`, `offset_time`, `inducer_exposure_duration`, `mechanism` (nuclear receptor, protein stabilisation), `population_ref`, `interval`.

## 6. Connections
- is_a BCSO:0408 Pharmacokinetic interaction (parent).
- modulates (BCSOR:121) BCSO:0589 Biotransformation: raises pathway capacity without being the reaction.
- causes (BCSOR:024) BCSO:0607 Pathway-specific clearance: the partial clearance of that pathway rises.
- causes (BCSOR:024) BCSO:0150 Nonresponse: a usual dose now gives sub-therapeutic exposure.
- has latency (BCSOR:071) BCSO:0227 Latency: days to maximal effect.
- persists for (BCSOR:070) BCSO:0222 Duration: days of offset after the inducer stops.
- has hazard (BCSOR:098) BCSO:0288 Hazard: loss of effect of critical substrates.
- Incoming: BCSO:0607 Pathway-specific clearance is moderated by it; BCSO:0612 Washout period is moderated by it, because enzyme recovery outlasts the inducer's own washout.
- Wanted: BCSO:0622 Phenoconversion (Tier 3), since induction converts a normal metabolizer into a functional ultrarapid one.

## 7. Domain profile bindings
Interaction profiles carry the inducer classification (strong, moderate, weak) defined by the fold decrease in the exposure of a sensitive index substrate, which is a regulatory rather than a terminology code [S2, moderate]. No clinical terminology code applies to the process itself [authoring judgment].

## 8. Physiological exemplar
Rifampicin is the reference inducer. Through the nuclear receptor PXR it raises the amount of CYP3A4 and of P-glycoprotein, lowering the exposure of many co-administered substrates by several-fold; the effect builds over roughly a week of rifampicin dosing and takes about two weeks to resolve after it stops [S1, moderate] [S3, moderate]. Two features matter at the bedside. The onset delay means an interaction begun today appears next week, when the inducer may no longer be the obvious suspect. The offset delay means that stopping the inducer while continuing the substrate at the increased dose produces rising exposure over the following fortnight, which is the direction of the harm. [authoring judgment] In the shared shock exemplar, induction does not act on the infused pressor itself, which is cleared by COMT and MAO rather than by inducible cytochromes [S4, high]; it acts on the patient's chronic oral medication, so a patient on rifampicin may be under-exposed to the beta-blocker or other oral agents they were stable on before admission [S1, moderate].

## 9. Failure and pathophysiology
Induction causes loss of effect at an unchanged dose: transplant rejection on an induced calcineurin inhibitor, contraceptive failure, loss of virological control [S1, moderate]. It also hides itself: because its onset is slow, the clinical event is separated from the prescribing decision by days to weeks, so causal attribution fails (A14). Autoinduction makes a drug's own clearance a moving target during initiation [S3, moderate]. On the reasoning side, the symmetrical error to inhibition is assuming that stopping the inducer restores the previous state at once; it does not, and the dose reduction must be timed to the enzyme's decay, not to the last inducer dose [S1, moderate].

## 10. Observables and measurement
Measured as the ratio of substrate AUC with and without the inducer in a designed interaction study, with the index substrate stated [S2, moderate]; clinically, as a fall in measured substrate concentrations or in a therapeutic-drug-monitoring trough at an unchanged dose [S3, moderate]. Endogenous markers (such as 4-beta-hydroxycholesterol for CYP3A) have been proposed, with variable performance [S3, low].

## 11. Temporal behaviour
Onset is governed by protein synthesis and the turnover half-life of the induced protein, typically reaching maximum over several days to about a week; offset follows the same turnover, so capacity decays over one to two weeks after the inducer is withdrawn [S1, moderate] [S3, moderate]. The asymmetry with inhibition (immediate on, immediate off) is the single most decision-relevant temporal fact about this class. [authoring judgment]

## 12. Clinical reasoning use
Question: has this patient's capacity to clear the substrate risen since the regimen was set, and when will it fall back? Ignoring it produces two errors in sequence: unexplained treatment failure while the inducer is on board, then toxicity when the inducer is stopped and the compensating dose increase is left in place. [authoring judgment] The monitoring plan for an induced substrate must therefore outlast the inducer by at least its offset interval [S1, moderate].

## 13. Intervention and pharmacological evidence
Regulatory guidance requires interaction studies with strong index inducers and classifies inducers by the fold change in index-substrate exposure, which is the basis of label dose recommendations [Evidence: guideline] [S2, moderate]. Dose increases of affected substrates during rifampicin co-treatment, with a planned reduction after it stops, follow the interaction literature for individual pairs [Evidence: observational] [S1, moderate]. The mechanism (nuclear-receptor-mediated transcriptional upregulation) rests on mechanistic work [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
One service raising another's throughput with a lag: a load signal that triggers autoscaling of an eviction or garbage-collection pool. The scale-up takes minutes to provision and the extra capacity lingers after the load falls, so a policy tuned during the scaled-up period over-drains the queue afterwards. The controlling fact in both cases is that capacity changes are not instantaneous in either direction, so the correction must be timed to capacity, not to the trigger. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Capacity follows a turnover model: dE/dt = k_syn·(1 + I_eff) - k_deg·E, with steady-state enzyme amount E_ss = (k_syn/k_deg)·(1 + I_eff), where I_eff is the inducer's fractional effect (often E_max·C/(EC50 + C)). The time to a new steady capacity is governed by the protein's degradation half-life, ln2/k_deg, not by the inducer's half-life. Partial clearance scales with capacity, CL_path = CL_path,0·(E/E_0), and substrate exposure falls as AUC_ratio = CL_0/CL = 1/(1 + fm·(E/E_0 - 1)) under first-order kinetics, so the effect on exposure is bounded by the pathway's fraction of total clearance, fm.

## 16. Parameters and ranges
- time to maximal induction after starting rifampicin | t_onset_ind | about 7 | days | [S1, moderate]
- time for induction to resolve after stopping rifampicin | t_offset_ind | about 14 | days | [S1, moderate]
- strong inducer threshold, decrease in index substrate AUC | dAUC_strong_ind | at least 80 | percent | [S2, moderate]
- moderate inducer threshold, decrease in index substrate AUC | dAUC_moderate_ind | 50 to less than 80 | percent | [S2, moderate]
- fraction of total clearance carried by the induced pathway | fm | agent-specific, 0 to 1 | dimensionless | [S3, high]

## 17. Computational realization
An `InductionEffect{inducer, pathway, magnitude, onset_days, offset_days, asserted_at}` applied as a time-varying multiplier on the pathway capacity of a kinetic model. RT07 (reasoning engine) integrates the turnover model so that the capacity multiplier ramps rather than steps; RT05 (semantic validator) refuses an induction applied as an instantaneous change and refuses a dose reduction scheduled at the inducer's last dose rather than after its offset interval (A02); RT06 (monitoring scheduler) extends substrate monitoring past the inducer's offset; RT11 (audit and provenance) records which index substrate the magnitude came from (A45). [authoring judgment]

## 18. Predicate roles
No release predicate names this class. Induction is one of the two standard exposure explanations P017 ReassessmentRequired must consider before nonresponse is attributed to a wrong mechanism, and it is the one whose timing makes it easy to miss. [authoring judgment]

## 19. Executable check
`apply_induction(model, inducer, pathway, t)` returns the capacity multiplier at time t. It refuses an induction with no declared onset and offset, refuses a step change at t0 (the ramp is required), refuses an induction magnitude taken from one index substrate and applied to a substrate with a different fm without recomputing, refuses induction of a pathway the agent is not cleared by, and refuses to clear the effect at the inducer's last dose.

## 20. Falsifier
If a strong inducer given for two weeks produced no change in the exposure of a sensitive index substrate of the induced pathway, or if the substrate's exposure returned to baseline within hours of the inducer's last dose, the delayed-onset-and-offset core of this class would be wrong.

## 21. Competency questions
- Is any current agent or state raising the capacity of a pathway this regimen depends on?
- When will the induced capacity reach maximum, and when will it return to baseline after the inducer stops?
- How large can the exposure change be, given the share of clearance this pathway carries?

## 22. Axiom bindings
- A02 State-time binding: induced capacity is time indexed; the same patient-inducer pair gives different capacities on day 1 and day 7.
- A14 Causal-claim burden: attributing a fall in exposure to induction names the inducer, the pathway and the time course assumed.
- A39 Model-error allowance: induction magnitudes measured in healthy volunteers with index substrates may not transfer to patients with organ failure.
- A45 Reference contextuality: an inducer classification states the index substrate and study population it was derived from.

## 23. Source register
- S1: Niemi M, Backman JT, Fromm MF, Neuvonen PJ and Kivisto KT, 2003, Pharmacokinetic interactions with rifampicin: clinical relevance, Clinical Pharmacokinetics 42(9):819 to 850.
- S2: US Food and Drug Administration, 2020, Clinical Drug Interaction Studies: Cytochrome P450 Enzyme- and Transporter-Mediated Drug Interactions, guidance for industry (section numbers to confirm).
- S3: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S4: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.

## 24. Known gaps and limitations
Release finding: the parent Pharmacokinetic interaction (BCSO:0408) fits an agent-caused induction but strains for a state-caused one; the definition allows "an agent or state", and chronic inflammation suppressing, or hypoxia altering, pathway capacity is not an interaction between two interventions. Either the definition should be narrowed to agents or the release needs a state-driven capacity-change class. Release finding: the relation set has no "increases capacity of" or "upregulates" relation; BCSOR:121 modulates is the closest and is used here, with BCSOR:024 causes for the clearance consequence, so the direction of the capacity change is carried only in the note. BCSOR:126 counteracts was not used: induction is not chosen to oppose a mechanism; it is an unwanted consequence of an agent chosen for another purpose. The onset and offset figures are the widely cited approximate values from the rifampicin literature and vary by substrate and by the protein's turnover; they are graded moderate. The shared vasopressor exemplar is only indirectly touched by induction, which is stated in field 8 rather than forced.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
