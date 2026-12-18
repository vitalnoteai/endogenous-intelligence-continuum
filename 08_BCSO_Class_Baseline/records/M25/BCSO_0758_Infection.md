---
id: BCSO:0758
label: Infection
module: M25
parent: BCSO:0081
constraints: A09, A14, A32, A41
predicates: none
links:
  - BCSOR:003 BCSO:0761 | the invasive replicator participates in the infection as the replicating party
  - BCSOR:105 BCSO:0759 | triggers: establishment and replication start the inflammatory response
  - BCSOR:109 BCSO:0229 | has phase: entry, establishment, replication and spread are ordered stages
  - BCSOR:015 BCSO:0046 | consumes: replication consumes host resources
  - BCSOR:024 BCSO:0342 | infection causes damage both directly and through the host response
  - BCSOR:044 BCSO:0804 | follows: an infection follows a transmission event where the source is another host
---
# BCSO:0758 Infection

## 1. Identity
ID BCSO:0758, label Infection, module M25 Defense, Immunity & Repair, parent BCSO:0081 Pathological process (RC-3.0 draft addition, Tier 2).
Definition: "Process of entry, establishment and replication of an invasive replicator within a host system."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process with two participants, host and replicator. Parent Pathological process BCSO:0081 fits by convention but is arguable: colonization and latent infection meet the definition while producing no dysfunction, and BCSO:0081 requires a process that produces, maintains or propagates dysfunction or damage (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is entry, establishment and replication of a foreign replicator in a host: bacteraemia from a perforated viscus, pneumonia, a catheter-related bloodstream infection, latent tuberculosis, chronic hepatitis B.
- Invasive replicator BCSO:0761: the agent; infection is the process it participates in.
- Transmission BCSO:0804 (M26): movement between hosts; infection begins where transmission ends.
- Colonization: presence and replication without invasion of normally sterile sites; the definition's "within a host system" does not separate it, so the record carries invasiveness as an attribute (field 24).
- Infectious disease and sepsis: the manifest clinical conditions. Sepsis is defined as life-threatening organ dysfunction caused by a dysregulated host response to infection, so the infection is the trigger and the host response is what makes it sepsis [S1, high].
- Inflammatory response BCSO:0759: the host's reaction, present in sterile injury too.
- Defense-induced damage BCSO:0746: the share of harm the host itself causes, which in sepsis is most of it.

## 4. Necessary conditions
- An invasive replicator foreign to the host.
- Entry past a barrier, establishment at a site, and replication there. Remove replication and the event is exposure or contamination.
- A host system whose resources support the replication.

## 5. Required attributes
- `replicator_ref` with identity, `portal_of_entry`, `site`, `phase` (entry, establishment, replication, spread, latency), `burden` where measurable, `host_response_ref`, `time` (A02).

## 6. Connections
- is_a BCSO:0081 Pathological process (parent).
- participates in (BCSOR:003) BCSO:0761 Invasive replicator: read from the process to the participant; the replicator bears the replicating role.
- triggers (BCSOR:105) BCSO:0759 Inflammatory response: establishment and replication start local and then systemic recruitment.
- has phase (BCSOR:109) BCSO:0229 Phase: the definition itself is staged, and phase decides what intervention is possible (prevention, early treatment, source control).
- consumes (BCSOR:015) BCSO:0046 Resource: replication draws host substrate, iron and energy.
- causes (BCSOR:024) BCSO:0342 Damage: under a declared model, both by direct cytopathic or toxic effect and through the host response; apportioning the two is the clinical problem [S1, high].
- follows (BCSOR:044) BCSO:0804 Transmission: where the source is another host, the transmission event precedes the infection.

## 7. Domain profile bindings
Clinical profiles bind this densely: SNOMED CT and ICD-10 code infections by site and organism, LOINC codes culture and molecular results, and Sepsis-3 provides an operational definition with SOFA scoring [S1, high] [S2, moderate].

## 8. Physiological exemplar
Intra-abdominal infection after a perforated viscus is the exemplar that joins this module to the shock case: enteric organisms enter the peritoneum, establish and replicate, the host response becomes systemic, and the patient presents in septic shock with vasodilation and a lactate above 2 mmol/L [S1, high]. Under Sepsis-3, septic shock is sepsis with persisting hypotension requiring vasopressors to maintain a mean arterial pressure of 65 mmHg or more together with a lactate above 2 mmol/L despite adequate fluid resuscitation, and carries hospital mortality in excess of 40 percent [S1, high]. The source must be controlled: antimicrobials alone do not resolve an undrained collection [S3, high].

## 9. Failure and pathophysiology
Harm arises jointly from the replicator (toxin, cytopathic effect, resource consumption, obstruction) and from the host response (BCSO:0746), and the balance differs by organism: tetanus and diphtheria are almost purely toxin-driven, while meningococcaemia and much of septic shock are response-driven [S4, high] [S1, high]. The reasoning errors are reading a positive culture as the cause of the patient's state when it is colonization, and reading a negative culture as absence of infection when prior antimicrobials, fastidious organisms or sampling explain it (A12, A41) [S3, high].

## 10. Observables and measurement
Culture of a normally sterile site (the reference standard, with its sensitivity limits), molecular detection (nucleic acid amplification, copies per mL), antigen tests, imaging for a source, and host-response markers (white cell count, C-reactive protein, procalcitonin ng/mL, lactate mmol/L) [S3, high]. Host markers measure the response, not the infection, which is the central measurement confusion in this area (A03, A41) [authoring judgment].

## 11. Temporal behaviour
Incubation from hours (staphylococcal toxin-mediated) to weeks or months (tuberculosis, hepatitis B), and latency for years. In septic shock the clinically decisive window is short: the Surviving Sepsis Campaign recommends antimicrobials within one hour for septic shock [S3, high]. Replication is exponential until a constraint binds, which is why delay costs disproportionately.

## 12. Clinical reasoning use
Question: is there an infection, where, with what, and how much of the patient's state is the organism rather than the response? It drives the four decisions of acute care: source identification and control, antimicrobial choice and timing, support of the failing organ, and modulation of the response. Ignoring the host-response share leads to escalating antimicrobials in a patient whose organism is already controlled and whose dysfunction is now response-driven (A09) [S1, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
For septic shock the guideline bundle is antimicrobials within one hour, fluid resuscitation, source control, and noradrenaline as the first-line vasopressor titrated to a mean arterial pressure target of 65 mmHg [Evidence: guideline] [S3, high]. Noradrenaline raises vascular tone through alpha-1 agonism with some beta-1 inotropy; its effect-site half-life is short, of the order of minutes, so titration is rapid [Evidence: mechanistic] [S5, moderate]. A patient on chronic beta-blockade blunts the compensatory tachycardia, so heart rate and shock index understate the deficit, which is this programme's standing lesson [Evidence: expert consensus] [S6, moderate] [authoring judgment]. Anti-inflammatory therapy aimed at the host response has repeatedly failed to improve survival in sepsis trials [Evidence: RCT] [S7, moderate].

## 14. Non-biological realization
Compromise of a host by self-replicating code: a worm entering through an unpatched service, establishing persistence and replicating using the host's CPU, memory and network [authoring judgment] [S8, high]. Mapping kind: functional, approaching structural for the staged entry-establish-replicate sequence; TM0. The counterpart carries staging, resource consumption and the response-versus-agent damage split (an aggressive quarantine can cost more than the worm), and it does not carry latency with host-integrated genomes, for which the analogue is weak.

## 15. Mathematical representation
Within-host dynamics as a target-cell or resource-limited model: dP/dt = r·P·(1 − P/P_max) − k·I·P, with P replicator burden and I immune effector level, and dI/dt = a·P − d·I. Establishment requires the basic within-host reproduction number R_0_host = r/(k·I_0 + delta) to exceed 1, which is why inoculum size and baseline defense both matter. Host damage is H = c_P·∫P dt + c_I·∫I dt, the two-term form that makes the apportionment question explicit.

## 16. Parameters and ranges
- lactate threshold in the Sepsis-3 septic shock definition | Lac_shock | above 2 | mmol/L | [S1, high]
- mean arterial pressure target in septic shock | MAP_target | 65 | mmHg | [S3, high]
- recommended time to antimicrobials in septic shock | t_abx_shock | within 1 | hour | [S3, high]
- SOFA increase defining sepsis in a patient with infection | dSOFA | 2 or more | points | [S1, high]
- hospital mortality of septic shock under the Sepsis-3 definition | mort_shock | above 0.40 | fraction | [S1, high]

## 17. Computational realization
An `Infection` process record `{replicator, portal, site, phase, burden, evidence, host_response_ref, interval}`. RT05 refuses an infection assertion supported only by host-response markers, and refuses equating a positive culture from a non-sterile site with infection; RT09 enforces the time-critical actions as obligations with clocks (antimicrobials, source control) rather than recommendations; RT11 maintains the two-term damage ledger (organism versus response) so escalation targets the dominant term; RT06 records sampling and prior antimicrobial exposure as provenance for a negative culture (A13 logic). [authoring judgment]

## 18. Predicate roles
No predicate names Infection in its source basis. An uncontained infection with organ dysfunction is the paradigm case of the UncontainedCriticalFailure conjunct in P001 Viable, and source control is the kind of obligation P008 ObligationsResolved tracks [authoring judgment].

## 19. Executable check
`validate_infection(i)` refuses an instance with no named or hypothesized replicator, refuses one asserted from host-response markers alone, refuses a claim of controlled infection while a source-control obligation is open, and refuses to attribute all organ dysfunction to the organism when a dysregulated host response is documented.

## 20. Falsifier
If a patient's organ dysfunction persisted unchanged after the replicator was demonstrably eradicated and the source controlled, the dysfunction is not maintained by the infection but by the host response or by established damage, which is the clinical form of the two-term model's test [S1, high].

## 21. Competency questions
- Is there an infection, and what is the evidence apart from the host response?
- Which phase is it in, and what action does that phase permit?
- How much of this patient's state is the organism and how much the response to it?

## 22. Axiom bindings
- A09 Many-to-many manifestation: the same septic picture arises from several organisms and from sterile injury.
- A14 Causal-claim burden: attributing the patient's state to the organism names the model and evidence.
- A32 Safety priority: source control and timely antimicrobials are safety obligations that dominate optimization of other targets.
- A41 Observation act/result separation: a culture result is a record produced by a procedure, not the infection itself.

## 23. Source register
- S1: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810.
- S2: SNOMED International, SNOMED CT, infectious disease hierarchy; https://browser.ihtsdotools.org.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: Casadevall A and Pirofski LA, 2003, The damage-response framework of microbial pathogenesis, Nature Reviews Microbiology 1(1):17 to 24.
- S5: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenergic agonists chapter; edition and page to confirm.
- S6: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; circulatory shock and baroreceptor chapters; edition and page to confirm.
- S7: Marshall JC, 2014, Why have clinical trials in sepsis failed?, Trends in Molecular Medicine 20(4):195 to 203.
- S8: Denning DE, 1987, An intrusion-detection model, IEEE Transactions on Software Engineering SE-13(2):222 to 232.

## 24. Known gaps and limitations
Release finding: the definition covers colonization and latency, which produce no dysfunction, while the parent Pathological process BCSO:0081 requires dysfunction or damage; either the definition should say "invasion of a site where the replicator is not normally tolerated" or the parent should be a neutral process class, since latent tuberculosis is an infection and not a pathological process. The resident microbiome (BCSO:0737 Resident community) replicates within the host and is not infection, and only the "foreign to a host system" clause of BCSO:0761 keeps it out, which is weak for opportunistic infection by a resident organism. Nothing in the relation set expresses the joint determination of damage by replicator and host response, which is the damage-response framework's central claim and the reason the record carries a two-term equation in field 15. Wanted link (Tier 3): the granuloma and containment-of-persistent-replicator case has no class.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
