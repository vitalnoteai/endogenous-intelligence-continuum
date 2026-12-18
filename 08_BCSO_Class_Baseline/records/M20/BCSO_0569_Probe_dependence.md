---
id: BCSO:0569
label: Probe dependence
module: M20
parent: Quality
constraints: A01, A45, A50, A53
predicates: none
links:
  - BCSOR:117 BCSO:0533 | quality of: probe dependence is a quality of an allosteric modulator, held jointly with the target it acts at
  - BCSOR:097 BCSO:0558 | coupled to: it is the variation of the cooperativity factors across orthosteric ligands, so the two are measured together
  - BCSOR:043 BCSO:0522 | interacts with: the probe that matters clinically is usually the endogenous ligand, not the assay agonist
  - BCSOR:025 BCSO:0552 | contributes to: apparent specificity changes with the probe, so this quality enters any specificity claim
  - BCSOR:066 BCSO:0213 | probe dependence is the validity limit that bounds transport of a modulator's effect from one agonist to another
---
# BCSO:0569 Probe dependence

## 1. Identity
ID BCSO:0569, label Probe dependence, module M20 Pharmacodynamics & Modulation, release parent Quality.
Release definition (RC-3.0 draft, Tier 3): "The dependence of an allosteric modulator's effect on which orthosteric ligand occupies the target."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A quality of a modulator-target pair: the sensitivity of its cooperativity to the identity of the orthosteric ligand. It is second-order, a quality of how another quantity varies, which makes it unusual in the module and is the reason the record keeps its bearer explicit. The parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one modulator at one target, with cooperativity factors stated for two or more named orthosteric ligands that differ: a muscarinic or metabotropic glutamate receptor modulator whose potentiation of one agonist exceeds or reverses its effect on another is the canonical form [S1, high] [S2, moderate].
- Allosteric cooperativity BCSO:0558: the first-order quantity, alpha and beta for one probe. Probe dependence is its variation across probes, and a record of one without the other is incomplete.
- Selectivity BCSO:0531 and Pharmacological specificity BCSO:0552: selectivity between targets. Probe dependence is variation within one target, across ligands, and the two are routinely confused because both appear as "the effect differs".
- Biased agonism BCSO:0535: variation across downstream pathways for one ligand. Probe dependence is variation across ligands for one pathway; a modulator can show both at once, and distinguishing them needs the pathway held fixed while the probe varies.
- Transportability assumption BCSO:0264: the general epistemic class. Probe dependence is the pharmacological reason such an assumption is needed when carrying modulator data between agonists.
- Silent allosteric modulator BCSO:0570: an agent silent against one probe may be an active modulator against another, so even silence is probe-dependent.
- The separating test: hold target, pathway, system and response fixed, change the orthosteric ligand, and see whether alpha or beta changes. If they do, the modulator is probe-dependent at that target.

## 4. Necessary conditions
- At least two named orthosteric probes measured against the same modulator at the same target and pathway (A45).
- A fixed pathway and response measure across the comparison; otherwise biased agonism is being measured instead (A53).
- Cooperativity factors, or at least limiting shifts, reported per probe so that a difference can be stated quantitatively.
- A declared transport claim whenever the effect measured against one probe is used for another, which is the practical point of the class (A50).

## 5. Required attributes
- `modulator_ref`, `target_ref`, `pathway`, `probe_list` with `alpha` and `beta` per probe, `system_ref`, `response_measure`, `endogenous_probe_measured` (boolean), `method`, `source_ref`.

## 6. Connections
- is_a Quality (upper level, not one of the 300).
- quality of (BCSOR:117) BCSO:0533 Allosteric modulator: the modulator is the bearer, jointly with the target at which the probes are compared.
- coupled to (BCSOR:097) BCSO:0558 Allosteric cooperativity: probe dependence is the across-probe variation of those factors, so neither class is usable without the other.
- interacts with (BCSOR:043) BCSO:0522 Endogenous ligand: the probe that decides clinical behaviour is the endogenous agonist, and a modulator characterised only against synthetic agonists has not been characterised for use.
- contributes to (BCSOR:025) BCSO:0552 Pharmacological specificity: a specificity claim that does not state its probe may be an artefact of probe choice rather than a property of the agent.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: this quality is itself the validity limit on transporting a modulator's effect between agonists.
- Incoming: Positive allosteric modulator BCSO:0555, Negative allosteric modulator BCSO:0545 and Pharmacological specificity BCSO:0552 all name this class as a wanted link in their field 24.

## 7. Domain profile bindings
Not warranted: no terminology in the named domain profiles codes the dependence of one agent's effect on which other ligand is present at the same target. [authoring judgment]

## 8. Physiological exemplar
Allosteric modulation at muscarinic acetylcholine receptors: a modulator's cooperativity with the endogenous agonist acetylcholine differs from its cooperativity with synthetic orthosteric agonists used in screening, so a potentiation measured in a screening assay can be smaller, absent or reversed against the ligand the patient actually has [S1, high] [S2, moderate]. The consequence is a development rule rather than a bedside one: modulators intended to work with endogenous tone must be characterised against the endogenous ligand, because the whole therapeutic argument for allosteric modulation, that it preserves the spatial and temporal pattern of physiological signalling, rests on cooperativity with that ligand and no other [S1, high]. In the haemorrhage and shock exemplar the class has no direct instance, since the agents in that case act at orthosteric sites; the honest statement is that probe dependence is why no allosteric modulator of adrenoceptors has entered that setting with transportable data [authoring judgment].

## 9. Failure and pathophysiology
Probe substitution is the failure the class exists to name: a modulator's effect characterised against a convenient agonist is assumed to hold for the endogenous one, and the assumption fails silently, because nothing in the data flags it [S1, high]. Sign reversal is its sharp form: a modulator positive against one probe can be negative against another, so the error is not a miscalibration but a wrong direction [S2, moderate]. Attribution failure: an apparent probe dependence can arise from the probes' different pathway bias rather than from the modulator, which is why the pathway must be held fixed [S3, moderate]. The reasoning failure in a built system is to store one cooperativity per modulator-target pair, which makes the quality unrepresentable.

## 10. Observables and measurement
Observable: the set of cooperativity factors or limiting curve shifts for one modulator at one target, indexed by probe; the quality itself is observed as their dispersion. Procedure: parallel experiments with several orthosteric ligands, including the endogenous one, under one pathway and response measure, fitted with the allosteric operational model [S1, high] [S4, high]. Limits: dispersion across probes is only interpretable when the probes' own efficacies and the system's amplification are accounted for, since a high-reserve system compresses differences in beta; and a null result, meaning no probe dependence, is as system-bound as a positive one [S1, high] [S4, high].

## 11. Temporal behaviour
The quality has no time course of its own. It acquires one indirectly: where the endogenous probe's concentration varies in time, as with a phasically released transmitter, the modulator's net effect varies with that time course, so a probe-dependent modulator produces an effect whose size tracks endogenous signalling rather than its own exposure. This is the mechanism behind the claim that modulators act only where and when the endogenous ligand acts [S1, high].

## 12. Clinical reasoning use
Question: does what is known about this modulator, measured against a laboratory agonist, apply to the ligand this patient has? The class forces that question to be asked before any modulator effect is carried into a plan. The error from ignoring it is to predict potentiation and obtain none, or to predict the wrong direction, with nothing in the record marking the prediction as untested for that probe [S1, high] [S2, moderate].

## 13. Intervention and pharmacological evidence
The requirement to characterise an allosteric modulator against the endogenous orthosteric ligand before claiming a therapeutic effect is an IUPHAR nomenclature and practice recommendation, and the reported cases of sign reversal across probes are the mechanistic evidence behind it [Evidence: expert consensus] [S1, high]; [Evidence: mechanistic] [S2, moderate]. No outcome-level evidence is cited here, because the class's consequences appear in development and prediction rather than in any trial endpoint of its own.

## 14. Non-biological realization
The context-dependence of a modifier: an adapter, system prompt or retrieval module that improves one task's behaviour and degrades another's, so that its measured benefit is a property of the task mix it was measured on rather than of the modifier. The transferable rule is the same as the pharmacological one: characterise the modifier against the input the deployment will actually see, and treat a benefit measured on a proxy workload as untested. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For modulator B at target R with probes A_i, each pair carries its own factors: alpha_i for affinity and beta_i for efficacy, so the limiting fold-shift at saturating modulator is alpha_i·beta_i. Probe dependence is the statement that the map i -> (alpha_i, beta_i) is not constant, and it is quantified as the dispersion of log(alpha_i·beta_i) across probes, or in the sharp case by a sign change of log(alpha_i·beta_i) between probes. A single-probe record implicitly asserts that this map is constant, which is the hidden assumption the class exposes; formally, transporting a modulator effect from probe j to probe k is licensed only under the assumption alpha_j·beta_j = alpha_k·beta_k, which is exactly a transportability assumption and should be recorded as one [S1, high] [S4, high] [authoring judgment].

## 16. Parameters and ranges
- affinity cooperativity factor, indexed by probe | alpha | one value per orthosteric ligand; the set, not the value, is what this class describes | dimensionless | [S1, high]
- efficacy cooperativity factor, indexed by probe | beta | one value per orthosteric ligand; sign reversal between probes is the sharp case | dimensionless | [S1, high]
- limiting fold-shift against a given probe at saturating modulator | DR | alpha·beta for that probe | dimensionless | [S4, high]
- transducer ratio of the system, which compresses differences in beta when it is high | tau | system-specific; high values hide probe dependence on the efficacy side | dimensionless | [S4, high]
- dispersion of the limiting shift across the probes measured, the quantity that stands for this quality | sd_log_DR | zero means no probe dependence detected in the probes tested, not none | dimensionless (log units) | [authoring judgment]

## 17. Computational realization
Cooperativity records are keyed on `(modulator, target, pathway, probe)` rather than on `(modulator, target)`, so probe dependence is representable by construction; a `ProbeDependence` summary record `{modulator_ref, target_ref, pathway, probes_tested, endogenous_probe_measured, dispersion, sign_reversal}` sits over them. RT04 (type and unit checker) keeps the factors dimensionless; RT05 (semantic validator) refuses to answer a query about a modulator's effect without a probe in the query, refuses to substitute one probe's factors for another's without a transport assumption record (A50), and refuses to treat a modulator as characterised when the endogenous probe was not measured (A45); RT07 (plan composer) marks any predicted modulator effect as untested for the probe in question when no record exists; RT11 (monitor) expects a probe-dependent modulator's effect to track endogenous ligand release rather than its own exposure. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class is the pharmacological ground of P012 MappingEntitled for modulator data, since carrying an effect from one probe to another is a mapping whose entitlement this quality bounds; it also constrains P006 EvidenceSufficient, because evidence gathered against a non-endogenous probe is not sufficient for a claim about endogenous tone, and P018 MechanismMatched, which must carry the probe in the match [S5, high].

## 19. Executable check
`probe_dependence_valid(record)` requires the modulator, target, pathway, at least two probes with their factors, the system and the response measure, and a flag for whether the endogenous probe was among them. It refuses a summary that compares probes measured on different pathways or response measures; refuses to report "no probe dependence" when only one probe was tested; refuses to substitute one probe's cooperativity for another's without a declared transport assumption; and refuses to mark a modulator as characterised for clinical reasoning when the endogenous probe was not tested.

## 20. Falsifier
If a modulator's cooperativity factors were found to be identical, within confidence, across a wide and well-chosen set of orthosteric ligands at one target and pathway, that modulator would not be probe-dependent and the class would not apply to it. At class level: if no modulator anywhere showed a material change in alpha or beta across probes under fixed pathway and system, the class would have no instances and the transport caution it imposes would be unnecessary.

## 21. Competency questions
- Does this modulator's measured effect apply to the orthosteric ligand the patient actually has?
- Could the direction of this modulator's effect reverse with a different agonist at the same target?
- Is an apparent difference across agonists a property of the modulator or of the agonists' own pathway bias?

## 22. Axiom bindings
- A01 Contextualized identity: the quality inherits the target, pathway, system and the set of probes it was established over.
- A45 Reference contextuality: every cooperativity in the set is defined against a named probe, and the set is the reference context of this quality.
- A50 Transportability burden: using one probe's data for another is a transport claim and must declare its assumption.
- A53 Scale binding: the comparison holds only at the pathway and preparation it was made in.

## 23. Source register
- S1: Christopoulos A, Changeux JP, Catterall WA, Fabbro D, Burris TP, Cidlowski JA, Olsen RW, Peters JA, Neubig RR, Pin JP, Sexton PM, Kenakin TP, Ehlert FJ, Spedding M and Langmead CJ, 2014, International Union of Basic and Clinical Pharmacology. XC. Multisite pharmacology: recommendations for the nomenclature of receptor allosterism and allosteric ligands, Pharmacological Reviews 66(4):918 to 947; cited for probe dependence, its nomenclature and the requirement to test the endogenous ligand; not opened in this session.
- S2: Kenakin T, 2005, New concepts in drug discovery: collateral efficacy and permissive antagonism, Nature Reviews Drug Discovery 4(11):919 to 927; cited for reported probe-dependent and sign-reversing modulator effects; pages not independently verified, graded moderate.
- S3: Kenakin T, 2011, Functional selectivity and biased receptor signaling, Journal of Pharmacology and Experimental Therapeutics 336(2):296 to 302; cited for the need to hold the pathway fixed when attributing probe dependence; pages not independently verified.
- S4: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162; cited for the transducer ratio and the operational form the allosteric model extends.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006, P012 and P018.

## 24. Known gaps and limitations
Release finding: the definition restricts the class to allosteric modulators, but the same phenomenon occurs wherever an agent's effect depends on which other ligand is present, including an uncompetitive antagonist whose block depends on the activating agonist and a functional antagonist whose convergence depends on the opposing signal; the record keeps the definition's scope and notes that a wider class would be defensible. Second finding: probe dependence is a quality of how another quality varies, and the release has no construct for a second-order quality, so the bearer is stated in the BCSOR:117 link and in the required attributes rather than in the definition. Third: the class is the pharmacological case of Transportability assumption BCSO:0264 in M16, but no relation in this release connects an instance of a limit to the epistemic class that formalises it; BCSOR:114 realizes class runs between domains rather than within the ontology, so the connection is prose in field 3. Fourth: a null result is unrepresentable as stated, since "no probe dependence" always means "none among the probes tested"; the executable check enforces that reading because the definition does not.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
