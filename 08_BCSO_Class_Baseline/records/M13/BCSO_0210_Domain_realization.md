---
id: BCSO:0210
label: Domain realization
module: M13
parent: Entity or process
constraints: A29, A03
predicates: none
links:
  - BCSOR:068 BCSO:0209 | valid in domain profile: a realization is asserted within one profile
  - BCSOR:031 BCSO:0218 | has provenance: who asserted that this target thing instantiates the class, and on what evidence
  - BCSOR:066 BCSO:0213 | has boundary condition: the realization holds only under declared conditions
---
# BCSO:0210 Domain realization

## 1. Identity
ID BCSO:0210, label Domain realization, module M13 Translation, RC-3.0 parent Entity or process.
RC-3.0 definition: "Target-domain entity, variable, process, relation, or rule asserted to instantiate a BCSO concept."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
Mixed: the realizer can be a material entity (a generator), a variable (grid frequency), a process (load shedding), a relation or a rule. What unites instances is the asserted instantiation, which is an information claim. The release parent "Entity or process" covers the realizer but not variables, relations or rules, which the definition also admits. [authoring judgment]

## 3. Scope and distinctions
An instance is one target-domain thing plus the assertion that it instantiates a named BCSO class. "Grid frequency, in Hz, realizes Regulated variable BCSO:0027 in the grid profile" is one; "mean arterial pressure from an arterial line, in mmHg, realizes Regulated variable in the ED haemorrhage profile" is another.
- Translation mapping BCSO:0205: relates a bioclinical source construct to a target. A domain realization relates a target thing to a BCSO class directly; it is what a mapping maps to.
- Domain profile BCSO:0209: the specification that collects realizations; a realization is one of its parts.
- Measurement record BCSO:0097: a value of a realized variable at a time. The realization is the variable, not its readings (A03).
- Feature of interest BCSO:0238: the thing an observation is about; a realization may be a feature of interest, but the class adds the instantiation claim.

## 4. Necessary conditions
- A named target-domain thing.
- A named BCSO class it is asserted to instantiate.
- A profile in which the assertion is made.
- Remove the instantiation claim and what remains is just a domain object.

## 5. Required attributes
- `realizer` (identifier and kind: entity, variable, process, relation, rule), `bcso_class`, `profile_ref`, `unit` and value domain where the realizer is a variable, `boundary_conditions[]`, `validation_state`, `provenance_ref`, `asserted_at` (A02).

## 6. Connections
- is_a Entity or process (release parent, upper level).
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: the ED haemorrhage profile, or the grid profile.
- has provenance (BCSOR:031) BCSO:0218 Translation provenance: mapper, evidence, version of the assertion.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: an arterial-line MAP realizes the regulated variable only while the line is calibrated and the waveform is not damped.
- Incoming: Translation mapping BCSO:0205 maps to it (BCSOR:064); Domain profile BCSO:0209 has it as a part.

## 7. Domain profile bindings
Not warranted: a domain realization is the binding target itself, and it takes whatever local code its own profile assigns.

## 8. Physiological exemplar
In the ED haemorrhage profile, mean arterial pressure realizes Regulated variable BCSO:0027; the carotid sinus and aortic arch baroreceptors realize Sensor BCSO:0029; the sympathetic outflow to heart and arterioles realizes Effector BCSO:0032 [S2, high]. Arterial-line MAP is the observed value of the realized variable, not the variable itself; an underdamped transducer system overestimates systolic and underestimates diastolic pressure, and an overdamped one does the reverse [S3, moderate].

## 9. Failure and pathophysiology
Realizations fail when the target thing does not have the properties the class requires: for example, declaring CPU utilization a Regulated variable in a system with no controller acting on it (the class requires a target and regulation, A04). A second failure is binding the measurement in place of the state (A03): treating a heart-rate reading as "control effort" rather than one noisy observable of it, which the hemorrhage test showed fails in phase II [S4, moderate].

## 10. Observables and measurement
Not warranted: the realization is a binding assertion, and any measured values belong to the realized variable, not to this class.

## 11. Temporal behaviour
Not warranted: a realization holds per profile version, and its time behaviour is that of the realized variable.

## 12. Clinical reasoning use
The question it answers: "Which concrete thing in this setting plays this role?" Ignoring it lets a team reason about "the regulated variable" or "reserve" without agreeing which signal stands for it, so two people discuss different quantities. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a domain realization is an asserted binding, and interventions act on the realizer, not on the assertion.

## 14. Non-biological realization
Grid frequency (nominal 50 or 60 Hz) realizing Regulated variable, spinning reserve realizing Reserve capacity, and under-frequency load shedding realizing a protective control action, in a grid profile [S5, moderate]. Mapping kind: control; TM ceiling TM0 until target-domain behaviour is tested against the BCSO class semantics. [authoring judgment]

## 15. Mathematical representation
r = ⟨x, C, P, B, v⟩ asserting inst(x, C) within profile P under boundary conditions B, version v. The assertion is admissible only if x has every attribute the class C requires (for a regulated variable: a target T and a controller K acting on x). [authoring judgment]

## 16. Parameters and ranges
- nominal grid frequency | f_0 | 50 or 60 | Hz | [S5, high]

## 17. Computational realization
A `DomainRealization` entry inside a `DomainProfile`, resolved by RT03 (ontology and profile resolver). RT04 (type and unit checker) enforces the declared unit. RT05 (semantic validator) refuses a realization whose realizer lacks an attribute the class requires and keeps the realized variable separate from its measurement records. [authoring judgment]

## 18. Predicate roles
No release predicate names Domain realization. Every profile-relative predicate evaluates its terms on realized variables (for example P002 Compensated reads FunctionWithinTarget on the realized regulated variable), so realizations are the concrete inputs those predicates consume [S1, high].

## 19. Executable check
`check_realization(r)` refuses a realizer with no unit where the class needs one, refuses a realization of Regulated variable with no declared target or controller, and refuses a measurement record offered as the realizer of a state variable (A03).

## 20. Falsifier
If a declared realization behaved, under the profile's own tests, in ways the BCSO class excludes (for example a "regulated variable" that showed no return toward target after disturbance with its controller active), the realization claim would be false.

## 21. Competency questions
- What in this domain instantiates this BCSO class?
- Under what conditions does that realization hold?
- Is the realizer the variable, or only a measurement of it?

## 22. Axiom bindings
- A29 Target-domain validation: a realization supporting a translated mechanism or intervention is validated in the target domain before high-consequence reliance.
- A03 Observation-state separation: the realized variable is not identical to its observations.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv and A_constraints_v3.0.csv (A03, A04, A29).
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia, ISBN 978-0-323-59712-8; chapter 18, Nervous Regulation of the Circulation and Rapid Control of Arterial Pressure (page not verified); verified 2026-12-18.
- S3: Saugel B, Kouz K, Meidert AS, Schulte-Uentrop L and Romagnoli S, 2020, How to measure blood pressure using an arterial catheter: a systematic 5-step approach, Critical Care 24:172, doi:10.1186/s13054-020-02859-w; verified 2026-12-18.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S5: Kundur P, 1994, Power System Stability and Control, McGraw-Hill, New York, ISBN 978-0-07-035958-1; chapter Control of Active Power and Reactive Power for frequency control; load-shedding chapter and pages not verified; verified 2026-12-18.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the parent "Entity or process" does not cover variables, relations or rules, which the release definition admits as realizers. The release relation set has no "instantiates" or "realizes class" relation, so the core link of a realization to its BCSO class lives only in attributes and cannot appear in the graph.
S3 corrected 2026-12-18: Saugel et al. 2020 describe the systolic and diastolic errors of under- and overdamping but say nothing about mean arterial pressure; the claim that MAP is less affected was removed.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
