---
id: BCSO:0804
label: Transmission
module: M26
parent: BCSO:0014
constraints: A14, A37, A53, A58
predicates: none
links:
  - BCSOR:002 BCSO:0777 | process of: transmission is a process between members of a population
  - BCSOR:026 BCSO:0007 | transmission is mediated by a contact or route connecting a source member to a recipient
  - BCSOR:002 BCSO:0579 | has process: exposure of the recipient to the causal agent is a step of transmission
  - BCSOR:024 BCSO:0758 | in the infectious case, successful transmission causes infection of the recipient
  - BCSOR:103 BCSO:0796 | subject of: the reproduction number quantifies transmission
  - BCSOR:099 BCSO:0296 | transmission is mitigated by containment (isolation, quarantine, segmentation)
---
# BCSO:0804 Transmission

## 1. Identity
ID BCSO:0804, label Transmission, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0014 Process. Tier 2.
Definition (RC-3.0 additions): "A process by which a condition or causal agent propagates from one member of a population to another through a contact or route."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process between two or more members of a population, carried by a contact or route. Parent Process fits. Each transmission event has a source, a recipient, a route and an agent or condition. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent or condition, source, recipient (or the population-level pattern), route, and time. Examples: measles transmitted by airborne route; hepatitis B by blood; social transmission of a behaviour; malware spread between hosts.
- Cascade BCSO:0091: propagation within one system. Test: are source and recipient different members of a population?
- Infection BCSO:0758: entry and replication within one host; transmission ends where infection begins.
- Exposure BCSO:0579: contact of a system with an agent; transmission requires a source member, while exposure can come from the environment.
- Reproduction number BCSO:0796: a population summary of transmission.
- Invasive replicator BCSO:0761: an agent that is transmitted; transmission is the process.

## 4. Necessary conditions
- A source member carrying the condition or agent.
- A recipient member of the same population.
- A contact or route linking them. Without a route the second case is co-exposure from a common source, not transmission.

## 5. Required attributes
- `agent_or_condition_ref`, `source_ref`, `recipient_ref`, `route` (contact, droplet, airborne, vehicle, vector, vertical, parenteral, or network channel), `time` (A02), `evidence_of_linkage` (epidemiological, genomic), `setting`, `scale` (A53).

## 6. Connections
- is_a BCSO:0014 Process (RC-3.0 parent).
- process of (BCSOR:002) BCSO:0777 Population: spread among household members.
- mediated by (BCSOR:026) BCSO:0007 Connection: shared air space, a blood transfusion, a network link.
- has process (BCSOR:002) BCSO:0579 Exposure: the recipient inhales the virus.
- causes (BCSOR:024) BCSO:0758 Infection: establishment of measles virus in the recipient.
- subject of (BCSOR:103) BCSO:0796 Reproduction number: secondary cases per case.
- mitigated by (BCSOR:099) BCSO:0296 Containment: airborne isolation.

## 7. Domain profile bindings
Not warranted: transmission routes are described in infection control guidance by category, and no single terminology code represents the general propagation process across biological and non-biological domains.

## 8. Physiological exemplar
Transfusion in haemorrhagic shock is itself a transmission route: blood-borne agents (hepatitis B and C, HIV) can pass from donor to recipient, which donor selection and testing are designed to prevent [authoring judgment]. Healthcare transmission routes are classed as contact, droplet and airborne, with matching precautions; measles is airborne and needs airborne isolation [S1, high].

## 9. Failure and pathophysiology
Transmission is the failure from the population's point of view. Reasoning failures: attributing linked cases to transmission when they share a common source; assuming a single route when several operate; ignoring heterogeneity in contacts, so that a few members (or hubs) cause most spread [S3, high]; and modelling adaptive spread (malware, misinformation) as random when an adversary adapts (A58). [authoring judgment]

## 10. Observables and measurement
Secondary attack rate among contacts, serial interval, contact tracing chains, genomic linkage of source and recipient, and population-level incidence and reproduction number [S2, high].

## 11. Temporal behaviour
Bounded by the source's infectious period and the serial interval; population-level spread grows or declines depending on whether R exceeds one [S2, high].

## 12. Clinical reasoning use
Question: can this condition pass from this patient to others, by which route, and what precautions are needed? Ignoring the class leads to missed isolation and outbreaks in healthcare settings [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Standard precautions for all patients and transmission-based precautions (contact, droplet, airborne) matched to the route reduce healthcare transmission [Evidence: guideline] [S1, high]. In networks, targeting highly connected nodes reduces spread more than random coverage [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
Propagation of malware, poisoned data, misinformation or a behaviour among agents through communication channels, shared data stores or model weights; segmentation and quarantine are containment. Mapping kind: structural; TM0. Adversarial spread is modelled separately from random spread (A58). [authoring judgment]

## 15. Mathematical representation
Pairwise: P(transmission from i to j in dt) = β_ij × contact_ij(t) dt, with β the per-contact transmissibility. Population SIR: dS/dt = −β S I / N, dI/dt = β S I / N − γ I; R0 = β / γ [S2, high]. On a network with degree distribution P(k), the threshold depends on ⟨k²⟩ / ⟨k⟩ [S3, high].

## 16. Parameters and ranges
- basic reproduction number from per-contact components | R0_components | c × p × D (contacts per time × transmission probability per contact × infectious duration) | dimensionless | [S2, high]
- secondary attack rate among exposed contacts | SAR | secondary cases / exposed susceptible contacts | proportion | [S2, high]

## 17. Computational realization
A `Transmission` event or edge in a contact graph with source, recipient, route and evidence. RT07 (reasoning engine) infers likely chains from contact and genomic evidence; RT08 (planner) chooses route-matched precautions; RT05 (semantic validator) refuses a transmission edge with no route or with source and recipient as the same member (that is a cascade). [authoring judgment]

## 18. Predicate roles
No predicate names Transmission. A transmission risk from a patient or agent enters P007 ActionAdmissible as a safety condition (for example placing a patient in a shared room) [S4, high]. [authoring judgment]

## 19. Executable check
`validate_transmission(x)` refuses an instance with no route, refuses one whose source and recipient are the same system, and refuses a transmission claim between cases explained equally by a shared exposure source unless linkage evidence is given.

## 20. Falsifier
If interrupting the stated route (for example airborne isolation for an agent recorded as airborne) produced no reduction in secondary cases, the route as recorded would be wrong.

## 21. Competency questions
- By which route can this condition pass to others, and which precautions match it?
- Are these linked cases transmission or a common source?
- Which members or nodes drive most transmission?

## 22. Axiom bindings
- A14 Causal-claim burden: a transmission link is a causal claim needing linkage evidence.
- A37 Multi-scale consistency: pairwise transmission and population spread are related through an explicit model.
- A53 Scale binding: the claim states whether it is about one pair or the population.
- A58 Adversarial distinction: adaptive spread (malware, campaigns) is modelled separately from random contact.

## 23. Source register
- S1: Siegel JD, Rhinehart E, Jackson M, Chiarello L and the Healthcare Infection Control Practices Advisory Committee, 2007, Guideline for Isolation Precautions: Preventing Transmission of Infectious Agents in Healthcare Settings, Centers for Disease Control and Prevention.
- S2: Anderson RM and May RM, 1991, Infectious Diseases of Humans: Dynamics and Control, Oxford University Press (page to confirm).
- S3: Pastor-Satorras R and Vespignani A, 2001, Epidemic spreading in scale-free networks, Physical Review Letters 86(14):3200 to 3203.
- S4: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007.

## 24. Known gaps and limitations
Release finding: the definition says "a condition or causal agent propagates", which covers both an agent moving (a virus) and a condition arising in the recipient (infection); these are distinct, and the second requires susceptibility. No relation names source and recipient roles; wished relations: "transmitted from / transmitted to" or roles "source" and "recipient". Mitigated by (BCSOR:099) is declared for hazards or threats; it is applied to a process here. Process of Population (BCSOR:002) is a stretch, since a population is an aggregate, not a participant. Wanted link: BCSOR:105 BCSO:0808 Outbreak, Tier 3 (transmission above baseline produces an outbreak).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
