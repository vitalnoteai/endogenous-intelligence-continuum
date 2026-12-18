---
id: BCSO:0209
label: Domain profile
module: M13
parent: Information content entity
constraints: A34, A43, A45, A35
predicates: P001, P002, P003, P004, P005, P006, P008, P009, P010, P011, P012, P016, P017, P018
links:
  - BCSOR:001 BCSO:0210 | has part: a profile's bindings contain the domain realizations it declares
  - BCSOR:059 BCSO:0179 | governed by: the policies a profile binds are set and owned by policy authority
  - BCSOR:018 BCSO:0213 | constrained by: a profile is valid only under its declared boundary conditions
  - BCSOR:031 BCSO:0109 | has provenance: a profile is a versioned artifact with an author, sources and change history
---
# BCSO:0209 Domain profile

## 1. Identity
ID BCSO:0209, label Domain profile, module M13 Translation, RC-3.0 parent Information content entity.
RC-3.0 definition: "Target-domain specification binding BCSO classes to local variables, units, thresholds, models, policies, and observable events."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a specification document that makes BCSO classes computable in one domain. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one versioned specification for one target domain, for example an emergency department adult trauma haemorrhage profile, or a data-centre capacity profile. It binds classes (Regulated variable BCSO:0027, Reserve capacity BCSO:0050, Compensation BCSO:0065) to local variables (MAP from an arterial line, shock index, lactate), units, thresholds, models and policies.
- Domain realization BCSO:0210: one bound target thing. The profile is the whole binding set.
- Translation mapping BCSO:0205: a claim of correspondence. A profile uses mappings and records which are valid in it.
- Mapping scope BCSO:0207: the region one claim is meant to hold over. A profile is the operating specification of a domain, often wider than any one mapping's scope.
- Policy BCSO:0179: one governing rule. A profile carries policies among other bindings.
- System context BCSO:0011: the context of one system assertion; a profile serves every assertion made in the domain.

## 4. Necessary conditions
- A named target domain.
- Bindings from BCSO classes to local variables with units and value domains, sufficient for deterministic validation (A34).
- A version identifier.
- Remove the bindings and what remains is a description, not a profile.

## 5. Required attributes
- `profile_id`, `version`, `domain`, `bindings[]` (class, local variable, unit, value domain, threshold), `models[]`, `policies[]`, `observable_events[]`, `reference_contexts[]` (A45), `boundary_conditions[]`, `owner`, `valid_from` (A02).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0210 Domain realization: for example "MAP from the arterial line, mmHg, realizes Regulated variable".
- governed by (BCSOR:059) BCSO:0179 Policy: activation thresholds for a massive transfusion protocol are a local policy bound in the profile.
- constrained by (BCSOR:018) BCSO:0213 Boundary condition: an adult trauma profile does not hold for children or pregnancy without its own bindings.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: author, sources, version history.
- Incoming: Translation mapping BCSO:0205 and Domain realization BCSO:0210 are valid in a domain profile (BCSOR:068); Mechanism-preserving mapping BCSO:0217 is transported to one (BCSOR:087); records in M04 already declare "valid in domain profile" BCSO:0209.

## 7. Domain profile bindings
Not warranted: a domain profile is itself where external code bindings live, so it has no separate external code.

## 8. Physiological exemplar
An adult emergency department trauma haemorrhage profile binds: blood loss classes from under 15 percent (class I) to over 40 percent (class IV) [S2, high]; shock index (heart rate divided by systolic pressure, commonly quoted normal about 0.5 to 0.7 [S3, low]) with higher strata associated with transfusion need [S3, moderate]; lactate in mmol/L as a hypoperfusion marker [S2, high]; and, while bleeding is uncontrolled and there is no traumatic brain injury, a permissive systolic target of about 80 to 90 mmHg [S4, moderate]. The profile also states that heart rate alone is not a control-effort channel, because it can fall in phase II decompensation near 30 percent loss [S5, moderate].

## 9. Failure and pathophysiology
Profiles fail by incompleteness (a class used without a binding, so units or thresholds are guessed), by unit error (lactate in mg/dL compared with a threshold in mmol/L, a factor of about 9), by unreferenced thresholds (a "normal" heart rate with no stated population, which A45 forbids), and by use outside their population (an adult threshold applied to a child) [S1, high] [authoring judgment].

## 10. Observables and measurement
Not warranted: a profile is a specification whose content is read and validated, not a measured quantity.

## 11. Temporal behaviour
Versioned and dated. A profile changes when guidelines, local policy or equipment change; the version in force at each decision must be recoverable (A35) [S1, high].

## 12. Clinical reasoning use
The question it answers: "In this department, for this population, what number in what unit means what, and what policy applies?" The error from ignoring it is applying textbook thresholds to a population or method they were not set for, such as a shock index cut-off derived in adult trauma registries applied to children. [authoring judgment]

## 13. Intervention and pharmacological evidence
A profile binds intervention policies such as permissive hypotension before haemorrhage control and early balanced blood-product resuscitation [Evidence: guideline] [S4, moderate]. The profile does not create evidence; it records which guideline it binds, and its version.

## 14. Non-biological realization
A data-centre capacity profile binding Utilization BCSO:0054 to CPU percent, Reserve capacity BCSO:0050 to headroom in cores, and a policy that scaling events must complete within a stated time. Mapping kind: functional for the reserve binding; TM0 until validated. [authoring judgment]

## 15. Mathematical representation
P = ⟨D, v, Bind, M, Π, E, R, B⟩: domain D, version v, a binding function Bind: classes → (variable, unit, value domain, thresholds), models M, policies Π, observable events E, reference contexts R, boundary conditions B. A34 requires Bind to be total over the classes the profile uses and every value domain to be decidable. [authoring judgment]

## 16. Parameters and ranges
- blood volume loss, ATLS class II | L_II | 15 to 30 | percent of blood volume | [S2, high]
- blood volume loss, ATLS class IV | L_IV | above 40 | percent of blood volume | [S2, high]
- commonly quoted normal shock index, adults | SI_norm | about 0.5 to 0.7 | dimensionless | [S3, low]
- permissive systolic target before bleeding control, no brain injury | SBP_perm | about 80 to 90 | mmHg | [S4, moderate]
- lactate conversion factor | k_lac | about 9.0 | mg/dL per mmol/L | [authoring judgment]

## 17. Computational realization
A versioned `DomainProfile` document resolved by RT03 (ontology and profile resolver). RT04 (type and unit checker) enforces bound units and value domains. RT05 (semantic validator) refuses use of a class with no binding. RT09 (assurance kernel) evaluates the profile-relative predicates, every one of which takes `Profile` as an argument, and RT12 replays decisions against the profile version in force. [authoring judgment]

## 18. Predicate roles
Domain profile is the `Profile` argument of every profile-relative UBSRL predicate, and RC-3.0 names it in each of those predicates' source bases [S6, high]. What the class contributes is the same in each case and specific in each case: the bindings that make the predicate's terms decidable in this domain, namely the local variable, unit, value domain, threshold, model, policy or observable event the term is evaluated against. Evaluating any of these predicates without naming a profile version is not a weaker verdict but an undefined one.
- P001 Viable(Z_t, Profile): the profile supplies the viability envelope the state is tested against and the critical-resource floors, the two terms P001 evaluates relative to `Profile` [S6, high].
- P002 Compensated(Z_t, Profile): the profile states the target band for function, which declared dysfunction or resource deficit the compensation offsets, and whether external support counts as compensation at all [S6, high].
- P003 StrainedCompensation(Z_t, Profile): the profile names the channels on which control effort above baseline is assessed, and sets the reserve floor, burden ceiling and adverse sustainability trend [S6, high].
- P004 Decompensated(Z_t-1, Z_t, Profile): the profile defines the viability and the required function whose loss marks the transition, so that insufficient, saturated, exhausted or failed compensation can be told apart from normal variation [S6, high].
- P005 ReserveAdequate(Z_t, H, Profile): the profile defines the accessible reserve function and its required magnitude, topology and accessibility, mobilization time, replenishment and horizon constraints; no universal scalar reserve equation stands in for them [S6, high].
- P006 EvidenceSufficient(E, Use, Profile): the profile supplies the freshness, scope, provenance, integrity, independence and uncertainty policy the evidence must meet for the proposed use [S6, high].
- P008 ObligationsResolved(O_t, Profile): the profile says which triggered obligations are critical, which authority may cancel one, and which deadlines must raise an explicit escalation event when missed [S6, high].
- P009 Recovered(Z_[t:t+H], Profile): the profile declares the persistence horizon and the recovery criteria, the sustainable compensation band, the acceptable burden and the acceptable residual deficit [S6, high].
- P010 ApparentRecovery(Z_t, Profile): the profile declares which manifestation or headline function counts as normalized, so that normalization can be separated from the sustainability, reserve, burden, residual deficit, obligation, safety and robustness criteria that remain unmet [S6, high].
- P011 Recurrence(event, prior_state, H, Profile): the profile sets the recovery or remission criteria the prior period had to meet and the surveillance horizon within which reappearance counts as recurrence [S6, high].
- P012 MappingEntitled(mapping, use, Profile): the profile is the minimum contract against which the mapping kind, TM level, validation vector, boundary conditions, evidence, counterexamples, governance state and consequence class are measured for the proposed use [S6, high].
- P016 SafeAbstentionRequired(Z_t, action, Profile): the profile declares the required evidence, integrity, authority, monitoring and mapping entitlement, and any explicit safe exception, so that abstention or escalation is decidable rather than discretionary [S6, high].
- P017 ReassessmentRequired(response, window, Profile): the profile holds the expected response window and the rules by which nonresponse, adverse or paradoxical response, implementation failure or material new evidence reopens the maintained differential [S6, high].
- P018 MechanismMatched(intervention, hypothesis, Profile): the profile sets the decision threshold (BCSO:0130) and the evidence standard the link between intervention target, rationale and maintained mechanism must satisfy [S6, high].
P007 ActionAdmissible, P013 ReplayValid, P014 VersionClosed and P015 NoSilentSemanticLoss take no `Profile` argument, so this class is not bound to them [S6, high].

## 19. Executable check
`validate_profile(P)` refuses a profile in which a used class has no binding, refuses a threshold without a unit or reference population, refuses mismatched units without an explicit validated conversion (A43), and refuses evaluation against an unversioned profile.

## 20. Falsifier
If two independent implementations given the same profile and inputs produced different validation results, the profile would not meet semantic determinacy (A34) and the record's claim that a profile makes classes computable would be wrong for it.

## 21. Competency questions
- Which local variable, unit and threshold realize this class in this domain?
- Which population and method do the thresholds refer to?
- Which profile version was in force when this decision was made?

## 22. Axiom bindings
- A34 Semantic determinacy: a profile defines units, cardinality, value domains and relation constraints well enough for deterministic validation.
- A43 Unit compatibility: thresholds and comparisons in a profile require compatible units or a validated conversion.
- A45 Reference contextuality: normal bands and thresholds in a profile name their population, regime or method.
- A35 Version provenance: the profile version used in a decision stays identifiable.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, A_constraints_v3.0.csv (A34, A35, A43, A45) and UBSRL_predicates_v3.0.csv.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; chapter 3, Shock, Table 3.1 (page not verified); verified 2026-12-18.
- S3: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S4: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23:98.
- S5: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S6: BCSO-UBSRL RC-3.0 release, UBSRL_predicates_v3.0.csv, signatures, definitions and source bases of P001 to P018.

## 24. Known gaps and limitations
RC-3.0 C019 added BCSO:0209 to the source basis of every predicate that takes a `Profile` argument (P001 to P006, P008 to P012, P016 to P018), so a profile record is now obliged to state those roles; P007, P013, P014 and P015 take no `Profile` argument and still do not name it. The release relations have no "binds" relation from a profile to a class; the profile-to-realization link uses "has part" (BCSOR:001), which is mereological. The lactate conversion factor (molar mass about 90 g/mol) is marked authoring judgment pending a cited source.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
