---
id: BCSO:0761
label: Invasive replicator
module: M25
parent: BCSO:0288
constraints: A14, A53, A57, A58
predicates: none
links:
  - BCSOR:003 BCSO:0758 | the replicator participates in infection as the replicating party
  - BCSOR:117 BCSO:0769 | has quality: virulence inheres in the replicator jointly with the host response
  - BCSOR:015 BCSO:0046 | consumes: replication consumes host resources
  - BCSOR:099 BCSO:0760 | mitigated by: pre-encoded barriers and effectors are the first mitigation
  - BCSOR:118 BCSO:0768 | has member: the replicator's conserved features are the patterns detectors recognize
  - BCSOR:019 BCSO:0338 | perturbed by: antimicrobial pressure selects among replicator variants
---
# BCSO:0761 Invasive replicator

## 1. Identity
ID BCSO:0761, label Invasive replicator, module M25 Defense, Immunity & Repair, parent BCSO:0288 Hazard (RC-3.0 draft addition, Tier 2).
Definition: "Self-replicating agent foreign to a host system that can enter, persist and multiply within it by consuming host resources."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A material entity in the role of a hazard. Parent Hazard BCSO:0288 fits ("a source... with the potential to produce harm"), and the class is deliberately generic: bacterium, virus, fungus, parasite, prion-like propagating agent, or self-copying code. [authoring judgment]

## 3. Scope and distinctions
Instances: Escherichia coli in the peritoneum after perforation, Staphylococcus aureus on an intravascular catheter, influenza A virus, Mycobacterium tuberculosis in a granuloma, Plasmodium falciparum.
- Hazard BCSO:0288 (parent): a hazard that does not replicate (a toxin, a sharp edge, a drug) is not an instance; replication is the differentia and is what makes the threat grow faster than the response.
- Threat actor BCSO:0291: an agent with intent; a replicator has no intent, which is the same tension as in Defense evasion BCSO:0756.
- Resident community BCSO:0737 (M24): commensal organisms replicate in the host and are not foreign in the relevant sense; an opportunistic infection by a resident organism is the hard case for the "foreign" clause (field 24).
- Intra-system clonal evolution BCSO:0351: the system's own cells replicating autonomously; not foreign, so not an instance, though the dynamics are similar.
- Invasive replicator is the agent; Infection BCSO:0758 is the process; Virulence BCSO:0769 is its damage-causing disposition.

## 4. Necessary conditions
- Self-replication using host resources.
- Foreignness to the host system under a declared boundary (A01's logic).
- Capacity to enter and persist; an agent that cannot cross a barrier or survive inside is a hazard but not invasive.

## 5. Required attributes
- `identity` (taxon or strain), `replication_rate` or doubling time, `resource_requirements`, `entry_routes`, `persistence_mode` (acute, latent, chronic), `resistance_profile`, `scale` (A53).

## 6. Connections
- is_a BCSO:0288 Hazard (parent).
- participates in (BCSOR:003) BCSO:0758 Infection: the replicator bears the replicating role in the infection process.
- has quality (BCSOR:117) BCSO:0769 Virulence: the disposition to cause host damage inheres in the replicator, realized jointly with the host response.
- consumes (BCSOR:015) BCSO:0046 Resource: iron, carbon sources, nucleotides, and in the viral case the host's synthetic machinery.
- mitigated by (BCSOR:099) BCSO:0760 Innate defense: barriers, complement and phagocytes are the standing mitigation, which is the safety reading A57 asks for.
- has member (BCSOR:118) BCSO:0768 Threat-associated pattern: the replicator's conserved features are members of its recognizable feature set.
- perturbed by (BCSOR:019) BCSO:0338 Selection pressure: antimicrobial exposure differentially enriches less susceptible variants.

## 7. Domain profile bindings
Clinical profiles bind this well: SNOMED CT has an organism hierarchy, NCBI Taxonomy provides authoritative taxon identifiers, and antimicrobial susceptibility results have LOINC analytes with EUCAST or CLSI breakpoint interpretations [S1, moderate] [S2, moderate].

## 8. Physiological exemplar
After a perforated viscus, enteric Gram-negative bacilli and anaerobes enter the peritoneum, a site with abundant nutrients and poor clearance; with a doubling time of about 20 minutes under favourable conditions, Escherichia coli can outpace a fixed clearance capacity within hours, which is why source control and timely antimicrobials are the two time-critical actions in septic shock [S3, high] [S4, high]. Staphylococcus aureus on an intravascular catheter adds biofilm persistence, which is why device removal is often required for cure [S5, high].

## 9. Failure and pathophysiology
The relevant failures are the host's: barrier breach, insufficient clearance capacity, and antimicrobial resistance that removes the pharmacological constraint. Resource competition is a direct mechanism of harm: iron sequestration by the host (hypoferraemia of inflammation) is a defensive response to the replicator's iron requirement, and iron supplementation during active infection may favour the organism [S6, moderate]. The reasoning error is treating identification of the organism as the end of the diagnostic task; burden, site and resistance decide management (A14) [authoring judgment].

## 10. Observables and measurement
Culture with identification and colony counts (colony-forming units per mL for urine or quantitative cultures), molecular load (copies per mL for viral load), antimicrobial susceptibility (minimum inhibitory concentration in mg/L against a breakpoint), imaging for the site and extent [S2, moderate] [S4, high]. Minimum inhibitory concentration is a property of the organism-drug pair measured under standard conditions, and its clinical meaning depends on achievable exposure at the site, which belongs to M21 (A43, A44) [authoring judgment].

## 11. Temporal behaviour
Bacterial doubling times from about 20 minutes (enteric bacilli in rich medium) to about 15 to 20 hours (Mycobacterium tuberculosis); viral replication cycles of hours; latency from weeks to decades [S3, high] [S7, high]. The generation time sets the pace of everything downstream, including how quickly resistance can emerge under pressure.

## 12. Clinical reasoning use
Question: what is replicating, how fast, where, and what constrains it? The answers set the urgency (fast replicator in a sterile space means hours, not days), the route (source control where clearance cannot reach, such as an abscess or a device), and the agent (susceptibility plus achievable exposure at the site) [S4, high].

## 13. Intervention and pharmacological evidence
Antimicrobials within one hour and source control as soon as feasible are guideline practice for septic shock [Evidence: guideline] [S4, high]. Device removal is recommended for catheter-related Staphylococcus aureus bacteraemia because biofilm shields the organism from both host effectors and drug [Evidence: guideline] [S5, high]. Antimicrobial stewardship exists because exposure selects resistant variants, so every course has a population-level cost [Evidence: guideline] [S8, moderate].

## 14. Non-biological realization
A computer worm or other self-copying process: it enters through an exposed service, persists across reboots, and multiplies using host CPU, memory and network bandwidth [authoring judgment] [S9, high]. Mapping kind: functional, with structural similarity in the replication dynamics; TM0. The counterpart carries replication, resource consumption, entry routes and selection under countermeasure pressure; its replication is not resource-limited in the same metabolic way, and it has designers, which biology does not.

## 15. Mathematical representation
Exponential growth under a resource constraint: dP/dt = mu_max·(S/(K_s + S))·P − c·P, with S the limiting host resource and c the clearance rate, which is Monod growth with removal. Net growth is positive while mu_max·S/(K_s + S) > c; defense can win either by raising c (effectors, drug) or lowering S (iron sequestration, nutritional immunity). Doubling time t_d = ln2/(mu_net) is the quantity that sets clinical urgency.

## 16. Parameters and ranges
- doubling time of Escherichia coli under favourable conditions | t_d_Ecoli | about 20 | minutes | [S3, high]
- doubling time of Mycobacterium tuberculosis | t_d_Mtb | about 15 to 20 | hours | [S7, high]
- recommended time to antimicrobials in septic shock | t_abx_shock | within 1 | hour | [S4, high]

## 17. Computational realization
An `InvasiveReplicator` entity record `{identity, replication_rate, resource_requirements, entry_routes, persistence_mode, resistance_profile, scale}`. RT05 refuses an identification with no site and burden, and refuses a susceptibility interpretation with no breakpoint standard declared; RT09 treats a fast replicator in a normally sterile space as a time-critical hazard with clocked obligations (A57); RT06 records the strain and susceptibility as versioned provenance so later resistance is traceable to prior exposure. [authoring judgment]

## 18. Predicate roles
No predicate names Invasive replicator in its source basis. An uncontained replicator in a sterile compartment is the hazard behind the UncontainedCriticalFailure conjunct of P001 Viable, and source control is an obligation P008 ObligationsResolved tracks [authoring judgment].

## 19. Executable check
`validate_invasive_replicator(r)` refuses an entity that does not self-replicate, refuses one that is a resident organism at its normal site unless invasion is asserted, refuses a susceptibility value with no method or breakpoint standard, and refuses a replication rate with no unit.

## 20. Falsifier
If an agent identified at a sterile site showed no increase in burden over a declared interval in the absence of any effective host or pharmacological constraint, it is not replicating there, and the instance is contamination or carriage rather than an invasive replicator.

## 21. Competency questions
- What is replicating, where, and how fast?
- What constrains it now: host clearance, drug, or nothing?
- Does the site require source control because clearance cannot reach it?

## 22. Axiom bindings
- A14 Causal-claim burden: attributing the patient's state to the identified organism states the model.
- A53 Scale binding: a within-host burden claim is not a population-transmission claim.
- A57 Hazard primacy: a replicating hazard in a sterile compartment demands declared containment and clocked action.
- A58 Adversarial distinction: selection under antimicrobial pressure is modelled apart from random variation.

## 23. Source register
- S1: SNOMED International, SNOMED CT, organism hierarchy; and NCBI Taxonomy; https://browser.ihtsdotools.org and https://www.ncbi.nlm.nih.gov/taxonomy.
- S2: European Committee on Antimicrobial Susceptibility Testing, Clinical breakpoints tables, https://www.eucast.org/clinical_breakpoints; version to confirm.
- S3: Madigan MT et al., 2021, Brock Biology of Microorganisms, 16th edition, Pearson; microbial growth chapter; edition and page to confirm.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Mermel LA et al., 2009, Clinical practice guidelines for the diagnosis and management of intravascular catheter-related infection: 2009 update by the IDSA, Clinical Infectious Diseases 49(1):1 to 45.
- S6: Weinberg ED, 2009, Iron availability and infection, Biochimica et Biophysica Acta 1790(7):600 to 605.
- S7: Cox RA, 2004, Quantitative relationships for specific growth rates and macromolecular compositions of Mycobacterium tuberculosis, Microbiology 150(Pt 5):1413 to 1426.
- S8: World Health Organization, Global action plan on antimicrobial resistance, 2015, WHO; https://www.who.int/publications/i/item/9789241509763; page to confirm.
- S9: Denning DE, 1987, An intrusion-detection model, IEEE Transactions on Software Engineering SE-13(2):222 to 232.

## 24. Known gaps and limitations
"Foreign to a host system" carries the whole weight of excluding resident organisms and the system's own proliferating cells, and it fails for opportunistic infection by a commensal, where the organism is not foreign but its location is; a location clause would be better than an origin clause. Parent Hazard BCSO:0288 is correct but loses the entity nature: an instance is a material entity bearing a hazard role, and the release has no way to say both. BCSOR:118 has member is used for the replicator's recognizable features, which stretches a membership relation to cover "has as a recognizable feature"; a "bears feature" relation would be honest. Prion-like propagating agents replicate without being organisms and sit awkwardly under both this class and Damage BCSO:0342.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
