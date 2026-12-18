---
id: BCSO:0542
label: Irreversible antagonism
module: M20
parent: BCSO:0551
constraints: A01, A18, A21, A36, A56
predicates: none
links:
  - BCSOR:026 BCSO:0519 | mediated by: binding that does not appreciably dissociate over the relevant time
  - BCSOR:111 BCSO:0636 | inhibits: it impedes signal transduction insurmountably, by removing functional targets
  - BCSOR:023 BCSO:0557 | depletes: it consumes receptor reserve first, shifting curves before the maximum falls
  - BCSOR:043 BCSO:0517 | irreversible antagonism is the interaction of an antagonist with an agonist that raising agonist concentration cannot overcome
  - BCSOR:070 BCSO:0222 | its effect persists for a duration set by target resynthesis rather than by clearance
  - BCSOR:018 BCSO:0543 | constrained by: once reserve is exhausted the attainable maximal effect itself is reduced
---
# BCSO:0542 Irreversible antagonism

## 1. Identity
ID BCSO:0542, label Irreversible antagonism, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0551 Pharmacological antagonism.
Frozen definition: "Antagonism in which the antagonist dissociates negligibly over the relevant time, often covalently, removing functional targets until resynthesis."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A relation, inherited from Pharmacological antagonism BCSO:0551 and so from Interaction BCSO:0146, holding between an agonist and an antagonist at a target over a declared time frame. The definition is explicitly time-relative ("over the relevant time"), so the same pair can be irreversible on the timescale of a resuscitation and reversible over a week; the time frame is part of the instance. [authoring judgment]

## 3. Scope and distinctions
An instance is a pair and a time frame: phenoxybenzamine against catecholamines at alpha-adrenoceptors during the perioperative management of phaeochromocytoma, a beta-haloalkylamine against an agonist in a receptor-reserve experiment, aspirin against platelet agonist signalling through cyclo-oxygenase-1 over the platelet lifespan [S1, high] [S2, high].
- Competitive antagonism BCSO:0537: surmountable, with a parallel shift and an unchanged maximum. The two classes share mutually exclusive occupancy and differ in reversibility, and the frozen competitive definition does not exclude this class on binding grounds alone, which the Competitive antagonism record also notes.
- Non-competitive antagonism (BCSO:0546, Tier 2): insurmountable, with a depressed maximum, but by action at a distinct site or a downstream step rather than by loss of functional targets. Irreversible antagonism produces a non-competitive pattern while being orthosteric, so pattern alone does not identify mechanism.
- Receptor reserve (BCSO:0557, Tier 2): the quantity that determines the two-phase behaviour of this class, and historically measured by exactly this means.
- Inhibitor BCSO:0540: the non-receptor counterpart; irreversible enzyme inhibition has no class of its own in this release.
- Pseudo-irreversible antagonism, where dissociation is very slow but real, is covered by this class only through the "relevant time" clause, and the distinction matters when the relevant time changes, as it does when a patient's illness lasts longer than the experiment did.

## 4. Necessary conditions
- Occupancy whose dissociation is negligible over the declared time frame. Remove it and the antagonism is reversible.
- Loss of functional targets, so that the response is limited by how many remain. Remove it and the mechanism is a reversible block, however slow.
- Insurmountability by agonist concentration once reserve is exhausted (A56).
- A declared time frame and a recovery route, which is target resynthesis or cell turnover (A36) [S3, high].

## 5. Required attributes
- `agonist_ref`, `antagonist_ref`, `target_ref`, `site_ref`, `time_frame`, `k_inact` and `K_I` where measured, `fraction_targets_lost`, `reserve_state` of the system, `recovery_route` (target resynthesis, cell turnover) and its rate, `response_measure`, `system_ref`, monitoring plan for the persistence window (A21).

## 6. Connections
- is_a BCSO:0551 Pharmacological antagonism (frozen parent).
- mediated by (BCSOR:026) BCSO:0519 Binding: the relation is carried by a binding event that does not reverse, often a covalent one, so the kinetics are those of inactivation rather than of equilibrium.
- inhibits (BCSOR:111) BCSO:0636 Signal transduction: the impeded process, impeded by subtraction of transducing units rather than by competition for them.
- depletes (BCSOR:023) BCSO:0557 Receptor reserve: the first phase of the effect consumes spare receptors, which is why the curve shifts rightward before the maximum falls, and this is the diagnostic two-phase signature of the class.
- interacts with (BCSOR:043) BCSO:0517 Agonist: the agonist is the other party, and the interaction is the one case in this module where raising its concentration cannot restore the response.
- persists for (BCSOR:070) BCSO:0222 Duration: the effect's duration is a property of the target's turnover, not of the agent's exposure, which is the single most consequential fact about this class for a care plan.
- constrained by (BCSOR:018) BCSO:0543 Maximal effect: in the second phase the attainable maximum is itself reduced in proportion to the functional targets remaining.
- Incoming: Antagonist BCSO:0518 bears the role realized in it; Pharmacological antagonism BCSO:0551 is the genus; Competitive antagonism BCSO:0537 is its contrast.

## 7. Domain profile bindings
Not warranted: interaction terminologies in the named domain profiles encode clinical severity and management advice, not the reversibility and recovery-route distinctions that constitute this class, so no clean external code exists. [authoring judgment]

## 8. Physiological exemplar
Phaeochromocytoma surgery is the exemplar where irreversible antagonism meets the circulation. Phenoxybenzamine alkylates alpha-adrenoceptors, so alpha blockade persists after the drug is gone and cannot be overcome by the catecholamine surge of tumour handling; when that blockade is combined with the hypovolaemia these patients often have, a profound hypotension follows tumour removal, which is managed with volume and with vasopressors whose site is not the blocked one [S1, high] [S4, moderate]. The contrast with the shared shock case is the point: in a patient on metoprolol, a noradrenaline infusion can surmount the beta-1 block, and in a patient alkylated at alpha-adrenoceptors it cannot surmount the alpha block, so the same word "blocked" carries two different dosing consequences [S1, high] [S5, high]. Aspirin in the same patient illustrates the time signature: platelet inhibition persists for days after a single dose because recovery depends on platelet turnover [S2, high].

## 9. Failure and pathophysiology
The dominant failure in reasoning is treating the block as a dose problem. Escalating an agonist against an alkylated receptor population buys off-target exposure and no response once reserve is exhausted, and in the shock case that means escalating a pressor whose site is unavailable instead of adding one whose site is not (A18) [S1, high] [S5, high]. The second failure is temporal: stopping the agent does not stop the effect, so a plan written around clearance is wrong by hours to days, and a drug with a short half-life can carry a long block [S3, high]. The third is the two-phase trap: early in an exposure the only visible change is a rightward curve shift, which looks like competitive antagonism and invites exactly the escalation that will fail later, once reserve has gone and the maximum begins to fall [S6, high].

## 10. Observables and measurement
Observable: a rightward shift without parallelism, progressing to a depressed maximum as exposure accumulates, with no recovery on washout. Procedure: agonist curves before and after exposure and washout; the Furchgott analysis of double reciprocal agonist concentrations before and after partial irreversible blockade yields both the agonist's dissociation constant and the fraction of receptors remaining, which is the classical measurement of receptor reserve and of this class at once [S6, high] [S7, high]. Units: fraction of functional targets remaining, dimensionless; inactivation rate constants per second; recovery time in hours or days. Limits: "irreversible" is operational, so a washout long enough to reveal slow dissociation must be attempted before the classification is asserted, and failure to recover within one experiment is weak evidence over a clinical timescale [S3, high].

## 11. Temporal behaviour
Onset accumulates with exposure, because each molecule of target inactivated stays inactivated: the effect integrates concentration over time rather than tracking it. Offset is set by the recovery route: receptor resynthesis over hours to days, or cell turnover over the lifespan of the cell, as with platelets after aspirin where recovery proceeds over roughly seven to ten days as new platelets enter the circulation [S2, high] [S3, high]. The clinical corollary is that the agent's half-life predicts nothing about the duration of its effect, which is the opposite of the reversible case (A36).

## 12. Clinical reasoning use
Question: will stopping this agent, or giving more of the agonist, restore the response, and if not, when will it return? Both answers follow from reversibility and the recovery route, and both change the plan: an insurmountable block means switching mechanism rather than escalating dose, and a resynthesis-limited recovery means planning days rather than hours of substitution [S1, high] [S3, high]. The error from ignoring the class is the pair named in field 9: futile escalation, and a care plan built on clearance.

## 13. Intervention and pharmacological evidence
Preoperative alpha blockade for phaeochromocytoma is standard practice, and the Endocrine Society guideline recommends preoperative alpha-adrenergic blockade for all patients with a functioning tumour; post-resection hypotension after irreversible blockade is managed with volume and vasopressors rather than by reversing the blockade, because it cannot be reversed [Evidence: guideline] [S4, moderate]. Aspirin's irreversible platelet cyclo-oxygenase inhibition, with recovery over platelet turnover, is the best-characterised clinical case of an effect outlasting exposure [Evidence: mechanistic] [S2, high]. The Furchgott method, using an irreversible antagonist to measure receptor reserve, is the mechanistic foundation for both the measurement and the two-phase prediction [Evidence: mechanistic] [S6, high].

## 14. Non-biological realization
Permanent disabling or pruning of units, so that recovery needs replacement rather than release: a destructive migration, a revoked credential that must be reissued, or pruned weights that do not return when the pruning mask is removed. The transferable properties are that the effect integrates exposure rather than tracking it, and that restoring the system takes a provisioning time independent of how quickly the agent was withdrawn. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Let q be the fraction of functional targets remaining after exposure. Agonist occupancy of the remaining targets is unchanged in form, f_A = [A]/(K_A + [A]), but the stimulus is scaled by q, so in the operational model the effective efficacy becomes tau_eff = q·tau and the observed response is E = E_max·(tau_eff·f_A)/(1 + tau_eff·f_A). Two regimes follow: while q·tau >> 1 the maximum is still attainable and the curve shifts rightward with EC50 = K_A/(1 + q·tau), and once q·tau approaches 1 the maximum falls as E_max,obs = E_max·q·tau/(1 + q·tau). Accumulation of blockade follows dq/dt = -k_inact·[B]/(K_I + [B])·q, so q declines exponentially in exposure, and recovery follows the target's synthesis and degradation, dq/dt = k_syn·(1 - q) in the simplest form, with the recovery time constant 1/k_syn independent of the antagonist's pharmacokinetics [S6, high] [S8, high] [S3, high].

## 16. Parameters and ranges
- fraction of functional targets remaining after exposure | q | 0 to 1; 1 is no blockade | dimensionless | [S6, high]
- operational efficacy of the agonist before blockade, which determines how much reserve must be lost before the maximum falls | tau | >> 1 in high-reserve tissue | dimensionless | [S8, high]
- agonist dissociation constant, estimated by the Furchgott double reciprocal method alongside q | K_D | per agonist-target pair, in concentration units | mol/L | [S6, high]
- apparent dose ratio in the first phase, before the maximum falls | DR | 1 + ... rising as q falls; unlike the competitive case it is not a function of antagonist concentration at equilibrium | dimensionless | [S6, high]
- inactivation rate constant of the irreversible antagonist | k_inact | agent- and target-specific; equilibrium constants do not apply | per second | [S3, high]
- maximal effect in the second phase, reduced in proportion to remaining functional targets | E_max | E_max·q·tau/(1 + q·tau) | response units of the declared measure | [S8, high]
- recovery time after irreversible platelet cyclo-oxygenase inhibition, set by platelet turnover | t_recovery | about 7 to 10 | days | [S2, high]

## 17. Computational realization
An `IrreversibleAntagonism` relation record `{agonist_ref, antagonist_ref, target_ref, site_ref, time_frame, k_inact, q, reserve_state, recovery_route, recovery_rate, response_measure, system_ref}` plus a q-scaled efficacy term and an exposure integral in the dose-response block. RT04 (type and unit checker) refuses an equilibrium dissociation constant as the descriptor of this relation and requires inactivation kinetics; RT05 (semantic validator) refuses to apply the Schild relation to this relation, refuses a classification of irreversible with no declared time frame and no attempted washout, and refuses to predict recovery from the antagonist's half-life; RT06 (event-sourced state store) carries q forward as system state after the agent has been stopped, because the block outlives the exposure record; RT07 (plan composer) proposes a mechanism switch rather than an escalation once q·tau is near 1, and sizes substitution over the recovery window; RT09 (assurance kernel) keeps the blocked pathway as an active contraindication context after cessation (A18); RT11 (monitor) watches the two-phase signature and reports the transition from shift to ceiling loss. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The relation bears on P007 ActionAdmissible, since escalating the agonist is inadmissible once the block is insurmountable; on P017 ReassessmentRequired, because nonresponse here is not inadequate exposure and must not be treated as such; and on P002 Compensated and P003 StrainedCompensation, whose channel selection must exclude a response permanently unavailable over the assessment window [S9, high].

## 19. Executable check
`irreversible_block(q, tau, agonist_conc, K_A)` returns the predicted curve shift, the attainable maximum and whether the response is surmountable. It refuses to return a dose ratio through the Schild equation for this relation; refuses to predict offset from the antagonist's clearance, requiring a recovery route and rate; refuses a classification of irreversible when no washout was attempted over the declared time frame; refuses to report the block as surmountable when q·tau is at or below 1; and refuses to drop q from system state when the agent's administration record ends.

## 20. Falsifier
If, after the antagonist was cleared and a washout covering the declared time frame, the full agonist response returned with no target resynthesis possible in that interval, the antagonism was reversible and the classification is wrong. At class level: if raising the agonist concentration restored the control maximum with a parallel shift in a case recorded here, the pair is competitive and the record has misclassified it.

## 21. Competency questions
- Can this block be overcome by raising agonist exposure, or must another mechanism be used?
- When the agent is stopped, how long will the block persist, and what process ends it?
- Is the system still in the reserve-consuming phase, where only a shift is visible, or past it, where the ceiling itself has fallen?

## 22. Axiom bindings
- A01 Contextualized identity: the relation holds for a named pair, target, system and time frame.
- A18 Contraindication precedence: an insurmountable block of a pathway an intervention depends on is a blocking condition that outlives the exposure.
- A21 Adverse response monitoring: the persistence window after cessation is monitored, not the dosing interval.
- A36 Reversibility awareness: the class is defined by irreversibility and its recovery route must be declared.
- A56 Regime awareness: the relation has two regimes, reserve consumption and ceiling loss, which behave differently under escalation.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on drug antagonism and adrenergic antagonists, including phenoxybenzamine (chapter and page to confirm); not verified online in this pass.
- S2: Patrono C, Garcia Rodriguez LA, Landolfi R and Baigent C, 2005, Low-dose aspirin for the prevention of atherothrombosis, New England Journal of Medicine 353(22):2373 to 2383; page range not independently verified.
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter, irreversible antagonism and recovery by resynthesis (edition and page to confirm); not verified online in this pass.
- S4: Lenders JWM et al., 2014, Pheochromocytoma and paraganglioma: an Endocrine Society clinical practice guideline, Journal of Clinical Endocrinology and Metabolism 99(6):1915 to 1942; recommendation on preoperative blockade summarised from knowledge, not re-read in this pass.
- S5: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, confounding factors including rate-limiting medication (chapter and page not verified); not verified online in this pass.
- S6: Furchgott RF, 1966, The use of beta-haloalkylamines in the differentiation of receptors and in the determination of dissociation constants of receptor-agonist complexes, Advances in Drug Research 3:21 to 55; page range not independently verified.
- S7: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.
- S8: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S9: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P002, P003, P007 and P017.

## 24. Known gaps and limitations
Release finding: this class and Competitive antagonism BCSO:0537 overlap on their stated criteria. The competitive definition requires mutually exclusive binding and infers surmountability from it, while an irreversible antagonist at the same orthosteric site binds mutually exclusively and is not surmountable; reversibility and equilibrium are the missing conditions, and they belong in the competitive definition rather than only in these records. Second finding: the class's time relativity ("over the relevant time") is correct pharmacology but makes the instance depend on a declared window that nothing in the definition requires to be stated; the record makes it a required attribute. Third finding: there is no corresponding class for irreversible inhibition of a non-receptor target, although that is the mechanism of several major drug classes, because the antagonism tree attaches only to receptor pharmacology; the Inhibitor record BCSO:0540 raises the same asymmetry. Wanted links: BCSOR:024 BCSO:0340 Target up-regulation, Tier 2 in M05, since loss of functional targets and compensatory up-regulation interact during recovery; BCSOR:065 BCSO:0546 Non-competitive antagonism, Tier 2, to record that this class produces a non-competitive response pattern by a different mechanism, better asserted from that record. Relation wanted: a "recovers by" relation joining an effect to the biological process that ends it, since BCSOR:070 persists for can carry a duration but not the process that sets it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
