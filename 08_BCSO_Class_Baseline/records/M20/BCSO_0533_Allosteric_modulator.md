---
id: BCSO:0533
label: Allosteric modulator
module: M20
parent: BCSO:0523
constraints: A01, A12, A34, A45, A56
predicates: none
links:
  - BCSOR:120 BCSO:0534 | binds: an allosteric modulator occupies a site topographically distinct from the orthosteric site
  - BCSOR:122 BCSO:0529 | acts at: the target bearing that site is where its effect is initiated
  - BCSOR:121 BCSO:0516 | modulates: it changes the affinity of the orthosteric ligand for the same target
  - BCSOR:121 BCSO:0521 | modulates: it changes the efficacy with which orthosteric occupancy is transduced
  - BCSOR:043 BCSO:0522 | an allosteric modulator interacts with the endogenous ligand, and its effect is read only against that probe
---
# BCSO:0533 Allosteric modulator

## 1. Identity
ID BCSO:0533, label Allosteric modulator, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0523 Ligand.
Frozen definition: "A ligand acting at an allosteric site that changes orthosteric ligand affinity and/or efficacy, with a saturable (ceiling) and probe-dependent effect."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A role, inherited from Ligand BCSO:0523: an entity is an allosteric modulator only with respect to a named target, a named allosteric site and a named orthosteric probe. The parent fits, because the class is a ligand first; the modulatory content is carried by the cooperativity it shows with the probe, not by binding itself. [authoring judgment]

## 3. Scope and distinctions
An instance is a named ligand at a named allosteric site changing a named orthosteric agonist's affinity or efficacy: a benzodiazepine at the GABA-A receptor enhancing GABA, cinacalcet at the calcium-sensing receptor enhancing calcium, maraviroc at CCR5 reducing chemokine and viral envelope interaction [S1, moderate] [S2, moderate].
- Positive and negative allosteric modulator (BCSO:0555 and BCSO:0545, Tier 2): the two signed subclasses; this class is their genus and covers a neutral allosteric ligand that binds the site and blocks other modulators without changing the probe response.
- Allosteric site BCSO:0534: the locus; this class is the ligand that occupies it.
- Orthosteric site (BCSO:0550, Tier 2): the reference site, which the modulator by definition does not occupy.
- Antagonist BCSO:0518 and Competitive antagonism (BCSO:0537, Tier 2): competitive block is surmountable without ceiling; allosteric effects saturate when the allosteric site is full, which caps the maximum possible shift whatever the modulator concentration [S3, high].
- Non-competitive antagonism (BCSO:0546, Tier 2): a negative allosteric modulator produces non-competitive antagonism as its process; the process and the ligand role are not the same class.
- Modulator BCSO:0526: the role genus for all parameter-changing agents; this class is the subset defined by acting at a distinct site on the same target.
- An agonist acting at an allosteric site (an allosteric agonist) is not an instance under this definition unless it also changes the orthosteric probe's affinity or efficacy; the definition requires the change, not merely the site.

## 4. Necessary conditions
- Occupancy of a site topographically distinct from the orthosteric site. Remove it and the agent is orthosteric, competitive or otherwise.
- A measured change in the orthosteric ligand's affinity or efficacy, not merely in the response. Remove it and the agent is a silent allosteric ligand.
- A declared probe, because the direction and size of the effect can differ between orthosteric agonists at the same target (probe dependence) (A45) [S3, high].
- Saturability: the effect reaches a ceiling as allosteric occupancy approaches one. Remove it and the mechanism is not allosteric as defined (A56).

## 5. Required attributes
- `entity_ref`, `target_ref`, `allosteric_site_ref`, `probe_ref` (the orthosteric ligand), `K_B` (modulator affinity for the allosteric site), `alpha` (affinity cooperativity), `beta` (efficacy cooperativity), `direction` (positive, negative, neutral), `ceiling_shift` (the maximal attainable fold change), `system_ref`, `concentration_range_tested`.

## 6. Connections
- is_a BCSO:0523 Ligand (frozen parent).
- binds (BCSOR:120) BCSO:0534 Allosteric site: occupancy of that site is the class's defining first step.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the effect is initiated at the target that bears both sites, so an allosteric modulator and an orthosteric agonist share a target while not sharing a site.
- modulates (BCSOR:121) BCSO:0516 Affinity: the alpha cooperativity factor is a change in the probe's equilibrium dissociation constant.
- modulates (BCSOR:121) BCSO:0521 Efficacy: the beta factor is a change in how far occupancy is transduced, and alpha and beta can carry opposite signs.
- interacts with (BCSOR:043) BCSO:0522 Endogenous ligand: the probe is usually the system's own transmitter or hormone, so a modulator's effect is conditional on endogenous signalling being present at all.
- Incoming: Negative and positive allosteric modulator (BCSO:0545, BCSO:0555) specialise it; Mechanism of action BCSO:0524 names the modulatory interaction; Allosteric site BCSO:0534 is bound by it.

## 7. Domain profile bindings
Not warranted: no external terminology in a named domain profile carries the modulator-probe pair with its cooperativity factors, so a code would identify the substance and lose the relational content the class exists to state. [authoring judgment]

## 8. Physiological exemplar
Allosteric modulation is not the mechanism of the vasopressors in the shared shock case, and saying so is part of the record: noradrenaline and the beta-blockers both act orthosterically at adrenoceptors, so neither shows a ceiling-limited, probe-dependent shift [S4, high]. The honest exemplar from the same patient is sedation during resuscitation: midazolam binds the benzodiazepine site at the interface between alpha and gamma subunits of the GABA-A receptor, distinct from the GABA site, and increases the receptor's response to GABA. Because the effect requires endogenous GABA and saturates when the benzodiazepine site is full, benzodiazepines preserve the timing and location of inhibitory signalling and have a ceiling on respiratory depression that a direct GABA-A agonist does not [S1, moderate] [S4, high]. That ceiling is the clinically relevant consequence of the saturability in the frozen definition.

## 9. Failure and pathophysiology
Three failure modes. First, no endogenous signal: a positive modulator is inert where the probe is absent, so the agent fails in exactly the setting where the deficit is upstream [S3, high]. Second, probe dependence: a modulator characterised against one orthosteric agonist can behave differently, even with opposite sign, against another at the same target, so a cooperativity value is not transportable across probes (A45) [S3, high]. Third, the ceiling misread as weakness: raising the dose past saturation of the allosteric site adds no further shift but adds off-target exposure, and the resulting apparent nonresponse is a saturation artefact rather than tolerance [authoring judgment]. Receptor-level adaptation also occurs: sustained positive modulation can be followed by reduced response over days, a modulatory analogue of tolerance [S4, high].

## 10. Observables and measurement
Observable: the shift in the probe's concentration-response or binding curve produced by the modulator, reported as a fold change in affinity (alpha) or efficacy (beta), and as the modulator's own affinity for the allosteric site (K_B). Procedure: probe curves at several modulator concentrations fitted globally to an allosteric ternary complex model, which separates K_B from alpha and beta; a Schild plot is diagnostic by failing, because allosteric interactions give curved Schild plots with a plateau rather than the unit-slope line of simple competition [S3, high] [S5, high]. Limits: the fitted parameters are strongly correlated and need a wide modulator concentration range to be identifiable, and a reported alpha without the probe named is not usable (A12) [authoring judgment].

## 11. Temporal behaviour
Binding and the consequent shift occur on the timescale of ordinary ligand association, typically seconds, so the modulated response tracks the probe's own dynamics rather than slowing them. This is the temporal signature of the class: the modulator changes the amplitude of a signal while leaving its onset and offset to the endogenous signal (BCSO:0522) [S3, high]. Offset follows modulator dissociation and clearance. Over days, counter-regulation of the target can change the baseline the modulator is operating on, so cooperativity measured early does not predict response later [S4, high].

## 12. Clinical reasoning use
Question: should this function be tuned where the system already signals, or replaced by a direct agonist? The answer picks between modulation and substitution, and it determines the expected pattern of failure: a modulator fails when endogenous signalling fails, a direct agonist does not. Ignoring the class produces two errors: escalating a modulator past the ceiling and reading the plateau as resistance, and expecting a modulator to work where the upstream signal is absent [S3, high] [S4, high].

## 13. Intervention and pharmacological evidence
Benzodiazepines are recommended as an option for sedation in mechanically ventilated patients but non-benzodiazepine sedation is preferred in several critical care guidelines because of delirium and duration of ventilation, so the ceiling advantage does not settle the clinical choice [Evidence: guideline] [S6, moderate]. Cinacalcet, a positive allosteric modulator of the calcium-sensing receptor, lowers parathyroid hormone in secondary hyperparathyroidism in randomised trials and is licensed for it, an example of allosteric modulation reaching registration on the strength of its probe dependence [Evidence: RCT] [S2, moderate]. The allosteric ternary complex model, with its saturable and probe-dependent predictions, is the mechanistic basis for distinguishing these agents from competitive antagonists [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
A context input that rescales a module's response to its primary input without replacing it: an attention-temperature or gain term applied to a layer, a configuration value that multiplies a learned weight, or a gate that raises the effect of whatever signal arrives on the main channel. The two transferable properties are that the effect is nil when the primary input is absent, and that it saturates once the context channel is at its limit. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
The allosteric ternary complex model: with orthosteric ligand A at the orthosteric site and modulator B at the allosteric site, the affinity of A becomes K_A/alpha when B is bound, reciprocally the affinity of B becomes K_B/alpha, and the efficacy of A is multiplied by beta. Occupancy of A in the presence of B is f_A = ([A]/K_A)·(1 + alpha[B]/K_B) / (1 + [A]/K_A + [B]/K_B + alpha[A][B]/(K_A·K_B)). The maximal attainable shift in A's affinity as [B] tends to infinity is alpha, which is the formal statement of the ceiling in the definition; for alpha > 1 the modulator is positive on affinity, for alpha < 1 negative, and for alpha = 1 neutral on affinity while beta may still differ from 1 [S3, high] [S5, high]. In Schild terms, the apparent dose ratio produced by a negative modulator tends to the finite limit DR_max = 1/alpha as [B] rises, so the Schild plot bends to a plateau instead of rising on a unit-slope line, which is how the class is told from Competitive antagonism BCSO:0537 [S7, high].

## 16. Parameters and ranges
- affinity cooperativity factor between modulator and probe | alpha | above 1 positive, below 1 negative, 1 neutral; commonly 0.01 to 100 | dimensionless | [S3, high]
- efficacy cooperativity factor | beta | above 1 enhances transduction, below 1 reduces it | dimensionless | [S3, high]
- equilibrium dissociation constant of the modulator for the allosteric site | K_B | per modulator-site pair, in concentration units | mol/L | [S3, high]
- equilibrium dissociation constant of the orthosteric probe, the quantity alpha scales | K_D | per probe-target pair, in concentration units | mol/L | [S5, high]
- maximal attainable fold shift in probe affinity, reached at saturating modulator | alpha_ceiling | equals alpha; a measured ceiling below the fitted alpha indicates model misfit | dimensionless | [S3, high]
- Schild slope expected for an allosteric interaction, as against unit slope for simple competition | m_Schild | below 1 with a plateau; a value of 1 argues against allosterism | dimensionless | [S7, high]
- fraction of allosteric sites occupied at [B] = K_B, the point past which further dosing buys little shift | f_occ | 0.5 | dimensionless | [S5, high]

## 17. Computational realization
An `AllostericModulatorRole` edge `{entity_ref, target_ref, allosteric_site_ref, probe_ref, K_B, alpha, beta, direction, system_ref}` and a ternary-complex occupancy term in the dose-response block, replacing the competitive term when the site relationship is allosteric. RT03 (ontology and profile resolver) resolves the two sites and refuses the role when the site resolves as orthosteric; RT04 (type and unit checker) keeps alpha and beta dimensionless and refuses to treat alpha as a concentration; RT05 (semantic validator) refuses a cooperativity value with no probe named, refuses to transport alpha from one probe to another, and refuses to apply the Schild relation to an allosteric pair; RT07 (plan composer) caps proposed escalation at the saturation point rather than at a formal maximum dose; RT11 (monitor) reads a plateau at rising exposure as saturation rather than nonresponse, and flags loss of the endogenous probe as a reason the agent will be inert. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class qualifies P018 MechanismMatched: a positive modulator matches a mechanism of insufficient signalling only when endogenous signalling is present, so the mechanism match is conditional on the probe. It qualifies P017 ReassessmentRequired, because the saturation plateau must not be scored as inadequate exposure, and P012 MappingEntitled, because a cooperativity factor measured with one probe or preparation is not entitled to be reused with another [S8, high].

## 19. Executable check
`allosteric_shift(probe_conc, K_D, modulator_conc, K_B, alpha, beta)` returns predicted probe occupancy, predicted response and the fraction of the attainable ceiling used. It refuses to compute when the probe is not named; refuses to return a dose ratio through the Schild equation for a pair declared allosteric; refuses an alpha or beta that is not dimensionless or is non-positive; refuses to predict any effect when probe concentration is zero and beta alone is supplied, because a pure modulator with no direct agonism has nothing to modulate; and refuses to extrapolate the shift beyond alpha.

## 20. Falsifier
If, in the declared system, raising the modulator concentration produced an unbounded parallel rightward or leftward shift of the probe curve with a unit-slope Schild plot and no plateau, the interaction is competitive and the allosteric assertion is wrong. At class level: if a ligand recorded here changed the probe's response identically for every probe tested at the target, the probe dependence the definition requires is absent and the record overstates the mechanism.

## 21. Competency questions
- Is the endogenous signal present for this modulator to act on, and what happens to the agent's effect if it is not?
- What is the maximum shift this modulator can produce, and at what concentration is that ceiling reached?
- Does the cooperativity measured with one agonist carry over to the agonist this patient is actually exposed to?

## 22. Axiom bindings
- A01 Contextualized identity: the role is held against a named target, site, probe and system.
- A12 Uncertainty explicitness: cooperativity factors are correlated fit parameters and must carry their uncertainty.
- A34 Semantic determinacy: alpha, beta and K_B have declared domains and units so validation is deterministic.
- A45 Reference contextuality: probe dependence makes the reference agonist part of the value.
- A56 Regime awareness: the model changes regime at saturation of the allosteric site, and escalation past it behaves differently.

## 23. Source register
- S1: Sigel E and Ernst M, 2018, The benzodiazepine binding sites of GABA-A receptors, Trends in Pharmacological Sciences 39(7):659 to 671; page range not independently verified.
- S2: Nemeth EF and Goodman WG, 2016, Calcimimetic and calcilytic drugs: feats, flops, and futures, Calcified Tissue International 98(4):341 to 358; page range not independently verified.
- S3: Christopoulos A and Kenakin T, 2002, G protein-coupled receptor allosterism and complexing, Pharmacological Reviews 54(2):323 to 374.
- S4: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, GABA and anxiolytic drugs, and adrenergic transmission (chapter and page to confirm); not verified online in this pass.
- S5: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S6: Devlin JW et al., 2018, Clinical practice guidelines for the prevention and management of pain, agitation/sedation, delirium, immobility, and sleep disruption in adult patients in the ICU, Critical Care Medicine 46(9):e825 to e873; recommendation wording summarised from knowledge, not re-read in this pass.
- S7: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.
- S8: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P012, P017 and P018.

## 24. Known gaps and limitations
Release finding: the frozen parent is Ligand BCSO:0523 rather than Modulator BCSO:0526, so the class inherits binding but not the modulatory role, and the module's two role trees (Ligand and Modulator) both have a claim on it; the record carries the modulatory content through BCSOR:121 links instead. A later release should either place it under Modulator or state that Ligand and Modulator are orthogonal role axes. Second finding: the definition's "and/or" makes affinity-only, efficacy-only and mixed modulators one class, although they are told apart by different experiments and have different clinical consequences; the record handles this with separate alpha and beta attributes. Third finding: an allosteric agonist, which activates from the allosteric site without changing the probe's affinity or efficacy, falls outside every class in this release. Wanted link: BCSOR:005 BCSO:0558 Allosteric cooperativity, Tier 3, which is the quality this class's alpha and beta express and which should be linked once Tier 3 is in scope. Relation wanted: a "cooperative with, against probe" relation carrying the probe as a qualifier, since BCSOR:121 modulates cannot say which probe the modulation is defined against.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
