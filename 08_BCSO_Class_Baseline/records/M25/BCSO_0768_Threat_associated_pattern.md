---
id: BCSO:0768
label: Threat-associated pattern
module: M25
parent: Information content entity
constraints: A03, A12, A28, A58
predicates: none
links:
  - BCSOR:120 BCSO:0635 | bound by: pre-encoded receptors bind the conserved pattern
  - BCSOR:105 BCSO:0759 | triggers: recognition of the pattern starts the inflammatory response
  - BCSOR:102 BCSO:0290 | indicator of: the pattern stands in for a modeled class of threat
  - BCSOR:019 BCSO:0756 | perturbed by: evasion alters or conceals the recognized feature
  - BCSOR:112 BCSO:0749 | tested by: discrimination tests candidate patterns against the self-nonself boundary
  - BCSOR:029 BCSO:0100 | evidence for: detection of the pattern is an evidence item about a threat class
---
# BCSO:0768 Threat-associated pattern

## 1. Identity
ID BCSO:0768, label Threat-associated pattern, module M25 Defense, Immunity & Repair, parent Information content entity (RC-3.0 draft addition, Tier 2).
Definition: "Conserved feature shared by a class of foreign agents and recognized by pre-encoded detectors."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: the class is the feature as recognized, not the molecule bearing it. As with Damage-associated signal BCSO:0753, every instance also has a material bearer (lipopolysaccharide, peptidoglycan, flagellin, double-stranded RNA, unmethylated CpG DNA), and the release provides no way to assert both (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: lipopolysaccharide of Gram-negative outer membrane recognized by TLR4 with MD-2 and CD14, peptidoglycan fragments by NOD receptors, flagellin by TLR5, double-stranded RNA by TLR3 and RIG-I, unmethylated CpG motifs by TLR9, beta-glucan by dectin-1, and N-formylated peptides by formyl peptide receptors [S1, high].
- Damage-associated signal BCSO:0753: origin is the host's own damaged components. Test: foreign agent class versus own damage. Mitochondrial DNA and formyl peptides sit at the boundary, since mitochondria are of bacterial descent and bear both readings [S2, high].
- Invasive replicator BCSO:0761: the agent bearing the pattern; the patterns are its recognizable features.
- Indicator BCSO:0099 and Biomarker BCSO:0191: observer-facing indicators; this pattern is read by the system's own detectors.
- Adversarial perturbation BCSO:0293: the change made to escape recognition is the perturbation; the pattern is what is perturbed.
- Conservation is what makes the pattern useful and is also an attribute to record: a feature essential to the agent cannot be dropped cheaply, which is why evasion of these patterns is concealment more often than alteration [S1, high].

## 4. Necessary conditions
- A feature shared across a class of foreign agents, not specific to one strain.
- Recognition by detectors encoded before exposure.
- Absence, or sequestration, of the feature in the host's own components, which is what makes recognition safe; this is the condition mitochondrial patterns violate.

## 5. Required attributes
- `feature_identity`, `agent_class` it marks, `receptor_refs`, `conservation_basis` (why the agent cannot drop it), `host_counterpart` where one exists, `detection_threshold` with unit.

## 6. Connections
- is_a Information content entity (parent, upper level).
- bound by (BCSOR:120) BCSO:0635 Receptor: the recognition event, asserting association without functional consequence, which the triggers link adds.
- triggers (BCSOR:105) BCSO:0759 Inflammatory response: recognition starts recruitment at the site.
- indicator of (BCSOR:102) BCSO:0290 Threat: the pattern is the system's own indicator standing in for a modeled class of threat, which is precisely its epistemic role.
- perturbed by (BCSOR:019) BCSO:0756 Defense evasion: concealment by capsule or alteration of the exposed feature is the countermeasure.
- tested by (BCSOR:112) BCSO:0749 Self-nonself discrimination: the discrimination evaluates whether the recognized feature marks nonself, which is what the formyl peptide and mitochondrial DNA cases put to the test.
- evidence for (BCSOR:029) BCSO:0100 Evidence item: a detection event is an evidence item about the presence of a threat class, not of a particular agent.

## 7. Domain profile bindings
Not warranted: these are molecular features recognized by the host, and clinical terminologies code the organisms and the host responses rather than the recognized features themselves.

## 8. Physiological exemplar
Lipopolysaccharide is the exemplar that joins this class to the shock case: the lipid A moiety of Gram-negative lipopolysaccharide, bound by CD14 and transferred to the TLR4-MD-2 complex, is among the most potent activators of innate defense known; in human volunteers intravenous endotoxin at about 2 to 4 ng/kg produces fever, tachycardia, cytokine release and a fall in vascular tone, a controlled model of the first hours of septic shock [S1, high] [S3, moderate]. It is also the honest demonstration of the class's reach and its limit: the pattern marks a vast class of organisms and says nothing about which one, nor whether an organism is present at all rather than only its shed membrane.

## 9. Failure and pathophysiology
Recognition fails when the pattern is concealed (polysaccharide capsules over peptidoglycan, intracellular residence) or when the detector is defective (rare TLR and signalling pathway defects causing specific infection susceptibility) [S1, high] [S4, high]. Recognition also succeeds too well: massive endotoxin exposure produces shock out of proportion to the burden, and endotoxin released by antibiotic-induced lysis can transiently worsen the response [S3, moderate]. The reasoning error is treating pattern detection as organism detection: an endotoxin assay, or a raised inflammatory response to a pattern, identifies a class, never an isolate (A12, A28) [authoring judgment].

## 10. Observables and measurement
Clinically these patterns are measured only indirectly, through the response they produce or through research assays: limulus amoebocyte lysate assay for endotoxin (endotoxin units per mL), beta-D-glucan assay for invasive fungal infection (pg/mL, with a commonly used positivity threshold around 80 pg/mL for one assay), and galactomannan index for Aspergillus [S5, moderate] [S6, moderate]. These assays detect a class-level feature, so they are screening tools with characteristic false positives (beta-D-glucan from gauze, some antibiotics and haemodialysis membranes), which is the operational face of the class's class-level nature (A44) [S6, moderate].

## 11. Temporal behaviour
Recognition is immediate on exposure, with signalling within minutes and transcriptional response within hours; in the human endotoxin model fever and cytokine peaks occur within one to three hours and resolve within about 24 hours [S3, moderate]. The patterns themselves are evolutionarily stable, which is why pre-encoding is viable at all; that stability is measured in evolutionary time, not clinical time.

## 12. Clinical reasoning use
Question: what class of agent does the available evidence mark, and what does it not tell me? It explains why a strongly positive class-level assay still requires culture or imaging to direct therapy, why beta-D-glucan is used as a rule-out more than a rule-in, and why a patient can be profoundly unwell from shed bacterial products with a sterile blood culture [S6, moderate] [S3, moderate].

## 13. Intervention and pharmacological evidence
Attempts to neutralize these patterns pharmacologically have largely failed. Anti-endotoxin antibodies and TLR4 antagonists, including eritoran, did not reduce mortality in severe sepsis trials [Evidence: RCT] [S7, high]. Polymyxin B haemoperfusion to remove endotoxin has not shown consistent mortality benefit [Evidence: RCT] [S8, moderate]. The clinically productive use of the class is diagnostic (beta-D-glucan and galactomannan guiding antifungal decisions) rather than therapeutic [Evidence: guideline] [S6, moderate]. Conjugate vaccines work the other way round, by making a concealed pattern visible to the adaptive arm [Evidence: observational] [S9, high].

## 14. Non-biological realization
Malware signatures, known attack patterns and jailbreak templates: a byte sequence or request shape shared across a family of attacks, matched by a pre-written rule, which fires on the family rather than on one sample [authoring judgment] [S10, high]. Mapping kind: functional; TM0. The counterpart carries class-level recognition, the pre-encoding, the false-positive consequences of matching a feature also present in legitimate traffic, and the concealment countermeasure; it does not carry conservation under selection, since an attacker can usually change a signature-bearing byte sequence cheaply, where an organism often cannot drop an essential structure.

## 15. Mathematical representation
Detection as a likelihood ratio over an agent class rather than an agent: LR = P(pattern | threat class)/P(pattern | no threat), with posterior odds = prior odds x LR. Because the pattern is shared across the class, P(pattern | threat class) is near 1 and the discriminating power sits entirely in the denominator, which is the false-positive rate from host counterparts and environmental contamination. The class therefore yields high sensitivity and limited specificity by construction, and no amount of assay improvement changes that, only the denominator does.

## 16. Parameters and ranges
- intravenous endotoxin dose producing a controlled inflammatory response in human volunteers | D_LPS_human | about 2 to 4 | ng/kg | [S3, moderate]
- time to peak fever and cytokine response in the human endotoxin model | t_peak_LPS | about 1 to 3 | hours | [S3, moderate]
- commonly used beta-D-glucan positivity threshold | C_BDG | about 80 | pg/mL | [S6, moderate]

## 17. Computational realization
A `ThreatAssociatedPattern` record `{feature_identity, agent_class, receptor_refs, conservation_basis, host_counterpart, detection_threshold, unit}`. RT05 refuses to let a class-level detection stand as identification of an agent (A12), and refuses a threshold with no assay named (A44); RT11 keeps the differential open at class level rather than collapsing it to one organism (A11); RT06 records the assay and its known interferences as provenance, since the false positives of these assays are procedural rather than random. [authoring judgment]

## 18. Predicate roles
No predicate names Threat-associated pattern in its source basis. A class-level detection is an evidence item P006 EvidenceSufficient weighs and characteristically finds insufficient on its own, and the pattern's presence is the input that P018 MechanismMatched needs sharpened before a mechanism-targeted therapy is justified [authoring judgment].

## 19. Executable check
`validate_threat_pattern(p)` refuses an instance tied to a single strain rather than a class, refuses one whose detectors are described as generated during exposure, refuses a detection used to identify an agent, and refuses a threshold with no assay and unit.

## 20. Falsifier
If a feature were shown not to be shared across the agent class it is claimed to mark, or if the detectors binding it were shown to be generated somatically during exposure rather than pre-encoded, the instance would not belong to this class. The human endotoxin model, in which a purified pattern alone reproduces much of the early septic picture, is the standing evidence that recognition of the pattern, not of the organism, drives the response [S3, moderate].

## 21. Competency questions
- What class of agent does this pattern mark, and what does its detection exclude?
- Does the host bear a counterpart of this feature, and could that explain a positive result?
- Can the agent conceal or drop this feature, and at what cost to itself?

## 22. Axiom bindings
- A03 Observation-state separation: the assay result is not the presence of the agent.
- A12 Uncertainty explicitness: class-level detection stays explicitly class-level.
- A28 Typed mapping: a pattern maps to a threat class under a declared scope, not to an organism by analogy.
- A58 Adversarial distinction: concealment of conserved features is a selected strategy, not noise.

## 23. Source register
- S1: Murphy K, Weaver C and Berg L, 2022, Janeway's Immunobiology, 10th edition, W. W. Norton; innate recognition chapter; edition and page to confirm.
- S2: Zhang Q et al., 2010, Circulating mitochondrial DAMPs cause inflammatory responses to injury, Nature 464(7285):104 to 107.
- S3: Suffredini AF and Noveck RJ, 2014, Human endotoxin administration as an experimental model in drug development, Clinical Pharmacology and Therapeutics 96(4):418 to 422.
- S4: Bousfiha A et al., 2022, The 2022 update of the IUIS phenotypical classification of human inborn errors of immunity, Journal of Clinical Immunology 42(7):1508 to 1520.
- S5: Hurley JC, 1995, Endotoxemia: methods of detection and clinical correlates, Clinical Microbiology Reviews 8(2):268 to 292.
- S6: Donnelly JP et al., 2020, Revision and update of the consensus definitions of invasive fungal disease from the EORTC and MSGERC, Clinical Infectious Diseases 71(6):1367 to 1376; mycological evidence criteria including beta-D-glucan.
- S7: Opal SM et al., 2013, Effect of eritoran, an antagonist of MD2-TLR4, on mortality in patients with severe sepsis (ACCESS), JAMA 309(11):1154 to 1162.
- S8: Dellinger RP et al., 2018, Effect of targeted polymyxin B hemoperfusion on 28-day mortality in patients with septic shock and elevated endotoxin level (EUPHRATES), JAMA 320(14):1455 to 1463.
- S9: Centers for Disease Control and Prevention, 2021, Epidemiology and Prevention of Vaccine-Preventable Diseases (Pink Book), 14th edition; Haemophilus influenzae type b and pneumococcal chapters; page to confirm.
- S10: Denning DE, 1987, An intrusion-detection model, IEEE Transactions on Software Engineering SE-13(2):222 to 232.

## 24. Known gaps and limitations
As with Damage-associated signal BCSO:0753, the parent Information content entity makes the class informational while every instance has a material bearer with a concentration and a clearance, and the release cannot assert both. The definition's "foreign agents" is contradicted by the mitochondrial case, where host-derived formyl peptides and unmethylated CpG DNA are read by the same pre-encoded detectors; the honest statement is that the detectors recognize features of bacterial origin, which the host partly shares, and neither this class nor BCSO:0753 can say that. Release finding: no relation says "recognized by the same detector as", which is the single most clinically consequential fact about this class and BCSO:0753, namely that sterile injury and infection are indistinguishable to the innate arm. The beta-D-glucan threshold in field 16 is assay-specific and is given as a commonly used figure graded moderate, not as a universal cut-off.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
