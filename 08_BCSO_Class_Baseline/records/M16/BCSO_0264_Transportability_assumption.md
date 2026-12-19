---
id: BCSO:0264
label: Transportability assumption
module: M16
parent: Information content entity
constraints: A28, A29, A31, A50, A53
predicates: none
links:
  - BCSOR:001 BCSO:0117 | part of: a transportability assumption is part of the causal model that links source and target populations
  - BCSOR:066 BCSO:0213 | a transportability assumption states the boundary conditions under which evidence carries from source to target
  - BCSOR:067 BCSO:0212 | a transportability assumption can be refuted by a counterexample, such as a target-setting result outside the transported prediction
  - BCSOR:007 BCSO:0257 | a transportability assumption is stated in terms of the effect modifiers whose distribution or effect may differ between settings
  - BCSOR:018 BCSO:0209 | constrained by: the assumption names the source and target domain profiles and holds only between them
---
# BCSO:0264 Transportability assumption

## 1. Identity
ID BCSO:0264, label Transportability assumption, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "An assumption under which causal or mechanistic evidence from one population, domain, or setting is expected to apply to another."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a proposition linking a source and a target setting. Formally it is usually a conditional-invariance statement, that the causal mechanism for the outcome is the same in both settings given a declared set of variables [S1, high]. Parent Information content entity fits.

## 3. Scope and distinctions
Instances: "conditional on time from injury, injury severity and baseline coagulopathy, the effect of tranexamic acid on bleeding death is the same in a prehospital high-income trauma system as in the CRASH-2 population"; "the mean exchangeability of trial and target given effect modifiers L" [S2, high]; "the outcome mechanism differs between settings only through variables marked by selection nodes in the selection diagram" [S1, high].
- Identification assumption BCSO:0263: makes an effect identifiable in the source; transport needs that plus the transport assumption.
- Analogy BCSO:0216: similarity used to generate hypotheses; structural similarity alone never licenses transport (A50).
- Translation mapping BCSO:0205: maps constructs across domains; a transport assumption concerns whether a causal effect or mechanism carries across.
- Boundary condition BCSO:0213: a general validity limit; a transport assumption is the specific claim that the boundary encloses the target.

## 4. Necessary conditions
- Declared source and target populations, domains or settings.
- A declared causal claim or estimate being carried.
- A stated invariance (what is the same across settings) and the variables it conditions on. Without these, transport is assertion by similarity.

## 5. Required attributes
- `source_profile`, `target_profile` (BCSO:0209), `claim_ref` (estimate or mechanism), `invariance_statement`, `conditioning_set` (effect modifiers, BCSO:0257), `selection_diagram_ref` (optional), `positivity_in_target` (target covariate values covered by source), `evidence_basis`, `status` (assumed, tested, refuted), `scale` (A53).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- part of (BCSOR:001) BCSO:0117 Causal model: the model that spans source and target.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: where carriage holds.
- has counterexample (BCSOR:067) BCSO:0212 Counterexample: target results that refute it.
- has state variable (BCSOR:007) BCSO:0257 Effect modifier: the variables it conditions on.
- constrained by (BCSOR:018) BCSO:0209 Domain profile: source and target profiles.
- Incoming: Causal effect estimate BCSO:0262 depends on it; Causal transport test BCSO:0265 is constrained by it.

## 7. Domain profile bindings
Not warranted: transport assumptions are claims about two specific settings, and no external terminology codes them; the settings themselves are described in domain profiles.

## 8. Physiological exemplar
CRASH-2 enrolled mostly in-hospital patients in a wide range of health systems, many in low- and middle-income countries [S3, high]. Transporting its effect to prehospital administration in a mature trauma system assumes that the effect, given time to treatment and bleeding severity, is the same; the PATCH-Trauma trial tested a related claim directly and found no improvement in its primary outcome of survival with favourable functional outcome at 6 months, while reporting lower early mortality as a secondary finding [S4, moderate]. Differences in outcome definition and population are part of why transport claims must be explicit. [authoring judgment]

## 9. Failure and pathophysiology
Transport fails when effect modifiers have different distributions in the target (a target population treated later, or with less hyperfibrinolysis), when the target has covariate values not seen in the source (positivity failure for transport), when co-interventions differ (whole-blood protocols, damage-control resuscitation), and when outcome definitions differ [S2, high] [S5, moderate]. The reasoning failure is inferring transport from structural similarity alone: "both are bleeding trauma patients" (A50). [authoring judgment]

## 10. Observables and measurement
Assessed by comparing source and target distributions of declared effect modifiers, checking overlap, and where possible comparing transported predictions with target-setting estimates [S2, high] [S6, moderate].

## 11. Temporal behaviour
Transport can fail over time within one place as practice changes; a transport assumption is dated and must be re-examined when the target's standard of care changes. [authoring judgment]

## 12. Clinical reasoning use
Question: does the evidence from that population apply to my patients, and on what assumption? Ignoring the class leads to applying trial results to patients outside the trial's effect-modifier range, or rejecting them out of hand because the settings "look different". [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a transportability assumption governs whether intervention evidence applies, and the evidence itself belongs to Causal effect estimate BCSO:0262 and Causal transport test BCSO:0265.

## 14. Non-biological realization
A clinical risk model validated at one hospital performs worse at another because of dataset shift; external validation of a widely deployed sepsis prediction model found much lower discrimination than reported by the developer [S7, moderate]. That is a predictive, not causal, transport failure, so the mapping kind is heuristic, TM0, for causal claims. [authoring judgment]

## 15. Mathematical representation
With source indicator S (S = 1 source, S = 0 target) and modifiers L, the transport assumption Y^a ⊥ S | L (or E[Y^a | L, S = 1] = E[Y^a | L, S = 0]) plus positivity P(S = 1 | L) > 0 gives E[Y^a | S = 0] = Σ_l E[Y | A = a, L = l, S = 1] P(L = l | S = 0) [S2, high]. In selection diagrams, transport is licensed when S is d-separated from Y given the conditioning set in the intervened graph [S1, high].

## 16. Parameters and ranges
Not warranted: a transport assumption is a qualitative invariance claim; numeric checks such as overlap metrics belong to Causal transport test BCSO:0265.

## 17. Computational realization
A `TransportabilityAssumption` record linking source and target profiles. RT03 resolves both profiles; RT05 refuses a `transported_to` link on any estimate without one, and refuses one whose conditioning set is empty when the profiles differ on declared effect modifiers; RT09 blocks high-consequence use in the target profile until a transport test result is attached (A29). [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0264. P012 MappingEntitled checks boundary conditions, evidence and counterexamples for translated mappings; a causal transport across domains would be gated through it by profile policy, making this class an indirect input. [authoring judgment]

## 19. Executable check
`check_transport(estimate, target_profile)` refuses transport with no declared assumption, refuses one whose conditioning set omits a declared effect modifier that differs between profiles, refuses target units whose modifier values lie outside source support, and returns UNKNOWN until a transport test exists for high-consequence use.

## 20. Falsifier
A preregistered target-setting trial whose effect estimate lies outside the transported prediction's uncertainty, for the same estimand and conditioning set, refutes the transportability assumption for that pair of settings.

## 21. Competency questions
- From which source to which target is this evidence carried, and on what invariance?
- Do the effect modifiers differ between source and target, and is the target inside source support?
- Has the assumption been tested in the target?

## 22. Axiom bindings
- A28 Typed mapping: transport across domains declares mapping type and scope; analogy is not causal equivalence.
- A29 Target-domain validation: transported evidence is validated in the target before high-consequence reliance.
- A31 Boundary-condition obligation: the assumption states the limits within which transport holds.
- A50 Transportability burden: transport requires declared assumptions and is never inferred from structural similarity alone.
- A53 Scale binding: transport between populations and between levels of organization are different claims.

## 23. Source register
- S1: Pearl J and Bareinboim E, 2014, External validity: from do-calculus to transportability across populations, Statistical Science 29(4), 579 to 595.
- S2: Dahabreh IJ, Robertson SE, Tchetgen Tchetgen EJ, Stuart EA and Hernán MA, 2019, Generalizing causal inferences from individuals in randomized trials to all trial-eligible individuals, Biometrics 75(2), 685 to 694.
- S3: CRASH-2 trial collaborators (Shakur H, Roberts I et al.), 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734), 23 to 32, doi:10.1016/S0140-6736(10)60835-5. Verified 2026-12-18.
- S4: PATCH-Trauma Investigators and the ANZICS Clinical Trials Group, 2023, Prehospital tranexamic acid for severe trauma, New England Journal of Medicine 389(2), 127 to 136.
- S5: Degtiar I and Rose S, 2023, A review of generalizability and transportability, Annual Review of Statistics and Its Application 10, 501 to 524.
- S6: Stuart EA, Cole SR, Bradshaw CP and Leaf PJ, 2011, The use of propensity scores to assess the generalizability of results from randomized trials, Journal of the Royal Statistical Society Series A 174(2), 369 to 386.
- S7: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8), 1065 to 1070.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): BCSOR:087 transported to has range Domain profile but no relation links an assumption to its source and target profiles; BCSOR:018 constrained by is used. BCSOR:007 has state variable is a stretch for "conditions on". Mechanistic transport (A50 includes it) across species or domains has weaker formal tools than population transport; profiles must say which kind is claimed.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
