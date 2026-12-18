---
id: BCSO:0606
label: Pathway inhibition
module: M21
parent: BCSO:0408
constraints: A02, A14, A39, A45
predicates: none
links:
  - BCSOR:111 BCSO:0589 | inhibits: pathway inhibition impedes biotransformation by reducing the capacity of one pathway
  - BCSOR:024 BCSO:0607 | causes: inhibition causes a fall in the pathway-specific clearance of that pathway's substrates
  - BCSOR:024 BCSO:0585 | causes: reduced clearance causes accumulation and raised exposure of the victim agent
  - BCSOR:025 BCSO:0150 | contributes to: inhibition of an activating pathway contributes to nonresponse to a prodrug that needs it
  - BCSOR:027 BCSO:0604 | moderated by: the size of the effect is moderated by the patient's constitutive pathway capacity phenotype
  - BCSOR:098 BCSO:0288 | has hazard: concentration-dependent toxicity of the victim agent is a recognised hazard
---
# BCSO:0606 Pathway inhibition

## 1. Identity
ID BCSO:0606, label Pathway inhibition, module M21 Pharmacokinetics & Exposure, release parent BCSO:0408 Pharmacokinetic interaction (RC-3.0 Tier 2 addition).
Release definition (RC-3.0 draft): "Reduction in capacity of a biotransformation or transport pathway by an agent, reversibly or by mechanism-based inactivation."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: the reduction of a pathway's functional capacity by an agent acting on the enzyme or transporter that carries it. As the release parent says, it is the perpetrator-side process of a pharmacokinetic interaction. [authoring judgment]

## 3. Scope and distinctions
An instance is the inhibition of one pathway by one inhibitor over a declared interval: clarithromycin inhibiting CYP3A4; paroxetine or fluoxetine inhibiting CYP2D6; an inhibitor of P-glycoprotein raising digoxin exposure.
- Pathway induction BCSO:0605: the opposite direction, with delayed onset and offset; inhibition by a reversible inhibitor begins with the inhibitor's own concentration.
- Inhibitor BCSO:0540 and Pharmacological antagonism BCSO:0551 (M20): those classes are about reducing a target's activity to produce a therapeutic effect; this class is about reducing a disposition pathway's capacity, with exposure as the consequence. The same molecular event can be both, which is why the module matters: here the enzyme is in the disposition path of another agent, not the intended target.
- Pathway capacity phenotype BCSO:0604: constitutive; inhibition is acquired, and the two combine (an inhibited intermediate metabolizer behaves as a poor one).
- Pharmacodynamic interaction BCSO:0407: opposing or additive effects at targets, with exposure unchanged.
- Capacity-limited kinetics BCSO:0590: saturation by the substrate itself, not by another agent.
- Reversible inhibition and mechanism-based inactivation are both in scope but behave differently in time (fields 11 and 15), and an instance must say which.

## 4. Necessary conditions
- An inhibitor with declared exposure, and a named pathway it acts on.
- A reduction in that pathway's capacity, shown as lower clearance or raised substrate exposure.
- A declared mechanism type: reversible (competitive, non-competitive) or mechanism-based inactivation, because recovery depends on it.

## 5. Required attributes
- `inhibitor_ref`, `pathway_ref`, `victim_refs[]`, `mechanism_type`, `magnitude` (AUC ratio or fold change), `Ki` or `k_inact` and `K_I`, `onset`, `recovery_time`, `population_ref`, `interval`.

## 6. Connections
- is_a BCSO:0408 Pharmacokinetic interaction (parent).
- inhibits (BCSOR:111) BCSO:0589 Biotransformation: the process whose capacity is reduced.
- causes (BCSOR:024) BCSO:0607 Pathway-specific clearance: the partial clearance falls.
- causes (BCSOR:024) BCSO:0585 Accumulation: the victim agent accumulates at an unchanged dose.
- contributes to (BCSOR:025) BCSO:0150 Nonresponse: a prodrug whose activating pathway is inhibited gives no effect.
- moderated by (BCSOR:027) BCSO:0604 Pathway capacity phenotype: the baseline capacity sets how much there is to lose.
- has hazard (BCSOR:098) BCSO:0288 Hazard: toxicity from raised exposure.
- Incoming: BCSO:0589 Biotransformation and BCSO:0607 Pathway-specific clearance are moderated by it; BCSO:0608 Prodrug activation depends on the absence of it.
- Wanted: BCSO:0622 Phenoconversion (Tier 3), the class that names inhibition's effect on a genotype-predicted phenotype.

## 7. Domain profile bindings
Interaction profiles classify inhibitors as strong, moderate or weak by the fold increase in the AUC of a sensitive index substrate of the pathway, a regulatory classification used in labels and interaction databases [S2, moderate]. The index substrate and the pathway must travel with the classification, since an agent can be a strong inhibitor of one pathway and none of another [S2, moderate].

## 8. Physiological exemplar
Clarithromycin inhibits CYP3A4, in part by mechanism-based inactivation, and raises the exposure of CYP3A4 substrates severalfold; its label carries contraindications and dose limits for substrates with concentration-dependent toxicity, including certain statins, and it is classified as a strong CYP3A4 inhibitor under the regulatory threshold of at least a fivefold rise in index-substrate AUC [S1, moderate] [S2, moderate]. In the beta-blocker arm of the shared exemplar the relevant pathway is CYP2D6: a patient on metoprolol who is also taking a CYP2D6 inhibitor such as paroxetine has higher metoprolol concentrations and more complete beta-blockade than the dose implies, which deepens exactly the blunting of the heart-rate response that masks compensation in shock [S3, moderate] [S4, moderate]. The infused pressor itself is not affected: noradrenaline is cleared by COMT, MAO and uptake rather than by cytochrome pathways [S5, high].

## 9. Failure and pathophysiology
The characteristic harm is concentration-dependent toxicity of the victim agent at an unchanged dose, and it arrives faster than induction's harm because a reversible inhibitor acts as soon as it reaches the enzyme [S4, high]. Mechanism-based inactivation adds a second failure: recovery requires new protein synthesis, so the interaction outlasts the inhibitor's own elimination by days, and stopping the inhibitor does not immediately license the previous dose [S2, moderate]. Inhibition of an activating pathway fails in the other direction, giving no effect from a prodrug [S6, moderate]. A quieter failure is that the effect is bounded by fm: inhibiting a pathway that carries a small share of total clearance produces little exposure change, so a database alert fired without fm attached generates alarm without information [S4, high].

## 10. Observables and measurement
Designed interaction studies report the AUC ratio of a sensitive index substrate with and without the inhibitor, which is also how the strong, moderate and weak classes are defined [S2, moderate]. Clinically, inhibition shows as a rise in measured victim concentrations or in a therapeutic-drug-monitoring result at an unchanged dose, or as a fall in the metabolite-to-parent ratio [S4, high]. In vitro, inhibition potency is reported as Ki or IC50, and inactivation as k_inact and K_I [S4, high].

## 11. Temporal behaviour
Reversible inhibition starts with the inhibitor's own concentration, so it is present within one to two doses and gone within a few of the inhibitor's half-lives [S4, high]. Mechanism-based inactivation starts as fast but recovers on the enzyme's synthesis time scale, taking days after the inhibitor is cleared [S2, moderate]. The victim's own exposure then rises with its new, longer half-life, so the full exposure change appears only after four to five of those half-lives [S4, high].

## 12. Clinical reasoning use
Question: is anything the patient is taking reducing the capacity of a pathway that this drug's clearance, or its activation, depends on? Ignoring inhibition is the most common cause of a clinically significant exposure increase, and the dose that caused it looks unremarkable on the chart. [authoring judgment] The paired question, asked less often, is what to do when the inhibitor stops: for a reversible inhibitor the compensating dose reduction must be reversed promptly, and for an inactivator only after the enzyme recovers [S2, moderate].

## 13. Intervention and pharmacological evidence
Labels state contraindications, dose caps and monitoring for substrates of inhibited pathways, and regulatory guidance defines the inhibitor classes those statements rest on [Evidence: guideline] [S1, moderate] [S2, moderate]. Choosing an agent cleared by a different pathway, or separating administration, is standard interaction management supported by pair-specific pharmacokinetic studies [Evidence: observational] [S4, high]. CPIC-style guidance treats strong inhibitors of CYP2D6 as converting a normal metabolizer to a poor one for prescribing purposes [Evidence: guideline] [S6, moderate].

## 14. Non-biological realization
One process throttling another's cleanup: a long-running job that holds a lock the garbage collector needs, or a rate limiter applied to an eviction worker. Items accumulate at an unchanged arrival rate, nothing in the producer's own configuration looks wrong, and the backlog grows until the throttle is lifted. Mechanism-based inactivation maps to a throttle that also kills the worker, so capacity returns only when a new one is started. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Reversible competitive inhibition scales intrinsic clearance: CL_int,inhibited = CL_int/(1 + I_u/Ki), with I_u the unbound inhibitor concentration at the enzyme. The exposure consequence depends on the pathway's share of clearance: AUC_ratio = 1/(1 - fm·(1 - 1/(1 + I_u/Ki))), the standard static prediction, which approaches 1/(1 - fm) as inhibition becomes complete and is therefore bounded by fm. Mechanism-based inactivation follows enzyme turnover: dE/dt = k_syn - (k_deg + k_inact·I_u/(K_I + I_u))·E, so the steady-state capacity is reduced and recovery after the inhibitor clears has the time constant 1/k_deg.

## 16. Parameters and ranges
- strong inhibitor threshold, increase in index substrate AUC | AUCR_strong_inh | at least 5 | fold | [S2, moderate]
- moderate inhibitor threshold, increase in index substrate AUC | AUCR_moderate_inh | 2 to less than 5 | fold | [S2, moderate]
- weak inhibitor threshold, increase in index substrate AUC | AUCR_weak_inh | 1.25 to less than 2 | fold | [S2, moderate]
- inhibition constant of a reversible inhibitor | Ki | inhibitor- and enzyme-specific | micromol/L | [S4, high]
- maximum attainable AUC ratio for complete inhibition of one pathway | AUCR_max | 1/(1 - fm) | fold | [S4, high]

## 17. Computational realization
An `InhibitionEffect{inhibitor, pathway, mechanism_type, magnitude or Ki, recovery_time}` applied as a capacity multiplier, with mechanism-based inactivation routed through the same turnover model as induction. RT05 (semantic validator) refuses an interaction alert that does not carry the victim's fm for the inhibited pathway, and refuses a recovery assumed at the inhibitor's last dose when the mechanism is inactivation (A02); RT07 (reasoning engine) recomputes clearance, half-life and time to the new steady state; RT06 (monitoring scheduler) schedules the victim's monitoring to the new half-life rather than the old one. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. Inhibition is the first exposure-side explanation P017 ReassessmentRequired should rule in or out when a patient shows unexpected toxicity, and the one that lets P018 MechanismMatched keep a correct mechanism attribution while the exposure, not the mechanism, is wrong. [authoring judgment]

## 19. Executable check
`apply_inhibition(model, inhibitor, pathway, victim)` returns the predicted AUC ratio and the revised clearance. It refuses an inhibition declared without a mechanism type, refuses to predict an AUC ratio above 1/(1 - fm), refuses a magnitude transferred from an index substrate to a victim with a different fm without recomputation, refuses recovery timed to the inhibitor's clearance when the mechanism is inactivation, and refuses an inhibition applied to a pathway the victim is not cleared by.

## 20. Falsifier
If co-administration of a strong inhibitor of the pathway carrying nearly all of a victim agent's clearance left that agent's exposure unchanged in an adequately powered study, with inhibitor exposure confirmed, the class's central claim that pathway capacity sets exposure would be wrong for that pair, and the fm-bounded prediction in field 15 would need replacing.

## 21. Competency questions
- Is a pathway this agent depends on currently inhibited, and by how much given its share of clearance?
- Is the inhibition reversible or mechanism-based, and therefore when will capacity recover?
- Does the inhibition block clearance or block activation, and so does it raise or remove the effect?

## 22. Axiom bindings
- A02 State-time binding: inhibited capacity is time indexed, and recovery has its own time course.
- A14 Causal-claim burden: attributing raised exposure to inhibition names the inhibitor, the pathway, fm and the model used.
- A39 Model-error allowance: static AUC-ratio predictions are approximations and may fail with multiple pathways, transporters or organ failure.
- A45 Reference contextuality: an inhibitor class states the index substrate and population it was measured with.

## 23. Source register
- S1: AbbVie, BIAXIN (clarithromycin) tablets and granules, US prescribing information, contraindications and drug interactions (revision to confirm).
- S2: US Food and Drug Administration, 2020, Clinical Drug Interaction Studies: Cytochrome P450 Enzyme- and Transporter-Mediated Drug Interactions, guidance for industry (section numbers to confirm).
- S3: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology and drug interactions (revision to confirm).
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S5: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S6: Clinical Pharmacogenetics Implementation Consortium (CPIC) guideline for CYP2D6 and opioid therapy, Clinical Pharmacology and Therapeutics (2021 update; volume and pages to confirm).

## 24. Known gaps and limitations
Release finding: the definition says "by an agent", excluding capacity reduction by a state (inflammation, hepatic failure), while the sibling class Pathway induction BCSO:0605 allows "an agent or state". The pair should be symmetric; as written, a cytokine-driven fall in CYP capacity has no home in M21 and is carried only as a System state moderation in BCSO:0589. Release finding: the relation set has no relation for "reduces capacity of"; BCSOR:111 inhibits is used for the process and BCSOR:024 causes for the clearance consequence, which again leaves the direction of the capacity change in the note. Release finding: there is no relation tying the inhibition to its victim agent or to the perpetrator and victim roles (BCSO:0416, BCSO:0417), so the victim list lives in field 5; a "perpetrator of / victim of" relation would make interaction reasoning machine-readable. The clarithromycin exposure effect is cited at label and guidance level with "severalfold" rather than a specific ratio, because the ratio depends on the substrate; grading is moderate. Wanted link: BCSOR:024 BCSO:0622 Phenoconversion, Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
