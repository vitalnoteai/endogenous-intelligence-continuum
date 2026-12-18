---
id: BCSO:0769
label: Virulence
module: M25
parent: Disposition
constraints: A09, A14, A27, A53
predicates: none
links:
  - BCSOR:005 BCSO:0758 | virulence is realized in the infection process, jointly with the host response
  - BCSOR:117 BCSO:0761 | quality of: virulence inheres in the invasive replicator
  - BCSOR:027 BCSO:0759 | moderated by: the magnitude of the host response changes realized damage in both directions
  - BCSOR:024 BCSO:0342 | virulence is realized as damage to host components under a declared model
  - BCSOR:025 BCSO:0756 | contributed to by: evasion raises realized damage by prolonging replication
  - BCSOR:027 BCSO:0755 | moderated by: host defense deficiency raises the damage a given replicator causes
---
# BCSO:0769 Virulence

## 1. Identity
ID BCSO:0769, label Virulence, module M25 Defense, Immunity & Repair, parent Disposition (RC-3.0 draft addition, Tier 2).
Definition: "Disposition of an invasive replicator to cause host damage, realized jointly by replicator properties and host response."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A disposition, and specifically a relational one: the definition makes the realization conditions include the host, so the bearer is the replicator but the disposition is not intrinsic to it. Parent Disposition fits, and the release's own note ("virulence is relational, not intrinsic") is the damage-response framework's central claim [S1, high]. [authoring judgment]

## 3. Scope and distinctions
Instances: the virulence of Clostridium tetani, realized almost entirely through a toxin and barely at all through the host response; of Neisseria meningitidis, realized largely through the host's inflammatory response to its lipooligosaccharide; of Pneumocystis jirovecii, realized only in a host with deficient cell-mediated defense; of Mycobacterium tuberculosis, realized as granulomatous tissue destruction by the host's own response [S1, high] [S2, high].
- Invasive replicator BCSO:0761: the bearer. Virulence is its damage-causing disposition.
- Infection BCSO:0758: the process in which it is realized.
- Hazard BCSO:0288 and Severity BCSO:0126: a hazard's potential and a condition's measured severity; virulence sits between them as a disposition of the agent realized in a host.
- Susceptibility BCSO:0779 (M26): the host-side disposition. Virulence and susceptibility are the two halves of one relation, and the release provides no relation joining them (field 24).
- Transmissibility: a separate property that virulence does not entail; the two can vary independently, which is why the "virulence declines over time" claim is not generally true [S1, moderate].

## 4. Necessary conditions
- A bearer that is an invasive replicator.
- A disposition to cause host damage, not merely to replicate; a harmlessly replicating commensal has none in the relevant host.
- Realization conditions that include a specified host response; a virulence claim with no host specified is incomplete (A53).

## 5. Required attributes
- `replicator_ref`, `host_context` (species, immune status), `damage_mechanisms` (toxin, cytopathic, resource consumption, host-response-mediated), `damage_measure`, `evidence_scope` (A14).

## 6. Connections
- is_a Disposition (parent, upper level).
- realized in (BCSOR:005) BCSO:0758 Infection: the disposition is realized in the infection process, jointly with the host response, which is the definition's own clause.
- quality of (BCSOR:117) BCSO:0761 Invasive replicator: read from the quality to its bearer; the disposition inheres in the replicator.
- moderated by (BCSOR:027) BCSO:0759 Inflammatory response: the host response changes the magnitude and even the direction of realized damage, which is the damage-response framework's U-shaped curve.
- causes (BCSOR:024) BCSO:0342 Damage: under a declared model, realized virulence appears as damage to host components.
- contributed to by (BCSOR:025) BCSO:0756 Defense evasion: read as contributes to, from evasion's side, since evasion prolongs replication under an intact defense and so raises realized damage; the link is placed here because the contribution is to virulence.
- moderated by (BCSOR:027) BCSO:0755 Defense deficiency: the same replicator causes more damage in a host whose capacity is short, which is the whole category of opportunistic infection.

## 7. Domain profile bindings
Clinical profiles bind proxies rather than the disposition: case fatality ratio and severity scores by organism and syndrome, antimicrobial resistance phenotype as a modifier of realized harm, and SNOMED CT organism-specific disease concepts; no terminology codes virulence itself [S3, moderate].

## 8. Physiological exemplar
Pneumococcal disease shows the relation in both directions: Streptococcus pneumoniae colonizes the nasopharynx of a substantial fraction of healthy children with no damage at all, and the same organism causes fulminant sepsis in an asplenic adult, where the missing innate filter is the host-side term [S4, high] [S5, high]. Meningococcaemia shows host-response-mediated realization: the lipooligosaccharide-driven inflammatory response produces the vascular collapse and purpura, so much of the damage is the host's own [S2, high]. Tetanus shows the opposite pole: the toxin alone produces the disease, in a host whose immune response is barely involved, which is why passive antitoxin works [S6, high].

## 9. Failure and pathophysiology
The reasoning failures are the point of the class. Ranking organisms by intrinsic virulence misleads when the host term dominates: the same isolate is harmless in one patient and lethal in another, and the damage-response framework was formulated because neither pathogen-centred nor host-centred accounts fit the data [S1, high]. The second failure is assuming damage rises monotonically with host response: damage is highest at both weak and excessive response and lowest in between, so suppressing or boosting the response can each help or harm depending where the patient sits on that curve [S1, high] [authoring judgment]. The third is projecting a population-level virulence estimate onto an individual, which A53 forbids.

## 10. Observables and measurement
Population proxies: case fatality ratio, attack rate and severity distribution for an organism in a defined population; experimental measures: median lethal dose or median infectious dose in a declared model system (and the model is part of the measurement, not a detail); individual-level: the realized damage itself, by organ dysfunction scores [S1, moderate] [S7, moderate]. Every measure is conditional on a host population, so a virulence figure without its host context is uninterpretable (A45 logic) [authoring judgment].

## 11. Temporal behaviour
Realization follows the infection's own course, from hours (toxin-mediated disease) to decades (chronic hepatitis to cirrhosis and carcinoma). The disposition itself changes over evolutionary time under selection, and not reliably toward attenuation: virulence evolves toward whatever maximizes transmission, which can be high [S1, moderate].

## 12. Clinical reasoning use
Question: how much damage will this organism do in this host, and through which mechanism? It splits the therapeutic target: a toxin-mediated disease needs antitoxin and source removal, a host-response-mediated disease needs support and sometimes modulation, and a resource- or replication-driven disease needs the organism killed. It also warns against the common inference from organism identity alone to prognosis, since the host term often dominates [S1, high] [S2, high].

## 13. Intervention and pharmacological evidence
Where virulence is toxin-mediated, neutralizing the toxin works: tetanus immune globulin and diphtheria antitoxin are standard, and in the tetanus case the toxin, not the organism, is the whole disease [Evidence: guideline] [S6, high]. Where the host term dominates, the interventions are host-side: vaccination and antibiotic prophylaxis in asplenia reduce realized damage without changing the organism at all [Evidence: guideline] [S5, high]. Adjunctive dexamethasone in bacterial meningitis reduces unfavourable outcomes, which is modulation of the host-response term rather than of the organism [Evidence: RCT] [S8, high]. Antimicrobials act on the replicator term and remain the mainstay in septic shock, within the hour [Evidence: guideline] [S9, high].

## 14. Non-biological realization
Malware impact severity on a given system configuration: the same binary is inert on a patched host, destructive on an unpatched one with broad privileges, and catastrophic where it reaches a system whose own automated response amplifies the damage [authoring judgment] [S10, high]. Mapping kind: functional; TM0. The counterpart carries relationality precisely, since severity scoring frameworks already separate the agent's properties from the environment's, and it carries the amplification case; it does not carry the U-shaped response curve, which has no established engineering analogue.

## 15. Mathematical representation
Realized damage as a function of replicator burden P and host response magnitude E: D = c_P·P + c_E·E, with P itself falling as E rises, P = P(E) decreasing. Substituting gives D(E) = c_P·P(E) + c_E·E, which is U-shaped in E when P(E) falls steeply at low E: damage is high at weak response (burden term) and at excessive response (response term), with a minimum between. Virulence is then the pair of coefficients (c_P, c_E) together with the shape of P(E), not a scalar, which is the formal reason a single virulence number is not well defined.

## 16. Parameters and ranges
- nasopharyngeal pneumococcal carriage in healthy young children, which is virulence unrealized | f_carriage_Spn | about 0.20 to 0.50 | fraction | [S4, moderate]
- relative contribution coefficients of burden and host response to realized damage | c_P, c_E | organism- and host-specific | damage units per unit burden or response | [authoring judgment]
- hospital mortality of septic shock, a realized-damage measure in a defined population | mort_shock | above 0.40 | fraction | [S9, high]

## 17. Computational realization
A `Virulence` disposition record `{replicator_ref, host_context, damage_mechanisms, damage_measure, evidence_scope}`. RT05 refuses a virulence assertion with no host context (A53) and refuses a population estimate applied to an individual without a declared transport assumption (A50's logic); RT11 maintains the two-term damage ledger from Infection BCSO:0758 so the dominant term is visible before escalation; RT09 treats a response-modulating action as gated on an assessment of where the patient sits on the response curve rather than on organism identity. [authoring judgment]

## 18. Predicate roles
No predicate names Virulence in its source basis. It supplies the agent-side term that P018 MechanismMatched needs when choosing between a toxin-directed, organism-directed and response-directed therapy, and it is the kind of population-derived estimate A50 and P012 MappingEntitled require transport assumptions for [authoring judgment].

## 19. Executable check
`validate_virulence(v)` refuses an instance with no host context, refuses a scalar virulence value offered without its damage mechanism and measure, refuses a population estimate used for an individual with no transport assumption, and refuses to attribute damage to the organism where the record shows the host response as the dominant term.

## 20. Falsifier
If the same replicator, at the same burden, produced the same damage across hosts with widely different defense capacity and response magnitude, virulence would be intrinsic rather than relational and the definition's joint-realization clause would be wrong. The standing evidence against that is carriage versus invasive disease with one organism, and opportunistic infection by organisms that are harmless in competent hosts [S4, high] [S1, high].

## 21. Competency questions
- How much damage will this organism do in this host, and by which mechanism?
- Is the dominant term the organism or the host's response to it?
- Does a population virulence estimate transport to this patient?

## 22. Axiom bindings
- A09 Many-to-many manifestation: one organism produces outcomes from carriage to death depending on the host.
- A14 Causal-claim burden: attributing damage to the organism's virulence names the model and the evidence scope.
- A27 External reuse: case fatality ratios and severity scores from established sources are referenced rather than reinvented.
- A53 Scale binding: a population-level virulence estimate is not an individual-level claim.

## 23. Source register
- S1: Casadevall A and Pirofski LA, 2003, The damage-response framework of microbial pathogenesis, Nature Reviews Microbiology 1(1):17 to 24.
- S2: Brandtzaeg P and van Deuren M, 2012, Classification and pathogenesis of meningococcal infections, Methods in Molecular Biology 799:21 to 35.
- S3: SNOMED International, SNOMED CT, infectious disease and organism hierarchies; https://browser.ihtsdotools.org.
- S4: Bogaert D, De Groot R and Hermans PWM, 2004, Streptococcus pneumoniae colonisation: the key to pneumococcal disease, Lancet Infectious Diseases 4(3):144 to 154.
- S5: Rubin LG et al., 2014, 2013 IDSA clinical practice guideline for vaccination of the immunocompromised host, Clinical Infectious Diseases 58(3):e44 to e100; asplenia section.
- S6: World Health Organization, Tetanus vaccines: WHO position paper, Weekly Epidemiological Record 92(6):53 to 76, 2017; management of tetanus-prone wounds and antitoxin.
- S7: Madigan MT et al., 2021, Brock Biology of Microorganisms, 16th edition, Pearson; pathogenesis chapter, median lethal and infectious dose; edition and page to confirm.
- S8: de Gans J and van de Beek D, 2002, Dexamethasone in adults with bacterial meningitis, New England Journal of Medicine 347(20):1549 to 1556.
- S9: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810; and Evans L et al., 2021, Surviving Sepsis Campaign guidelines 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S10: FIRST, Common Vulnerability Scoring System version 3.1 specification, https://www.first.org/cvss/v3.1/specification-document; environmental metrics; section to confirm.

## 24. Known gaps and limitations
Virulence and Susceptibility BCSO:0779 are the agent-side and host-side halves of one relation, and the release has no relation joining them; the record therefore uses moderated by toward Defense deficiency BCSO:0755 and Inflammatory response BCSO:0759 to carry the host term, which understates that the disposition is not well defined without a host at all. BCSOR:025 contributes to is one-way, so the contribution evasion makes to virulence had to be written from this class with the reading stated in prose. The U-shaped damage curve, which is the framework's main contribution, cannot be expressed in the relation set and lives only in field 15. The parent Disposition is an upper-level label with no release definition of its own, so nothing constrains what counts as a realization condition. Release finding: no class exists for transmissibility, which is routinely confused with virulence and varies independently of it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
