---
id: BCSO:0209
label: Domain profile
module: M13
parent: Information content entity
constraints: A34, A43, A45, A35
predicates: none
links:
  - BCSOR:001 BCSO:0210 | has part: a profile's bindings contain the domain realizations it declares
  - BCSOR:059 BCSO:0179 | governed by: the policies a profile binds are set and owned by policy authority
  - BCSOR:018 BCSO:0213 | constrained by: a profile is valid only under its declared boundary conditions
  - BCSOR:031 BCSO:0109 | has provenance: a profile is a versioned artifact with an author, sources and change history
---
# BCSO:0209 Domain profile

## 1. Identity
ID BCSO:0209, label Domain profile, module M13 Translation, frozen parent Information content entity.
Frozen definition: "Target-domain specification binding BCSO classes to local variables, units, thresholds, models, policies, and observable events."
Development record. RC-2.2 frozen definition controls.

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
- is_a Information content entity (frozen parent, upper level).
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
A versioned `DomainProfile` document resolved by RT03 (ontology and profile resolver). RT04 (type and unit checker) enforces bound units and value domains. RT05 (semantic validator) refuses use of a class with no binding. RT09 (assurance kernel) evaluates profile-relative predicates (P001 to P012 all take `Profile`), and RT12 replays decisions against the profile version in force. [authoring judgment]

## 18. Predicate roles
No frozen predicate names Domain profile in its source basis, but it is the `Profile` argument of P001 Viable, P002 Compensated, P003, P004, P005, P006, P008, P009, P010, P011, P012, P016, P017 and P018: every profile-relative predicate is evaluated against one [S1, high].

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
- S1: BCSO-UBSRL RC-2.2 frozen release, A_constraints_v2.2.csv (A34, A35, A43, A45) and UBSRL_predicates_v2.2.csv.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; chapter 3, Shock, Table 3.1 (page not verified); verified 2026-12-18.
- S3: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S4: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23:98.
- S5: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).

## 24. Known gaps and limitations
Frozen-core finding: Domain profile is the argument of most frozen predicates but is named in no predicate's source basis, so nothing forces a profile record to state its predicate roles. The frozen relations have no "binds" relation from a profile to a class; the profile-to-realization link uses "has part" (BCSOR:001), which is mereological. The lactate conversion factor (molar mass about 90 g/mol) is marked authoring judgment pending a cited source.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
