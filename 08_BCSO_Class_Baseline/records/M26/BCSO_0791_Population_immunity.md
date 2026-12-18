---
id: BCSO:0791
label: Population immunity
module: M26
parent: BCSO:0280
constraints: A37, A50, A53, A54, A56
predicates: none
links:
  - BCSOR:117 BCSO:0777 | quality of: population immunity inheres in the population as constituted, not in any member
  - BCSOR:111 BCSO:0804 | inhibits: a high enough protected share impedes transmission so that chains of infection die out
  - BCSOR:027 BCSO:0796 | moderated by: the protected share needed depends on the basic reproduction number of the hazard
  - BCSOR:095 BCSO:0277 | member protection is aggregated into the protected share by a declared rule (vaccine efficacy, mixing assumptions)
  - BCSOR:094 BCSO:0276 | the property holds at population scale and is not a property of any member
---
# BCSO:0791 Population immunity

## 1. Identity
ID BCSO:0791, label Population immunity, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0280 Emergent property. Tier 2.
Definition (RC-3.0 additions): "Indirect protection of susceptible members that arises when the share of protected members is high enough to keep the effective reproduction number below one."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An emergent property of a population with transmission among members: no member has it, it depends on the interaction structure. Parent Emergent property fits well. The term herd immunity is used both for the indirect protection and for the threshold; the class follows the first, with the threshold as an attribute [S1, high].

## 3. Scope and distinctions
An instance names the population, the hazard (a transmissible agent), the protected share, the reproduction number and the mixing assumptions. Examples: measles in a population with about 95 percent two-dose vaccine coverage; a network of devices where patched nodes stop a worm from reaching unpatched ones.
- Acquired protection BCSO:0781: a member's own reduced susceptibility. Test: population immunity protects members who lack it.
- Reproduction number BCSO:0796: the number of secondary cases per case. Test: population immunity is the condition that the effective number is below one because of protection.
- Prevalence BCSO:0778: a proportion of members with a condition. Test: the protected share is an input; population immunity is the resulting dynamic property.
- Containment BCSO:0296: actions that stop spread. Test: population immunity works without any action at the time of introduction.
- Not applicable to hazards without person-to-person transmission: tetanus protection gives no indirect protection to others. [authoring judgment]

## 4. Necessary conditions
- A population with transmission of a hazard between members.
- A share of protected members.
- Effective reproduction number below one because of that share. Remove transmission and indirect protection has no meaning.

## 5. Required attributes
- `population_ref`, `hazard_ref`, `R0`, `protected_share`, `vaccine_efficacy` where relevant, `mixing_model` (homogeneous or structured), `subpopulation_coverage[]`, `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0280 Emergent property (RC-3.0 parent).
- quality of (BCSOR:117) BCSO:0777 Population: a city's school-age population.
- inhibits (BCSOR:111) BCSO:0804 Transmission: introduced measles cases produce short chains that die out.
- moderated by (BCSOR:027) BCSO:0796 Reproduction number: higher R0 requires a higher protected share.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: protected share = coverage × efficacy under declared mixing.
- valid at scale (BCSOR:094) BCSO:0276 Scale: population.
- Incoming: Acquired protection BCSO:0781 contributes to it.

## 7. Domain profile bindings
Not warranted: population immunity is a model-based property of a population with no clinical terminology code; it binds through coverage, serosurvey and reproduction number data.

## 8. Physiological exemplar
Measles has a basic reproduction number of about 12 to 18, so the threshold protected share is about 92 to 94 percent under homogeneous mixing [S1, moderate]. Below that, imported cases start outbreaks; above it, unvaccinated infants are protected indirectly. In the trauma exemplar, tetanus has no population immunity: each trauma patient's protection is their own. [authoring judgment]

## 9. Failure and pathophysiology
Population immunity fails when coverage falls below the threshold, when unprotected members cluster (schools, communities with low coverage) so local coverage is far below the average, when protection wanes, or when the agent changes. Reasoning failures: computing the threshold under homogeneous mixing and applying it to clustered populations; equating coverage with protection without efficacy [S1, high] [S2, high].

## 10. Observables and measurement
Vaccine coverage, serosurveys of the protected share, outbreak size distributions after introductions, and estimated effective reproduction number [S1, high].

## 11. Temporal behaviour
Builds as protected members accumulate; erodes as births add susceptibles, protection wanes, or coverage falls, so a population can drift below the threshold without any outbreak until an introduction occurs. [authoring judgment]

## 12. Clinical reasoning use
Question: will an introduced case spread here, and are unprotected members (infants, the immunocompromised) indirectly protected? Ignoring the class misjudges the risk for patients who cannot be vaccinated [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Vaccination programmes set coverage targets from the herd immunity threshold, raised for incomplete vaccine efficacy: critical coverage V_c = (1 − 1/R0) / E [Evidence: mechanistic] [S1, moderate] [S2, high].

## 14. Non-biological realization
Fleet-level defense coverage that stops propagation of a worm or poisoned content across an agent network even to unprotected nodes, when the patched share keeps the propagation multiplier below one. Mapping kind: causal/mechanistic for network propagation models; TM0. [authoring judgment]

## 15. Mathematical representation
In a homogeneous model, R_eff = R0 · s, where s is the susceptible share. Population immunity holds when R_eff < 1, that is when the protected share p > HIT = 1 − 1/R0. With vaccine efficacy E and coverage V, p = V · E, so V_c = (1 − 1/R0) / E. Structured mixing replaces R0 by the dominant eigenvalue of the next-generation matrix [S1, moderate] [S2, high].

## 16. Parameters and ranges
- herd immunity threshold formula | HIT | 1 − 1/R0 | proportion | [S1, moderate]
- measles herd immunity threshold, R0 about 12 to 18 | HIT_measles | about 92 to 94 | percent | [S1, moderate]
- critical vaccination coverage for efficacy E | V_c | (1 − 1/R0) / E | proportion | [S1, moderate]

## 17. Computational realization
A `PopulationImmunity` property computed from protected share, R0 and mixing model. RT07 (reasoning engine) computes R_eff and the threshold; RT11 (monitor) tracks coverage against the threshold per subpopulation; RT05 (semantic validator) refuses asserting population immunity for a non-transmissible hazard. [authoring judgment]

## 18. Predicate roles
No predicate names Population immunity. A threshold computed under homogeneous mixing and applied to a structured population is a transport of a model result and needs P012 MappingEntitled-style boundary conditions declared; evidence for coverage enters P006 EvidenceSufficient [S3, high]. [authoring judgment]

## 19. Executable check
`validate_population_immunity(x)` refuses one for a hazard without member-to-member transmission, refuses one with no R0 or protected share, refuses equating coverage with protected share when efficacy is below one, and refuses an average-coverage claim for a population with declared low-coverage clusters.

## 20. Falsifier
If populations with protected shares well above 1 − 1/R0 still sustained long transmission chains after introductions, under the mixing assumed, the threshold model behind this class would be wrong for that hazard.

## 21. Competency questions
- Is the protected share above the threshold for this hazard in this population?
- Are there subpopulations below the threshold?
- Are members who cannot be protected indirectly protected?

## 22. Axiom bindings
- A37 Multi-scale consistency: population immunity is not a member property.
- A50 Transportability burden: a threshold from one mixing structure is not moved to another without assumptions.
- A53 Scale binding: the claim holds at population scale.
- A54 Aggregation transparency: the rule from member protection to protected share is declared.
- A56 Regime awareness: R_eff = 1 is a threshold between growth and decline regimes.

## 23. Source register
- S1: Fine P, Eames K and Heymann DL, 2011, "Herd immunity": a rough guide, Clinical Infectious Diseases 52(7):911 to 916.
- S2: Anderson RM and May RM, 1991, Infectious Diseases of Humans: Dynamics and Control, Oxford University Press (page to confirm).
- S3: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006, P012.

## 24. Known gaps and limitations
The definition names "protected members" but not the mechanism; non-immune protection (behaviour, isolation) also lowers R_eff, and the class could be read to include it. The label "immunity" suggests immune mechanisms, while the non-biological translation is about any protection. BCSOR:027 moderated by is the closest available relation to Reproduction number; wished relation "threshold defined by". The threshold is a Tipping point BCSO:0285, which no relation lets this record name.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
