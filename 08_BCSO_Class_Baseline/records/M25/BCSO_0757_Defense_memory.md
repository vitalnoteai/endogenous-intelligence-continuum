---
id: BCSO:0757
label: Defense memory
module: M25
parent: Disposition
constraints: A02, A22, A28, A45
predicates: none
links:
  - BCSOR:005 BCSO:0750 | defense memory is realized in a faster and larger adaptive response on re-exposure
  - BCSOR:111 BCSO:0758 | inhibits: memory shortens or prevents establishment of a repeat infection
  - BCSOR:070 BCSO:0222 | persists for: memory has a declared persistence, from months to decades
  - BCSOR:018 BCSO:0763 | constrained by: maintaining memory populations draws on regenerative and proliferative reserve
  - BCSOR:102 BCSO:0781 | indicator of: measured memory stands in for acquired protection
  - BCSOR:024 BCSO:0791 | retained memory across a population causes population immunity above a threshold share
---
# BCSO:0757 Defense memory

## 1. Identity
ID BCSO:0757, label Defense memory, module M25 Defense, Immunity & Repair, parent Disposition (RC-3.0 draft addition, Tier 2).
Definition: "Retained exposure-acquired change in a defense system that enables faster, stronger or more specific response on re-exposure."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A disposition: it is not manifest until re-exposure, and it is borne by a material substrate (memory B and T cells, long-lived plasma cells, and in the trained-immunity case epigenetically reprogrammed myeloid progenitors). Parent Disposition fits well, and is a better fit than any process class because memory does nothing until triggered. [authoring judgment]

## 3. Scope and distinctions
Instances: memory B cells and long-lived plasma cells maintaining specific antibody, memory T-cell subsets, and trained innate immunity, where beta-glucan or BCG exposure reprograms myeloid progenitors to respond more strongly but without specificity [S1, high] [S2, moderate].
- Adaptive defense BCSO:0750: the mechanism that forms memory and deploys it. Memory is the retained residue.
- Clonal selection BCSO:0752: the process that produces the memory population.
- Acquired protection BCSO:0781 (M26): the reduced susceptibility that results. Memory can exist with little protection when the threat has drifted, which is the pair's whole point [S3, high].
- Memory trace BCSO:0673 (M23): the cognitive class. Same word, different system; no link is asserted, and the homonym is a release finding.
- Self-tolerance BCSO:0766: also exposure-acquired and retained, but it enables a weaker response, not a stronger one; the definition's "faster, stronger or more specific" excludes it.
- Defense memory is specific in the adaptive case and nonspecific in the trained-immunity case, so specificity is an attribute, not a necessary condition.

## 4. Necessary conditions
- A change in the defense system acquired through an exposure (natural or induced).
- Retention of that change after the exposure ends and the response has contracted.
- A faster, stronger or more specific response on re-exposure; without that, the retained change is a scar in the defense system, not memory.

## 5. Required attributes
- `pattern_ref` (or "nonspecific" for trained immunity), `substrate` (memory B, memory T, long-lived plasma cell, trained myeloid), `magnitude` (titre or cell frequency), `persistence` with horizon (A22), `acquisition_route` (infection, vaccination), `time` (A02).

## 6. Connections
- is_a Disposition (parent, upper level).
- realized in (BCSOR:005) BCSO:0750 Adaptive defense: memory is realized when re-exposure drives a secondary response.
- inhibits (BCSOR:111) BCSO:0758 Infection: memory truncates or prevents establishment and replication on re-exposure.
- persists for (BCSOR:070) BCSO:0222 Duration: the class requires a declared persistence, which is antigen- and vaccine-specific.
- constrained by (BCSOR:018) BCSO:0763 Regenerative reserve: maintaining and recalling memory populations depends on proliferative and progenitor capacity, which falls with age [S4, moderate].
- indicator of (BCSOR:102) BCSO:0781 Acquired protection: a measured titre or memory frequency stands in for protection, imperfectly.
- causes (BCSOR:024) BCSO:0791 Population immunity: under a declared transmission model, memory held by a sufficient share of a population protects susceptible members indirectly.

## 7. Domain profile bindings
Clinical profiles bind the measurements and the record: immunization records are a standard information artifact (national immunization information systems, FHIR Immunization resource), and serology analytes have LOINC codes, for example hepatitis B surface antibody; protection thresholds are stated per antigen in immunization guidance [S5, high] [S3, moderate].

## 8. Physiological exemplar
Hepatitis B vaccination gives the quantitative instance: an anti-HBs concentration of 10 mIU/mL or more after a complete series marks a responder, and protection persists even after the titre falls below that level, because memory is recalled on exposure; routine boosting is therefore not recommended in immunocompetent responders [S5, high]. Tetanus gives the opposite shape: antibody wanes and boosters are given every ten years, with wound management keyed to the interval since the last dose [S3, high]. Influenza gives the drift case: memory is intact and protection falls because the pattern moved [S6, high].

## 9. Failure and pathophysiology
Memory fails by not forming (primary B-cell deficiency, B-cell depletion at the time of exposure, infancy before T-dependent responses mature), by waning below recall capability, by being evaded (BCSO:0756), and by being erased (haematopoietic stem cell transplantation, after which the recipient is revaccinated from scratch) [S1, high] [S3, high]. The reasoning error is reading a low titre as "not protected" where memory recall is known to suffice, and the mirror error of reading a past vaccination record as current protection where antibody is the effector that must be present at exposure, as for tetanus [S5, high] [S3, high].

## 10. Observables and measurement
Specific antibody concentration (mIU/mL or IU/mL by standardized assay), avidity index, memory B-cell and antigen-specific T-cell frequency (percent), and the documented immunization record [S5, high] [S3, moderate]. Thresholds are antigen-specific and assay-specific, and a correlate of protection exists for only some antigens, so a "titre" is interpretable only against a declared reference (A45, A28) [S3, high].

## 11. Temporal behaviour
Formation over one to several weeks after exposure, with persistence from months to decades: measles antibody and protection are effectively lifelong after two doses, tetanus and diphtheria need decadal boosters, pertussis immunity wanes within about 5 to 10 years, and trained innate immunity lasts months rather than years [S3, high] [S2, moderate]. Recall is fast: a secondary response peaks in days rather than one to two weeks.

## 12. Clinical reasoning use
Question: has this system met this threat before, and does what it retained still help? It decides whether to vaccinate, boost, or check serology; it explains reinfection with a drifted strain without implying failure; and in the trauma and transfusion setting it is why the immunization history is part of wound management rather than an administrative detail [S3, high].

## 13. Intervention and pharmacological evidence
Vaccination is the deliberate induction of defense memory, and two doses of measles-containing vaccine give about 97 percent effectiveness [Evidence: observational] [S3, high]. Tetanus-containing boosters every ten years, with an additional dose for tetanus-prone wounds if more than five years have elapsed, is guideline practice [Evidence: guideline] [S3, high]. Where memory cannot be relied on, passive immunoglobulin substitutes for it immediately but without retention, as in tetanus immune globulin for a high-risk wound in an unvaccinated patient [Evidence: guideline] [S3, high]. BCG and beta-glucan induce trained innate immunity with nonspecific effects that remain under study [Evidence: mechanistic] [S2, moderate].

## 14. Non-biological realization
Persisted threat intelligence: signatures, indicators of compromise and tuned detection rules retained from a previous incident and reused when the pattern recurs, which shortens the response from investigation to immediate block [authoring judgment] [S7, high]. Mapping kind: functional; TM0. The counterpart carries acquisition, retention and faster recall honestly, including the staleness problem that matches antigenic drift; it does not carry the resource cost of maintaining live memory populations, since a stored signature is nearly free.

## 15. Mathematical representation
Memory as a two-part state (quantity Q of effector-ready antibody or cells, and recall capacity M): Q(t) = Q_0·exp(−t/tau_Q) with tau_Q the waning time constant, while M decays far more slowly. Protection on re-exposure is P = g(Q, M·m), with m the match to the current pattern: protection fails either because Q and M waned (time) or because m fell (drift), and the two are separately testable. Secondary response latency t_2 is much less than primary t_1, which is the operational signature.

## 16. Parameters and ranges
- anti-HBs concentration defining a vaccine responder | Ab_HBs_protect | 10 or above | mIU/mL | [S5, high]
- tetanus booster interval in routine adult immunization | t_boost_tetanus | 10 | years | [S3, high]
- measles vaccine effectiveness after two doses | VE_measles2 | about 0.97 | fraction | [S3, high]
- duration of pertussis vaccine-derived protection | t_persist_pertussis | about 5 to 10 | years | [S3, moderate]
- duration of trained innate immunity | t_persist_trained | months | months | [S2, moderate]

## 17. Computational realization
A `DefenseMemory` disposition record `{pattern, substrate, magnitude, unit, assay, persistence_horizon, acquisition_route, time}`. RT05 refuses a protection claim from a titre with no declared threshold and assay (A28, A45), and refuses "no memory" from a titre below threshold where recall is the operative mechanism; RT06 keeps the immunization record as provenance; RT11 raises a reassessment when the declared persistence horizon has elapsed; RT08 schedules boosters against that horizon. [authoring judgment]

## 18. Predicate roles
No predicate names Defense memory in its source basis. It is a reserve-like disposition that P005 ReserveAdequate reads when a profile declares protection against recurrence, and its waning is a declared reason for P017 ReassessmentRequired at the end of the persistence horizon [authoring judgment].

## 19. Executable check
`validate_defense_memory(m)` refuses an instance with no acquisition exposure, refuses a titre with no assay or threshold reference, refuses a protection inference for an antigen with no established correlate of protection, and refuses to treat a retained change that produces a weaker response as memory.

## 20. Falsifier
If re-exposure of a system holding documented memory produced a response no faster, no larger and no more specific than the primary response, with the pattern unchanged, the retained change would not be memory as defined. The observed shortening of response latency on secondary exposure is the standing positive evidence [S1, high].

## 21. Competency questions
- Has this system met this pattern before, and what did it retain?
- Is the retained change still a match for the current pattern?
- Has the declared persistence horizon elapsed?

## 22. Axiom bindings
- A02 State-time binding: memory magnitude is time indexed and wanes.
- A22 Recovery persistence: a persistence horizon is declared rather than assumed indefinite.
- A28 Typed mapping: a titre maps to protection only under a declared correlate, not by analogy.
- A45 Reference contextuality: thresholds name the assay, antigen and population.

## 23. Source register
- S1: Murphy K, Weaver C and Berg L, 2022, Janeway's Immunobiology, 10th edition, W. W. Norton; immunological memory chapter; edition and page to confirm.
- S2: Netea MG et al., 2016, Trained immunity: a program of innate immune memory in health and disease, Science 352(6284):aaf1098.
- S3: Centers for Disease Control and Prevention, 2021, Epidemiology and Prevention of Vaccine-Preventable Diseases (Pink Book), 14th edition; principles of vaccination, measles, pertussis and tetanus chapters; page to confirm.
- S4: Nikolich-Zugich J, 2018, The twilight of immunity: emerging concepts in aging of the immune system, Nature Immunology 19(1):10 to 19.
- S5: Schillie S et al., 2018, Prevention of hepatitis B virus infection in the United States: recommendations of the Advisory Committee on Immunization Practices, MMWR Recommendations and Reports 67(1):1 to 31.
- S6: World Health Organization, Recommendations on the composition of influenza virus vaccines, https://www.who.int/teams/global-influenza-programme/vaccines/who-recommendations; season page to confirm.
- S7: Denning DE, 1987, An intrusion-detection model, IEEE Transactions on Software Engineering SE-13(2):222 to 232.

## 24. Known gaps and limitations
The label collides with Memory trace BCSO:0673 in M23: both are exposure-acquired retained changes, and a graph reader meeting "memory" in M25 and M23 has nothing to disambiguate them; the release should qualify one of them. The definition's "faster, stronger or more specific" excludes tolerance, which is also retained and exposure-acquired, so the defense system's two retained states sit in different places with no relation between them. Release finding: the quantity that matters clinically (whether current protection holds) is Acquired protection BCSO:0781 in another module, and the indicator of link is the only thing joining them; a profile that reads memory alone will overstate protection against a drifted pattern. Wanted link (Tier 3): has member BCSO:0772 Detector repertoire for the repertoire view of memory.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
