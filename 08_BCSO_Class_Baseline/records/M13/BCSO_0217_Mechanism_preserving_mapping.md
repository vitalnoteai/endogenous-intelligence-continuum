---
id: BCSO:0217
label: Mechanism-preserving mapping
module: M13
parent: Translation mapping
constraints: A14, A28, A29, A50, A59
predicates: P012
links:
  - BCSOR:065 BCSO:0206 | has mapping type: the declared type is causal/mechanistic
  - BCSOR:064 BCSO:0116 | maps to: the source mechanism is mapped onto a target-domain mechanism with comparable causal organization
  - BCSOR:066 BCSO:0213 | has boundary condition: preservation is claimed only within declared boundary conditions
  - BCSOR:087 BCSO:0209 | transported to: the target profile to which the mechanistic claim is proposed to transport
  - BCSOR:086 BCSO:0264 | depends on assumption: the transport assumptions that license carrying the mechanism across
  - BCSOR:059 BCSO:0211 | governed by: target-domain validation obligations that must be met before TM4 use
  - BCSOR:067 BCSO:0212 | has counterexample: cases where the target's intervention response departed from the source mechanism
  - BCSOR:100 BCSO:0300 | supported by safety case: the evidence-backed safety argument a TM4 use of the mapping requires
---
# BCSO:0217 Mechanism-preserving mapping

## 1. Identity
ID BCSO:0217, label Mechanism-preserving mapping, module M13 Translation, RC-3.0 parent Translation mapping.
RC-3.0 definition: "A translation mapping asserting that a sufficiently similar causal organization exists in the target domain such that specified mechanism or intervention-response relations are preserved within declared boundary conditions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: the strongest kind of translation mapping, a causal claim about the target domain. Parent Translation mapping BCSO:0205 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the source mechanism, the target mechanism, the specific intervention-response relations claimed to be preserved, the boundary conditions and the transport assumptions. "In a lumped-parameter circulation model with a baroreflex loop, restoring circulating volume raises mean arterial pressure through venous return, preload and stroke volume, as in the patient, for small to moderate losses before the phase II switch" is one candidate.
- Translation mapping of control type: claims comparable regulation and disturbance response (TM3 at best). A mechanism-preserving mapping also claims the same causal route, so that interventions on intermediate variables have the same effect. Test: does the mapping predict the effect of intervening on a mediator, not just the input-output behaviour?
- Analogy BCSO:0216: claims no entailment; this class claims the most.
- Causal transport test BCSO:0265: a test that can support or refute the transport; the mapping is the claim tested.
- Mechanism BCSO:0116: the mechanism itself; the mapping asserts correspondence between two of them.

## 4. Necessary conditions
- A source mechanism with explicit causal organization (entities, activities, order).
- A target mechanism asserted to have sufficiently similar organization.
- Named intervention-response relations claimed preserved.
- Declared boundary conditions and transport assumptions (A50).
- Target-domain evidence for reliance above TM3 (A29). Without it the claim may be recorded but not used at TM4.

## 5. Required attributes
All attributes of BCSO:0205, plus `preserved_relations[]` (intervention, mediator chain, expected response, sign and magnitude band), `causal_model_ref` (A14), `transport_assumptions[]`, `target_evidence[]`, `safety_case_ref` when used for higher-consequence decisions, `tm_level` (TM4 or TM5 once earned).

## 6. Connections
- is_a Translation mapping (release parent, BCSO:0205 in M13).
- has mapping type (BCSOR:065) BCSO:0206 Mapping type: causal/mechanistic.
- maps to (BCSOR:064) BCSO:0116 Mechanism: the target mechanism, such as the model's venous return, preload and stroke volume chain.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: losses below about 30 percent, before phase II sympathoinhibition.
- transported to (BCSOR:087) BCSO:0209 Domain profile: the in-silico training or decision-support profile.
- depends on assumption (BCSOR:086) BCSO:0264 Transportability assumption: that the model's mediator chain has the same causal structure as the patient's in the declared range.
- governed by (BCSOR:059) BCSO:0211 Validation obligation: comparison of model responses with human or animal haemorrhage and resuscitation data.
- has counterexample (BCSOR:067) BCSO:0212 Counterexample: a model without phase II will mispredict heart rate and pressure beyond about 30 percent loss.
- supported by safety case (BCSOR:100) BCSO:0300 Safety case: RC-3.0 widened this relation's domain to include a translation mapping, so the safety case a TM4 use requires is now a link from the mapping rather than prose in field 5 [S7, high].

## 7. Domain profile bindings
Not warranted: no external terminology codes a mechanism-preserving mapping; SKOS and FHIR relationship types do not express causal claims.

## 8. Physiological exemplar
Source mechanism: haemorrhage reduces venous return and preload, lowering stroke volume (Frank-Starling) and pressure; the baroreflex raises heart rate and vascular resistance; volume restoration reverses the first step [S2, high]. Biphasic responses to hypovolaemia, sympathoexcitation then sympathoinhibition near 30 percent loss, are reported across conscious mammalian species [S3, moderate], which is itself a mechanism preserved across species, and a model claiming to preserve the mechanism must reproduce both phases or declare the second as outside its boundary.

## 9. Failure and pathophysiology
The failure is claiming mechanism from behaviour: a target that matches input-output curves but reaches them by a different causal route will respond differently to interventions on intermediate variables [S4, moderate]. Suppressing post-infarction ventricular ectopy was expected, from mechanism, to reduce arrhythmic death and instead increased mortality, showing how a plausible mechanistic chain can fail to transport even within one species [S5, high].

## 10. Observables and measurement
The observables are the preserved intervention-response relations themselves: paired source and target responses to the same intervention (for example MAP and stroke volume change after a volume bolus) compared within declared tolerance [S1, high]. [authoring judgment]

## 11. Temporal behaviour
Claimed for a declared horizon; a mechanism preserved over minutes (reflex) need not be preserved over hours (renal, hormonal). Re-validation is due when source or target changes. [authoring judgment]

## 12. Clinical reasoning use
The question it answers: "Can I predict how the target will respond to an intervention by reasoning from the source mechanism?" Ignoring the burden of this class leads to trusting a simulator or a cross-species model for treatment choices it was never shown to reproduce. [authoring judgment]

## 13. Intervention and pharmacological evidence
Restoring circulating volume in haemorrhage raises preload and pressure, a mechanism a preserving mapping must reproduce [Evidence: mechanistic] [S2, high]. Surrogate-targeted antiarrhythmic therapy that reduced ectopy but raised mortality is a warning that mechanistic plausibility does not establish preserved intervention response [Evidence: RCT] [S5, high].

## 14. Non-biological realization
A lumped-parameter cardiovascular model with carotid baroregulation (for example the Ursino model) is a candidate target for a mechanism-preserving mapping within its validated range [S6, low]. Mapping kind: causal/mechanistic; TM level not above TM3 until target-domain intervention-response validation and governance are recorded. No non-biological engineered system (grid, data centre) is known to the author for which TM4 would be justified. [authoring judgment]

## 15. Mathematical representation
Source structural causal model M_s with variables V_s and target model M_t with V_t, and a correspondence g: V_s ⇀ V_t. The mapping asserts, for each declared intervention do(X = x) and response Y within boundary conditions B: P_t(g(Y) | do(g(X) = g(x))) ≈ P_s(Y | do(X = x)) within tolerance ε, under transport assumptions T. Transportability conditions for such claims are given by selection diagrams [S4, moderate].

## 16. Parameters and ranges
- minimum TM level for higher-consequence candidacy | τ_min | TM4 | ordinal level | [S1, high]
- blood loss beyond which a single-phase model fails to preserve the response | L_phaseII | about 30 | percent of blood volume | [S3, moderate]

## 17. Computational realization
A `TranslationMapping` with type causal/mechanistic and a mandatory causal-model reference. RT05 (semantic validator) refuses it without boundary conditions, transport assumptions and named preserved relations. RT09 (assurance kernel) refuses TM4 use without target evidence, a safety case, authority and monitoring (TM4 ceiling). RT11 (monitor) compares observed target responses with the preserved relations and raises a counterexample when they diverge. [authoring judgment]

## 18. Predicate roles
- P012 MappingEntitled(mapping, use, Profile): this class is the `mapping` argument, and RC-3.0 names it in P012's source basis in its own right rather than only through its parent [S7, high]. What the class contributes beyond a plain translation mapping is the causal burden P012 then has to weigh: the named preserved intervention-response relations, the transport assumptions, the target-domain evidence and the safety case, without which the TM4 ceiling is not reached and entitlement for a higher-consequence use is FALSE or UNKNOWN [S7, high].
As a subclass of Translation mapping it is also compiled under P015 NoSilentSemanticLoss. P018 MechanismMatched applies when an intervention in the target is justified by the preserved mechanism, and proxy improvement alone is insufficient; P018 reads the intervention and the mechanism hypothesis, not the mapping, so this class is an input to it rather than an argument of it [S1, high].

## 19. Executable check
`check_mechanism_mapping(m)` refuses a mechanism-preserving claim with no causal model, no transport assumptions or no named preserved intervention-response relation; refuses TM4 use without target-domain evidence and a safety case; and refuses to accept matching input-output behaviour as evidence of preserved mechanism.

## 20. Falsifier
If an intervention on a declared mediator in the target, inside the boundary conditions, produced a response outside the declared tolerance of the source response, the mechanism-preservation claim would be refuted for that relation.

## 21. Competency questions
- Which intervention-response relations does this mapping claim to preserve, and within which conditions?
- What target-domain evidence supports the claim, and under what transport assumptions?
- Which counterexamples are recorded?

## 22. Axiom bindings
- A14 Causal-claim burden: the mapping names the causal model and assumptions under which it holds.
- A28 Typed mapping: the type is causal/mechanistic and is not reached from analogy without evidence.
- A29 Target-domain validation: the translated mechanism is validated in the target before high-consequence reliance.
- A50 Transportability burden: transport assumptions are declared; structural similarity alone does not establish transport.
- A59 Maturity-gated use: permitted consequence is bounded by TM level, target evidence, governance and counterexamples.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, Mapping_kinds_v3.0.csv, TM_levels_v3.0.csv, A_constraints_v3.0.csv and UBSRL_predicates_v3.0.csv (P012, P015, P018).
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia, ISBN 978-0-323-59712-8; chapter 20, Cardiac Output, Venous Return, and Their Regulation, and chapter 24, Circulatory Shock and Its Treatment (page not verified); verified 2026-12-18.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: Pearl J and Bareinboim E, 2014, External validity: from do-calculus to transportability across populations, Statistical Science 29(4):579 to 595.
- S5: Echt DS et al., 1991, Mortality and morbidity in patients receiving encainide, flecainide, or placebo: the Cardiac Arrhythmia Suppression Trial, New England Journal of Medicine 324(12):781 to 788.
- S6: Ursino M, 1998, Interaction between carotid baroregulation and the pulsating heart: a mathematical model, American Journal of Physiology, Heart and Circulatory Physiology 275(5), H1733 to H1747 (DOI not verified); verified 2026-12-18.
- S7: BCSO-UBSRL RC-3.0 release, UBSRL_predicates_v3.0.csv (P012 source basis) and BCSOR_relations_v3.0.csv (BCSOR:100 domain and range).

## 24. Known gaps and limitations
RC-3.0 C012 added BCSO:0217 to P012's source basis, so the predicate that most needs to police this class now requires this record to bind it; P018 MechanismMatched still does not name it. RC-3.0 C113 widened BCSOR:100 "supported by safety case" to include a translation mapping in its domain, so the TM4 safety-case requirement is now carried as a link and is no longer held in prose alone. Translation mapping's source may now be bioclinical or domain-neutral (C040), but the most defensible instances of this class (cross-species, in-silico) keep a biological target, which still strains the M13 framing of "target domain".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
