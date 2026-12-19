---
id: BCSO:0781
label: Acquired protection
module: M26
parent: BCSO:0779
constraints: A02, A12, A22, A37, A53
predicates: none
links:
  - BCSOR:044 BCSO:0579 | follows: acquired protection follows a prior exposure to the hazard or to a controlled form of it
  - BCSOR:044 BCSO:0794 | follows: protective priming (immunization) is the deliberate route to acquired protection
  - BCSOR:026 BCSO:0757 | in immune protection the reduced susceptibility is mediated by retained defense memory
  - BCSOR:098 BCSO:0288 | acquired protection is always specific to a named hazard
  - BCSOR:070 BCSO:0222 | acquired protection has a declared persistence and may wane
  - BCSOR:102 BCSO:0191 | indicated by: a correlate of protection, such as antibody concentration above a threshold, indicates protection
  - BCSOR:025 BCSO:0791 | individual protection contributes to population immunity when the protected share is high enough
---
# BCSO:0781 Acquired protection

## 1. Identity
ID BCSO:0781, label Acquired protection, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0779 Susceptibility. Tier 2.
Definition (RC-3.0 additions): "A reduced susceptibility to a specific hazard acquired through prior exposure or protective priming, with a declared persistence."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A disposition: a susceptibility of reduced degree, acquired rather than innate, specific to one hazard, with a time course. Parent Susceptibility fits if susceptibility is read as a graded disposition (low susceptibility is still a susceptibility); field 24. The central biological case is immunity after infection or vaccination [S1, high]; non-immune cases include ischaemic preconditioning. [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the hazard, the route of acquisition (prior exposure or priming), the degree of reduction, the evidence (correlate or history) and the persistence. Examples: tetanus protection after a primary series and boosters; lifelong measles protection after infection; a learned malware signature.
- Susceptibility BCSO:0779 (parent): the disposition in general. Test: acquired protection requires prior exposure or priming and a reduction relative to the unexposed state.
- Defense memory BCSO:0757: the retained change in the defense system. Test: memory is the mechanism; acquired protection is the resulting reduced susceptibility. Memory can exist with incomplete protection (antigenic drift).
- Tolerance BCSO:0076 and Robustness BCSO:0044: general capacities to absorb perturbation. Test: acquired protection is hazard-specific and acquired.
- Preconditioning BCSO:0336: the process by which a sub-damaging stressor increases resistance. Test: preconditioning is the process; acquired protection is the disposition it leaves.
- Population immunity BCSO:0791: an emergent population property. Test: it protects unprotected members indirectly; acquired protection is a member's own disposition.

## 4. Necessary conditions
- A named hazard.
- Prior exposure to the hazard or to a controlled form of it.
- Reduced susceptibility relative to an unexposed reference.
- A declared persistence (duration or waning model). Remove the persistence and the claim cannot be used at a later time.

## 5. Required attributes
- `system_ref`, `hazard_ref`, `acquisition` (natural exposure or priming, with dates), `degree` (relative reduction or correlate level), `correlate_ref` and value, `persistence` (expected duration or waning rate), `last_boost`, `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0779 Susceptibility (RC-3.0 parent).
- follows (BCSOR:044) BCSO:0579 Exposure: measles infection in childhood.
- follows (BCSOR:044) BCSO:0794 Protective priming: tetanus toxoid immunization.
- mediated by (BCSOR:026) BCSO:0757 Defense memory: memory B and T cells, circulating antitoxin.
- has hazard (BCSOR:098) BCSO:0288 Hazard: tetanus toxin from Clostridium tetani in a wound.
- persists for (BCSOR:070) BCSO:0222 Duration: tetanus antitoxin protection wanes and is maintained by boosters.
- indicated by (BCSOR:102) BCSO:0191 Biomarker: antitoxin or neutralizing antibody concentration.
- contributes to (BCSOR:025) BCSO:0791 Population immunity: for transmissible hazards only.

## 7. Domain profile bindings
Not warranted: acquired protection is recorded through immunization history and serology codes for each specific pathogen, and no single terminology code expresses the hazard-general class.

## 8. Physiological exemplar
A patient arrives in haemorrhagic shock with a contaminated open fracture. Tetanus protection is acquired protection with a declared persistence: if the patient has had three or more doses of tetanus toxoid and the last was within five years, no booster is needed for a tetanus-prone wound; with fewer than three doses or unknown history, tetanus toxoid and tetanus immune globulin are given [S2, high]. The protection correlate is serum antitoxin, with about 0.01 to 0.1 IU/mL commonly cited as protective depending on assay [S3, moderate].

## 9. Failure and pathophysiology
Protection fails by waning (acellular pertussis vaccine protection falls year by year after the last dose [S4, moderate]), by hazard change (antigenic drift in influenza), by primary non-response, and by acquired immunodeficiency. Reasoning failures: treating protection as permanent; inferring protection from a vaccination record without considering time since last dose; and assuming protection against one variant covers another [S1, high]. [authoring judgment]

## 10. Observables and measurement
Immunization history with dates; serological correlates of protection (antitoxin, neutralizing antibody concentration in IU/mL or mIU/mL) where established [S3, moderate]; history of documented infection. Many protections have no established correlate. [authoring judgment]

## 11. Temporal behaviour
Onset days to weeks after exposure or priming; persistence from months (some vaccine-induced protections) to lifelong (measles after infection); waning is often roughly exponential in antibody level, and boosting restores it [S1, high] [S4, moderate].

## 12. Clinical reasoning use
Question: is this system protected against this hazard now, given when protection was acquired? Ignoring persistence leaves a trauma patient unprotected against tetanus because a childhood series was taken as permanent [S2, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Tetanus prophylaxis in wound management: toxoid booster for tetanus-prone wounds if five or more years since the last dose; tetanus immune globulin added for fewer than three prior doses or unknown history [Evidence: guideline] [S2, high]. Waning of acellular pertussis protection after the fifth dose was shown in a case-control study [Evidence: observational] [S4, moderate].

## 14. Non-biological realization
A learned defense or signature memory that makes an agent robust to a previously seen attack class, for example an intrusion-detection signature or adversarially trained robustness to a perturbation family; it wanes as attackers vary the attack (drift). Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Prot(s, h, t) = 1 − Sus(s, h, t) / Sus_0(s, h), where Sus_0 is the unexposed reference. With acquisition at t_0 and exponential waning: Prot(t) = Prot_0 · exp(−λ (t − t_0)), half-life ln 2 / λ; boosting at t_b resets Prot(t_b) to a declared level. A correlate c(t) with threshold c* gives a binary indicator Prot_ind(t) = [c(t) ≥ c*] [S3, moderate].

## 16. Parameters and ranges
- time since last tetanus toxoid dose above which a booster is given for a tetanus-prone wound | T_boost_TT_dirty | 5 | years | [S2, high]
- time since last tetanus toxoid dose above which a booster is given for a clean minor wound | T_boost_TT_clean | 10 | years | [S2, high]
- tetanus antitoxin protective concentration, assay-dependent | c_TT | about 0.01 to 0.1 | IU/mL | [S3, moderate]
- measles neutralizing antibody protective concentration | c_measles | about 120 | mIU/mL | [S3, moderate]
- waning protection model | Prot_t | Prot_0 · exp(−λ (t − t_0)) | proportion | [authoring judgment]

## 17. Computational realization
An `AcquiredProtection` disposition with hazard, acquisition date, persistence model and correlate. RT11 (monitor) recomputes protection over time and raises a due-booster obligation; RT09 (assurance kernel) treats expired protection as UNKNOWN or absent, not as present; RT05 (semantic validator) refuses a protection with no persistence. [authoring judgment]

## 18. Predicate roles
No predicate names Acquired protection. When protection status for a high-consequence hazard is UNKNOWN (unknown immunization history), P016 SafeAbstentionRequired does not apply to giving prophylaxis, but it does block treating the patient as protected; the profile decides by P007 ActionAdmissible [S5, high]. [authoring judgment]

## 19. Executable check
`validate_acquired_protection(p)` refuses one with no named hazard, refuses one with no acquisition date or no persistence model, refuses reading it as present after its declared persistence has elapsed without a new correlate, and refuses transferring protection against one hazard variant to another without a declared cross-protection rule.

## 20. Falsifier
If people recorded as protected against a hazard within the declared persistence developed the dysfunction on exposure as often as unprotected people, the protection as recorded would not be real.

## 21. Competency questions
- Is this patient protected against tetanus now, given doses and time since the last?
- Does a correlate of protection exist for this hazard, and what is its value?
- When will protection wane below the threshold?

## 22. Axiom bindings
- A02 State-time binding: protection is indexed to time since acquisition.
- A12 Uncertainty explicitness: unknown protection status is UNKNOWN, not protected.
- A22 Recovery persistence: like recovery, protection carries a declared persistence horizon.
- A37 Multi-scale consistency: member protection and population immunity are not interchanged.
- A53 Scale binding: the claim is made at individual scale.

## 23. Source register
- S1: Murphy K and Weaver C, 2022, Janeway's Immunobiology, 10th edition, W. W. Norton; chapter on immunological memory and vaccination (edition and page to confirm).
- S2: Liang JL et al., 2018, Prevention of pertussis, tetanus, and diphtheria with vaccines in the United States: recommendations of the Advisory Committee on Immunization Practices (ACIP), MMWR Recommendations and Reports 67(2):1 to 44; tetanus prophylaxis in wound management.
- S3: Plotkin SA, 2010, Correlates of protection induced by vaccination, Clinical and Vaccine Immunology 17(7):1055 to 1065.
- S4: Klein NP et al., 2012, Waning protection after fifth dose of acellular pertussis vaccine in children, New England Journal of Medicine 367(11):1012 to 1019.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P016.

## 24. Known gaps and limitations
Release finding: a "reduced susceptibility" as a subclass of Susceptibility works only if susceptibility is a graded disposition; otherwise the subclass reads as a kind of vulnerability. A sibling under Disposition, or a quality "protection level", would avoid the oddity. BCSOR:098 has hazard is declared for systems, interventions and processes and is stretched to a disposition, as in the Susceptibility record. BCSOR:044 follows is temporal only; wished relation "acquired through / induced" (disposition to the process that produced it), which would also serve Preconditioning BCSO:0336. Tetanus is not transmitted person to person, so the link to Population immunity applies only to transmissible hazards; the class does not mark transmissibility. Plotkin's tetanus correlate value depends on assay; confirm the figure against the paper's table.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
