---
id: BCSO:0340
label: Target up-regulation
module: M05
parent: BCSO:0064
constraints: A07, A36, A45
predicates: none
links:
  - BCSOR:024 BCSO:0337 | causes: the enlarged target population is what overshoots when the blockade is removed
  - BCSOR:064 BCSO:0330 | maps to: target up-regulation is one mechanism of sensitization
  - BCSOR:121 BCSO:0312 | modulates: more available targets raise the gain of the receiver's response
  - BCSOR:105 BCSO:0518 | triggered by: sustained antagonist occupancy, or loss of endogenous input, starts it
  - BCSOR:027 BCSO:0742 | moderated by: target synthesis and degradation rates set how fast it develops and reverses
---
# BCSO:0340 Target up-regulation

## 1. Identity
ID BCSO:0340, label Target up-regulation, module M05 Stress, Adaptation & Compensation, release parent BCSO:0064 Adaptation, tier 2.
Release definition (RC-3.0 draft): "An increase in the number or availability of targets after sustained blockade or deprivation, producing supersensitivity."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process, consistent with the parent Adaptation BCSO:0064. The increased target density is a quality of the system, and the heightened responsiveness it produces is a disposition that this record keeps separate from the process, because the clinical risk lives in the gap between the fast removal of the blocker and the slow reversal of the density change. [authoring judgment]

## 3. Scope and distinctions
An instance names the target, tissue, blocking agent or deprivation, the measured increase in target number or availability, the resulting change in responsiveness and the time course. Instances: beta-adrenergic receptor increase under chronic beta-blockade; dopamine receptor up-regulation under chronic antipsychotic exposure; denervation supersensitivity of skeletal muscle, where acetylcholine receptors spread beyond the end plate.
- Target down-regulation BCSO:0339: the opposite direction and the opposite driver.
- Sensitization BCSO:0330 (Tier 1): the increased responsiveness; this is one of its mechanisms, as down-regulation is one mechanism of desensitization.
- Rebound effect BCSO:0337: the excursion that follows removal of the blocker. This class is the standing change that makes it possible.
- Physical dependence BCSO:0335: the disposition at system level; up-regulation is a mechanism of it.
- Hypertrophy and growth BCSO:0732 (M24): increase in tissue mass rather than in target density per unit tissue; the measurement discipline is to report density, not total count.
- Receptor reserve BCSO:0557 (M20): spare capacity. Up-regulation adds reserve, so early supersensitivity shows as a leftward shift of the concentration-response curve before any rise in maximal effect.

## 4. Necessary conditions
- Sustained blockade of the target, or deprivation of its endogenous input: the driver is absence of signalling, not presence.
- An increase in target number or availability, measured on the target rather than inferred only from a heightened response.
- Reversibility on restoration of signalling, over a time course set by turnover.
- A declared reference density for the same tissue and population (A45).

## 5. Required attributes
- `target_ref`, `tissue_ref`, `blocking_agent_or_deprivation`, `exposure_duration`, `density_before` and `density_after` with method, `responsiveness_change`, `reversal_time`, `population_context` (A45), `time` (A02).

## 6. Connections
- is_a BCSO:0064 Adaptation (release parent).
- causes (BCSOR:024) BCSO:0337 Rebound effect: asserted under the mechanistic model in field 8 (A14); the enlarged target population meets unchanged agonist and overshoots.
- maps to (BCSOR:064) BCSO:0330 Sensitization: this is one mechanism of that Tier 1 class.
- modulates (BCSOR:121) BCSO:0312 Gain: the input-output slope of the receiver rises.
- triggered by (BCSOR:105) BCSO:0518 Antagonist: sustained antagonist occupancy is the commonest driver, with denervation as the deprivation case.
- moderated by (BCSOR:027) BCSO:0742 Turnover: synthesis and degradation set the rates in both directions.
- Incoming: Physical dependence BCSO:0335 names it as its mechanism; Rebound effect BCSO:0337 is mediated by it.

## 7. Domain profile bindings
Not warranted: target density is a laboratory quantity with no clinical terminology code, and profiles bind the blocking agent, its duration and the clinical consequence instead of the target count.

## 8. Physiological exemplar
Beta-adrenergic receptors: administration of propranolol to human subjects raised beta-adrenergic receptor density in circulating lymphocytes, the accessible human demonstration of blockade-induced up-regulation [S1, moderate]. The clinical consequence is the beta-blocker withdrawal picture: on abrupt cessation, endogenous catecholamines act on an enlarged receptor population, giving tachycardia, a rise in blood pressure and, in coronary disease, angina or infarction, which is why the metoprolol label directs gradual reduction over one to two weeks with observation [S2, high] (label section to confirm). Denervation supersensitivity is the deprivation case: after motor denervation, acetylcholine receptors are expressed across the whole muscle fibre rather than only at the end plate, and the muscle becomes markedly more sensitive to acetylcholine, which is also the mechanism behind the hyperkalaemic response to suxamethonium in denervated or immobilized patients [S3, high] [S4, moderate]. In the pressor case, this class is why a patient on chronic beta-blockade is a different problem at both ends: the blockade blunts the heart-rate rise of baroreflex compensation and masks shock index during the bleed, and the up-regulated receptors are a hazard if the blocker is stopped abruptly afterwards [S5, moderate] [authoring judgment].

## 9. Failure and pathophysiology
First failure: abrupt discontinuation, with the rebound described above, most often at a transition of care where the drug is simply not restarted [S2, high]. Second: suxamethonium given to a patient with denervation, prolonged immobility or burns, where receptor spread produces a dangerous potassium release, a case where the mechanism must be anticipated because the first sign is cardiac arrest [S4, moderate]. Third, the reasoning failure: reading post-withdrawal supersensitivity as the original disease returning and restarting at full dose, which stabilizes the adaptation rather than resolving it.

## 10. Observables and measurement
Target density by radioligand binding (B_max) in accessible tissue or by receptor protein and mRNA; functionally, by a leftward shift of the agonist concentration-response curve, a fall in the agonist dose needed for a given effect, and in extreme cases a rise in maximal response [S1, moderate] [S3, high]. The measurement discipline is to report density per unit tissue rather than total receptor count, so hypertrophy is not mistaken for up-regulation, and to verify that agonist exposure was matched when a responsiveness change is read.

## 11. Temporal behaviour
Develops over days to weeks of blockade; reverses over days to weeks after the blocker is withdrawn, rate-limited by target degradation rather than by the drug's elimination, which is the asymmetry that creates the withdrawal window: the blocker leaves in hours and the enlarged receptor population persists for days [S2, high] [S3, high]. Denervation changes are slower still and may persist for months while reinnervation proceeds [S3, high].

## 12. Clinical reasoning use
Question: has sustained blockade left this system more sensitive than it was, and what happens in the window after the blocker is removed? The error from ignoring the class is an abrupt stop in a patient with coronary disease, or a depolarizing neuromuscular blocker in a patient with receptor spread; the error from over-applying it is refusing to stop a drug that is no longer indicated, when a taper would be safe [S2, high] [S4, moderate].

## 13. Intervention and pharmacological evidence
Tapering rather than abrupt withdrawal of beta-blockers is directed by product labelling and by perioperative guidance, which advises continuation in patients already on chronic therapy rather than withdrawal before surgery [Evidence: guideline] [S2, high] [S6, moderate]. Suxamethonium is avoided in patients with denervation, prolonged immobilization, burns or significant neuromuscular disease because of up-regulated extrajunctional receptors and hyperkalaemia, a long-standing anaesthetic contraindication [Evidence: expert consensus] [S4, moderate]. Where supersensitivity is wanted, the deprivation is used deliberately: intermittent rather than continuous dosing preserves responsiveness, the mirror of the down-regulation countermeasure [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
Adding capacity to channels deprived of input: a consumer pool scaled up during a quiet period that is then overwhelmed when the upstream block clears, a retry queue that accumulates while a dependency is down and floods it on recovery, a model fine-tuned on filtered data that over-responds to the filtered pattern when the filter is removed. The common structure is that capacity adapted to an absent signal becomes excess when the signal returns. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Target number follows dR/dt = k_syn(S) - k_deg * R, with synthesis a decreasing function of the signalling level S that the target actually experiences. Sustained blockade sets S near zero, so k_syn rises to its unrepressed value and R approaches k_syn_max / k_deg with time constant 1/k_deg. On removal of the blocker, the agonist meets a density R_up greater than baseline R_0, so the response to a given concentration is scaled by approximately R_up / R_0 where occupancy is far from saturation, and the excursion decays as R returns to R_0 with the same time constant 1/k_deg. The withdrawal hazard is therefore proportional to (R_up / R_0 - 1) and to how much faster the blocker clears than 1/k_deg: tapering works by keeping effective blockade in place while R falls.

## 16. Parameters and ranges
- direction and presence of receptor density change after propranolol administration in human lymphocytes | dR_beta | increased above pre-treatment density | percent of baseline | [S1, moderate]
- advised beta-blocker withdrawal period | T_taper_BB | about 7 to 14 | d | [S2, high]
- time scale of reversal of blockade-induced up-regulation | tau_reversal | days to weeks, set by target degradation rather than drug elimination | d | [S3, high]
- supersensitivity scaling of response at sub-saturating agonist | g_super | approximately R_up divided by R_0 | dimensionless | [authoring judgment]
- clinical window of greatest withdrawal hazard after beta-blocker cessation | T_hazard | about 1 to 7 | d | [S2, high]

## 17. Computational realization
A `TargetUpRegulation` assertion `{target, tissue, blocker_or_deprivation, duration, density_change with method, responsiveness_change, reversal_time}`, usually inferred from exposure history in clinical use and marked as inferred. RT05 (semantic validator) refuses a stop order for a chronic blocker without a taper when this adaptation is asserted, and refuses to order a depolarizing neuromuscular blocker where receptor spread is recorded; RT07 (reasoning engine) carries the supersensitivity window as an active hazard after withdrawal; RT11 (monitor) watches the regulated variable through that window rather than only at the moment of the stop. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It supplies a hazard to P007 ActionAdmissible, since "stop the blocker" and "give suxamethonium" become inadmissible actions under it, and it is one of the mechanisms behind the paradoxical response pattern that triggers P017 ReassessmentRequired. [authoring judgment]

## 19. Executable check
`validate_up_regulation(assertion)` refuses an assertion with no declared blockade or deprivation, refuses to infer it from a heightened response without matched agonist exposure, and refuses to count a rise in total target number as up-regulation when tissue mass also rose, requiring density. It returns UNKNOWN when exposure duration is undocumented.

## 20. Falsifier
If target density measured before and after a sustained blockade was unchanged while responsiveness rose, the change is not up-regulation and another mechanism (for example loss of a counter-regulatory signal) is operating. If removal of the blocker produced no supersensitivity at matched agonist exposure, the functional claim attached to the density change is unsupported for that system.

## 21. Competency questions
- Will stopping this blocker leave the system more sensitive than before treatment, and for how long?
- Is this patient's muscle or receptor population denervation-supersensitive, and does that change which agents are safe?
- Is the heightened response after withdrawal supersensitivity, or the original condition returning?

## 22. Axiom bindings
- A07 Compensation distinction: stable function during blockade reflects a blocked and adapted system, so the stability does not mean the adaptation is absent.
- A36 Reversibility awareness: the blocker clears in hours and the density change reverses over days, so the path out is not the reverse of the path in.
- A45 Reference contextuality: density is judged against a declared reference tissue, method and population, and against the same system's pre-treatment value where available.

## 23. Source register
- S1: Aarons RD, Nies AS, Gal J, Hegstrand LR and Molinoff PB, 1980, Elevation of beta-adrenergic receptor density in human lymphocytes after propranolol administration, Journal of Clinical Investigation 65(5):949 to 957.
- S2: Metoprolol tartrate product labelling, as published on DailyMed (US National Library of Medicine); warning on ischaemic heart disease and abrupt cessation, with advice to reduce gradually over one to two weeks; label version and section to confirm.
- S3: Brunton LL, Hilal-Dandan R and Knollmann BC (editors), 2017, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; receptor up-regulation, denervation supersensitivity and neuromuscular blocking agents; edition and page to confirm.
- S4: Martyn JAJ and Richtsfeld M, 2006, Succinylcholine-induced hyperkalemia in acquired pathologic states: etiologic factors and molecular mechanisms, Anesthesiology 104(1):158 to 169.
- S5: Levy B, Fritz C, Tahon E, Jacquot A, Auchet T and Kimmoun A, 2018, Vasoplegia treatments: the past, the present, and the future, Critical Care 22(1):52.
- S6: Fleisher LA, Fleischmann KE, Auerbach AD et al., 2014, ACC/AHA guideline on perioperative cardiovascular evaluation and management of patients undergoing noncardiac surgery, Journal of the American College of Cardiology 64(22):e77 to e137.

## 24. Known gaps and limitations
Release finding: the definition ends with "producing supersensitivity", which asserts the functional consequence as part of the definition; an increase in target number absorbed entirely by spare capacity produces no supersensitivity and would then fall outside the class despite being the same process, so the record treats the clause as explanatory and the density change as criterial, the same treatment given to the mirror clause in Target down-regulation BCSO:0339. "Blockade or deprivation" covers two mechanistically different drivers, pharmacological antagonism and loss of innervation, whose time courses differ by an order of magnitude; the record carries both and the definition does not distinguish them. The parent Adaptation BCSO:0064 again carries a benefit connotation that does not hold, since the adaptation is the source of the withdrawal hazard. Wanted relation: a "reversed slowly relative to" or explicit time-constant-asymmetry relation between an adaptation and the agent whose removal reveals it; nothing in the release expresses it and field 16 carries it as a parameter instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
