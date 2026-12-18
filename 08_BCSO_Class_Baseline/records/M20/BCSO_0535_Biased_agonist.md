---
id: BCSO:0535
label: Biased agonist
module: M20
parent: BCSO:0517
constraints: A01, A12, A15, A39, A45
predicates: none
links:
  - BCSOR:120 BCSO:0635 | binds: a biased agonist occupies the receptor's recognition site
  - BCSOR:122 BCSO:0529 | acts at: the receptor is where its pathway-selective action is initiated
  - BCSOR:121 BCSO:0636 | modulates: it changes which transduction pathways the occupied receptor engages, relative to a reference agonist
  - BCSOR:018 BCSO:0521 | constrained by: efficacy is pathway-specific here, so one ligand carries several efficacies at one target
  - BCSOR:101 BCSO:0520 | derived from: a bias estimate is computed from the agent's concentration-response relationships in two pathways
---
# BCSO:0535 Biased agonist

## 1. Identity
ID BCSO:0535, label Biased agonist, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0517 Agonist.
Frozen definition: "An agonist that preferentially activates a subset of a receptor's signalling pathways relative to a reference agonist (functional selectivity)."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A role, inherited from Agonist BCSO:0517, and doubly relational: it is held against a target, a pair of pathways and a reference agonist. No measurement on one pathway and no measurement of one ligand alone can establish it, which distinguishes it from every other agonist subclass in the module. [authoring judgment]

## 3. Scope and distinctions
An instance is a named agonist at a named receptor showing a pathway preference relative to a named reference: oliceridine at the mu-opioid receptor, reported as G-protein biased relative to morphine or to the endogenous peptide, and carvedilol at beta-adrenoceptors, reported as a beta-arrestin biased ligand while being an antagonist for G-protein signalling [S1, moderate] [S2, moderate].
- Agonist BCSO:0517: the genus. Every biased agonist is an agonist for at least one pathway.
- Partial agonist BCSO:0528: a lower ceiling in every pathway, which is not bias. The commonest analytical error in this field is to read differing partial agonism, or differing receptor reserve between pathways, as bias [S3, high].
- Selectivity BCSO:0531: preference across targets at relevant concentrations; bias is preference across pathways from one target, so the two are orthogonal and an agent can be selective and unbiased or the reverse.
- Allosteric modulator BCSO:0533: changes another ligand's pathway profile from a distinct site; a biased agonist produces its own profile from the orthosteric site. A biased allosteric agonist is possible and falls under both.
- On-target effect (BCSO:0549, Tier 2): the therapeutic rationale for bias is that wanted and unwanted on-target effects run on different pathways, so bias is an attempt to split an on-target effect set rather than to improve target selectivity.
- A ligand whose pathway profile differs only because the pathways have different receptor reserve or different assay windows is not an instance; the definition's "relative to a reference agonist" is what controls for this, and the reference must be stated.

## 4. Necessary conditions
- Agonism at the target in at least one pathway. Remove it and the ligand is an antagonist or inverse agonist, whatever its arrestin recruitment.
- Measurement in two or more pathways in the same system. Remove the second pathway and bias is not defined.
- A named reference agonist, usually the endogenous ligand, against which the ratio is taken (A45).
- A bias estimate that survives normalisation for the system's pathway-specific amplification, which is what the transduction coefficient is for. Remove the normalisation and the observation is system bias, not ligand bias [S3, high].

## 5. Required attributes
- `entity_ref`, `target_ref`, `pathway_a`, `pathway_b`, `reference_ligand`, `tau_over_KA` per pathway for both ligands, `delta_delta_log(tau/K_A)` with uncertainty, `bias_factor`, `system_ref` and `assay_refs`, `kinetic_context` (since bias estimates vary with assay time window), `concentration_range_tested`.

## 6. Connections
- is_a BCSO:0517 Agonist (frozen parent).
- binds (BCSOR:120) BCSO:0635 Receptor: occupancy is ordinary and orthosteric; bias is in what follows, not in how it binds.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: one target, several outputs, which is the fact the class exists to record.
- modulates (BCSOR:121) BCSO:0636 Signal transduction: the ligand changes the distribution of transduction across pathways rather than merely its amount.
- constrained by (BCSOR:018) BCSO:0521 Efficacy: efficacy becomes a vector over pathways, so a single efficacy value for the ligand is not well defined.
- derived from (BCSOR:101) BCSO:0520 Concentration-response relationship: the bias factor is a ratio of ratios computed from four fitted curves, and inherits all four provenances and uncertainties.
- Incoming: Mechanism of action BCSO:0524 names the pathway-selective interaction; Mode of action BCSO:0544 states the system-level claim that wanted and unwanted effects were separated.

## 7. Domain profile bindings
Not warranted: no external code system in a named domain profile expresses a pathway-pair preference against a reference ligand, so any code would name the substance and discard the comparison that constitutes the class. [authoring judgment]

## 8. Physiological exemplar
The honest exemplar for this class is analgesia in the same resuscitated patient rather than the pressor itself. At the mu-opioid receptor, G-protein coupling and beta-arrestin recruitment were proposed to carry analgesia and respiratory depression respectively, and oliceridine was developed as a G-protein-biased agonist on that rationale, reaching approval for intravenous use in acute pain [S1, moderate]. The rationale is contested: the arrestin hypothesis of respiratory depression has not replicated consistently in receptor-knock-in work, and oliceridine's clinical advantage may follow from low intrinsic efficacy rather than from bias [S4, moderate]. Both facts belong in the record: the class is well defined as a measurement, while any particular claim that bias separates effects is a mechanistic hypothesis to be tested (A15). In the adrenergic arm of the shock case, carvedilol is reported as beta-arrestin biased at beta-1 and beta-2 adrenoceptors while blocking G-protein signalling, so a beta-blocked shocked patient's receptors are not simply silent [S2, moderate].

## 9. Failure and pathophysiology
The dominant failure is analytical. Differences in receptor reserve, assay amplification and assay observation window between two pathways produce apparent bias for an unbiased ligand, which is why bias must be quantified as a change in the transduction coefficient relative to a reference and never as a ratio of raw E_max or EC50 values [S3, high] [S5, high]. Kinetic context matters: an assay reading a proximal event at seconds and a distal event at hours will rank ligands differently, so a bias factor carries its time window [S3, high]. Clinically, the failure that matters is the inference from bias to a separated effect profile, which is a causal claim requiring outcome evidence and not supplied by the receptor measurement (A14, A15) [S4, moderate].

## 10. Observables and measurement
Observable: the transduction coefficient log(tau/K_A) for the ligand in each pathway, and its difference from the reference ligand's. Bias is reported as Delta-Delta-log(tau/K_A) or as the bias factor, its antilog. Procedure: full concentration-response curves for test and reference ligand in both pathways in the same cell background, fitted by the operational model, then differenced twice [S3, high] [S5, high]. Units: the coefficient and the bias factor are dimensionless; confidence intervals are mandatory, because the double difference compounds four fit uncertainties and a bias factor near 3 with wide intervals is not a finding (A12) [S3, high].

## 11. Temporal behaviour
Binding and proximal signalling are seconds; arrestin recruitment and internalisation occur over minutes; transcriptional consequences over hours. Because the pathways run on different clocks, the pathway distribution a ligand produces is time-dependent, and a bias estimate is therefore an estimate at a stated observation time rather than a constant of the ligand [S3, high]. Persistent biased signalling from internalised receptors adds a second phase whose duration outlasts occupancy [S6, moderate].

## 12. Clinical reasoning use
Question: can a wanted and an unwanted effect of one target be separated without leaving the target? If they are carried by different pathways and a ligand preferentially engages one, the answer may be yes, and the clinical consequence is an agent choice rather than a dose change [S1, moderate]. The error from ignoring the class is to treat all agonists at a target as interchangeable once potency is adjusted; the error from over-reading it is to treat a measured bias factor as a demonstrated clinical separation, which requires outcome data (A15, A39) [S4, moderate].

## 13. Intervention and pharmacological evidence
Oliceridine was approved for intravenous use in moderate to severe acute pain on the basis of randomised trials against morphine and placebo, which is the strongest clinical evidence for an agent developed on a bias rationale; the trials established analgesic efficacy, not that bias caused any respiratory advantage [Evidence: RCT] [S1, moderate]. Receptor-level work establishing pathway preference as a measurable property of ligands, with the quantification that controls for system amplification, is mechanistic [Evidence: mechanistic] [S3, high] [S5, high]. The competing interpretation that low intrinsic efficacy rather than pathway bias explains the clinical profile of these agents is itself supported by mechanistic receptor work and is unresolved [Evidence: mechanistic] [S4, moderate].

## 14. Non-biological realization
An input that triggers some but not all of the downstream behaviours of one interface: a call that returns the same object but, by its flags, causes logging and caching while skipping replication, where another call on the same endpoint does the reverse. The transferable analytical lesson is that an apparent preference must be normalised for the different amplification of the downstream paths before it is attributed to the input. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For each pathway i and ligand L, fit the operational model E_i = E_max,i·(tau_i[L])^n / ((K_A + [L])^n + (tau_i[L])^n) and extract the transduction coefficient log(tau_i/K_A). Relative activity for ligand L against reference R in pathway i is Delta-log(tau/K_A)_i = log(tau_L/K_A,L)_i - log(tau_R/K_A,R)_i. Bias between pathways 1 and 2 is the double difference Delta-Delta-log(tau/K_A) = Delta-log(tau/K_A)_1 - Delta-log(tau/K_A)_2, and the bias factor is 10 raised to that difference. The double difference is what removes pathway-specific amplification and reference-ligand idiosyncrasy; a single ratio of EC50 or E_max between pathways does not [S3, high] [S5, high].

## 16. Parameters and ranges
- operational efficacy of the ligand in one pathway | tau | pathway-specific; one ligand carries one value per pathway | dimensionless | [S5, high]
- functional dissociation constant from the operational fit | K_A | per ligand-target pair, in concentration units | mol/L | [S5, high]
- transduction coefficient for one ligand in one pathway | log(tau/K_A) | fitted per ligand-pathway pair | log10 of L/mol | [S3, high]
- bias as a double difference against a named reference | DDlogRA | 0 means unbiased; values are meaningful only with a confidence interval | dimensionless | [S3, high]
- bias factor, the antilog of the double difference | BF | above 1 favours the first pathway; reported factors for ligands called biased are commonly about 3 to 30 | dimensionless | [S3, high]
- half-maximal effective concentration in one pathway, not a bias measure on its own | EC50 | pathway- and system-specific | mol/L | [S5, high]
- maximal effect in one pathway, likewise not a bias measure on its own | E_max | pathway- and system-specific | response units of the declared measure | [S5, high]

## 17. Computational realization
A `BiasedAgonistRole` edge `{entity_ref, target_ref, pathway_a, pathway_b, reference_ligand, logRA per pathway, DDlogRA with interval, assay_refs, observation_window}` attached to the target's pathway graph, so that a target record carries a response vector rather than a scalar. RT03 (ontology and profile resolver) resolves the two pathways and refuses the role with one pathway; RT04 (type and unit checker) keeps log(tau/K_A) and the bias factor apart and refuses to compare a bias factor with a selectivity ratio; RT05 (semantic validator) refuses a bias assertion computed from raw E_max or EC50 ratios, refuses one with no reference ligand, and refuses a point estimate with no interval (A12); RT07 (plan composer) may propose an agent switch rather than a dose change when the problem is pathway distribution; RT11 (monitor) records that an outcome difference attributed to bias remains an untested causal claim until outcome evidence exists (A15). [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class bears on P018 MechanismMatched, since a mechanism match against a pathway-level hypothesis requires a pathway-resolved agent description; on P006 EvidenceSufficient, because a bias factor with wide intervals does not meet an evidential bar; and on P012 MappingEntitled, since a bias estimate measured in a recombinant cell background is not entitled to be reused in a native tissue without a declared mapping [S7, high].

## 19. Executable check
`bias_estimate(curves, reference)` computes the double difference with propagated uncertainty. It refuses to return a bias factor when fewer than two pathways or no reference ligand are supplied; refuses to compute bias from E_max or EC50 ratios alone; refuses to combine curves measured in different cell backgrounds or at different observation windows; refuses a bias factor whose confidence interval spans 1 to be reported as bias; and refuses to convert a bias factor into a predicted clinical effect separation.

## 20. Falsifier
If, with the reference ligand and both pathways measured in the same system and amplification properly normalised, the double difference was indistinguishable from zero, the bias assertion is false for that pathway pair. At class level: if a ligand recorded as biased showed the same transduction coefficient difference as the reference in every pathway pair tested, the class adds nothing for that agent. A clinical falsifier of the therapeutic claim built on bias, as against the measurement, is the demonstration that the supposedly spared effect occurs at equi-analgesic exposure.

## 21. Competency questions
- Against which reference ligand and which pathway pair is this agent's bias asserted, and with what confidence interval?
- Has the apparent pathway preference been normalised for differing receptor reserve and assay amplification?
- Does the measured bias correspond to any demonstrated separation of clinical effects, or is that still a hypothesis?

## 22. Axiom bindings
- A01 Contextualized identity: the role is held against a named target, pathway pair, reference ligand and system.
- A12 Uncertainty explicitness: a double-difference estimate without an interval is not a finding.
- A15 Association non-equivalence: a measured pathway preference is not a demonstrated separation of clinical effects.
- A39 Model-error allowance: the operational model's assumptions, particularly a common K_A across pathways, may fail and the estimate carries that risk.
- A45 Reference contextuality: reference ligand, cell background and observation window are part of the value.

## 23. Source register
- S1: Oliceridine injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology and clinical studies sections (label version and revision date to confirm); not verified online in this pass.
- S2: Wisler JW et al., 2007, A unique mechanism of beta-blocker action: carvedilol stimulates beta-arrestin signaling, Proceedings of the National Academy of Sciences 104(42):16657 to 16662; page range not independently verified.
- S3: Kenakin T and Christopoulos A, 2013, Signalling bias in new drug discovery: detection, quantification and therapeutic impact, Nature Reviews Drug Discovery 12(3):205 to 216.
- S4: Gillis A et al., 2020, Low intrinsic efficacy for G protein activation can explain the improved side effect profiles of new opioid agonists, Science Signaling 13(625):eaaz3140; interpretation summarised from knowledge, not re-read in this pass.
- S5: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S6: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S7: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P006, P012 and P018.

## 24. Known gaps and limitations
Release finding: the class is defined as a property of an agonist, but the quantity that establishes it, the double difference of transduction coefficients, belongs to a four-curve comparison rather than to the agent, so a runtime that stores Biased agonist as an attribute of a substance will lose the reference and the pathway pair. The record forces both into required attributes, but a comparison class, as Selectivity BCSO:0531 effectively is, would model it better. Second finding: the release has no class for a signalling pathway or transduction branch, so the pathway pair that individuates every instance can only be named in free text; Signal transduction BCSO:0636 is a process class, not an enumerable branch. Third finding: the parent chain makes a biased ligand that antagonises one pathway while activating another, such as carvedilol, an Agonist and an Antagonist at once, which is correct pharmacology and awkward for a single-parent hierarchy. Wanted link: a link to a Signalling pathway class, which this release does not contain at any tier; BCSOR:121 to BCSO:0636 Signal transduction is used as the nearest in-scope target. Relation wanted: a "preferentially engages, against reference" relation that carries the reference ligand and pathway pair as qualifiers.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
