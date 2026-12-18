---
id: BCSO:0749
label: Self-nonself discrimination
module: M25
parent: BCSO:0014
constraints: A03, A12, A32, A58
predicates: none
links:
  - BCSOR:115 BCSO:0295 | gates: discrimination gates whether defense effectors act
  - BCSOR:035 BCSO:0290 | discriminates among: it separates threat from own components
  - BCSOR:024 BCSO:0746 | misclassification of self as nonself causes defense-induced damage
  - BCSOR:117 BCSO:0374 | has quality: the process has a sensitivity for detecting genuine nonself
  - BCSOR:117 BCSO:0375 | has quality: the process has a specificity for sparing self
  - BCSOR:019 BCSO:0294 | perturbed by: an adaptive adversary evades or mimics the discriminating features
---
# BCSO:0749 Self-nonself discrimination

## 1. Identity
ID BCSO:0749, label Self-nonself discrimination, module M25 Defense, Immunity & Repair, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 1).
Definition: "Classification process that distinguishes the system's own legitimate components from foreign or altered ones in order to gate defense effector action."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process, and specifically a classification process with an output that gates another process. Parent Process BCSO:0014 fits, although the class is as much a decision rule as a biological process (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance classifies a candidate target as self or nonself and gates effector action on the result: thymic negative selection removing strongly self-reactive T cells, complement regulatory proteins marking host cells as not to be lysed, natural killer cells reading missing-self, pattern recognition receptors detecting conserved microbial features, and the peripheral tolerance mechanisms that act after the first two.
- Defense mechanism BCSO:0295: detects, resists, contains or mitigates a threat. Discrimination is the gate in front of it; the same mechanism contains both.
- Diagnostic test BCSO:0119: a test performed to inform an agent's belief. Discrimination is internal to the system, and its output is an action gate rather than a belief.
- Threat BCSO:0290: the modelled possibility of harm; discrimination decides whether a particular candidate instantiates it.
- Permission gate BCSO:0183: the governance class with the same structure. The resemblance is exact enough to be useful, which field 14 draws on.
- Containment BCSO:0296: what follows a positive classification.

## 4. Necessary conditions
- A candidate set containing both own and foreign or altered components.
- A classification rule with discriminating features.
- A gating consequence: the classification decides whether effector action proceeds. Remove the gate and the process is detection, not discrimination.

## 5. Required attributes
- `candidate_ref`, `features[]` used, `classification` (self, nonself, altered-self, unknown), `confidence`.
- `gated_action_ref`, `sensitivity` and `specificity` with the reference standard they were estimated against, `time` (A02); unknown outcomes stay representable (A12).

## 6. Connections
- is_a BCSO:0014 Process.
- gates (BCSOR:115) BCSO:0295 Defense mechanism: a positive classification permits effector action.
- discriminates among (BCSOR:035) BCSO:0290 Threat: the process separates genuine threat from the system's own components.
- causes (BCSOR:024) BCSO:0746 Defense-induced damage: classifying self as nonself causes the system's effectors to damage its own components, under the causal model declared there.
- has quality (BCSOR:117) BCSO:0374 Diagnostic sensitivity: the proportion of genuine nonself that is classified as such.
- has quality (BCSOR:117) BCSO:0375 Diagnostic specificity: the proportion of self that is correctly spared.
- perturbed by (BCSOR:019) BCSO:0294 Strategic adaptation: pathogens and tumours evolve to evade or mimic the discriminating features, which is why this is an adversarial rather than a random classification problem (A58).

## 7. Domain profile bindings
Clinical profiles bind the failures and their tests rather than the process: SNOMED CT codes for autoimmune diseases and LOINC codes for autoantibody assays (antinuclear antibody, anti-citrullinated peptide and others) [S5, moderate]; HLA typing resources bind the molecules that present the discriminating features. The process itself has no code.

## 8. Physiological exemplar
Central tolerance: developing T cells that bind self-peptide-MHC complexes too strongly in the thymus are deleted or diverted, a process depending on the AIRE-driven expression of peripheral self-antigens in thymic medullary epithelium; loss-of-function mutations in AIRE cause a multi-organ autoimmune syndrome, which demonstrates that the discrimination is an active process with an identifiable mechanism [S1, high] [S2, high]. Peripheral mechanisms extend it: regulatory T cells, anergy, and the complement regulators (CD55, CD59, factor H) that mark host surfaces, whose failure in paroxysmal nocturnal haemoglobinuria lets complement lyse the patient's own red cells [S1, high] [S3, high].

## 9. Failure and pathophysiology
Two directions, with asymmetric costs. False positive (self classified as nonself): autoimmunity, transfusion and transplant reactions, and the misdirected inflammation contributing to defense-induced damage [S1, high]. False negative (nonself classified as self): immune evasion by pathogens and tumours, including checkpoint exploitation [S4, high]. In the haemorrhage case the clinically pressing instance is transfusion: ABO-incompatible red cells are correctly classified as nonself, and the resulting haemolytic reaction is a correct discrimination acting on a wrongly delivered component, which is why the error is in the identification process around the patient, not in the immune system [S3, high] [authoring judgment].

## 10. Observables and measurement
Not observed directly. Inferred from the consequences: autoantibody and autoreactivity assays, lymphocyte subset and function tests, and in transplantation the crossmatch and donor-specific antibody tests [S3, high] [S5, moderate]. Every such test is an observation of a consequence, so a positive autoantibody is not the discrimination failing (A03): autoantibodies occur without disease [S1, high].

## 11. Temporal behaviour
Innate pattern recognition classifies within minutes; adaptive discrimination is established during development and over days on first encounter, with memory making later classification faster; tolerance, once broken, is typically persistent, which is why autoimmunity is chronic [S1, high]. The asymmetry matters: the gate must act fast enough to precede damage, and its errors last far longer than the decision. [authoring judgment]

## 12. Clinical reasoning use
Question: is the effector action this system is taking directed at something foreign, and what is the evidence for the classification? Ignoring the class leaves two different problems looking the same: an immune system attacking the host and an immune system failing to attack a pathogen both present as a patient getting worse under an active response [S1, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Interventions move the gate in both directions, with the predicted costs. Immunosuppression for autoimmune disease lowers sensitivity to raise specificity and raises infection risk as a direct consequence [Evidence: guideline] [S1, high]. Immune checkpoint inhibitors raise sensitivity against tumours and produce immune-related adverse events in a substantial proportion of patients, which is the false-positive cost of the same shift [Evidence: RCT] [S4, high]. Eculizumab, a complement C5 inhibitor, treats paroxysmal nocturnal haemoglobinuria by blocking the effector arm downstream of a failed self-marking system, and raises meningococcal infection risk, so vaccination is required before treatment [Evidence: guideline] [S6, high].

## 14. Non-biological realization
Authentication plus anomaly detection: a system that separates its own legitimate processes, code and traffic from injected or altered ones, and gates a defensive action (block, quarantine, roll back) on the result [authoring judgment]. Mapping kind: functional, with a control element in the gating structure; TM0. The counterpart carries the sensitivity-specificity trade-off, the adversarial adaptation and the asymmetric cost structure honestly, and it also carries the deeper point that "self" is defined by a declaration (a signature, a policy) that can itself be wrong or stale, which is the same vulnerability molecular mimicry exploits.

## 15. Mathematical representation
A classifier d(x) ∈ {self, nonself, unknown} over candidate features x, with error rates sensitivity Se = P(d = nonself | nonself) and specificity Sp = P(d = self | self), and a decision threshold set by the cost ratio: the optimal threshold satisfies the likelihood ratio equalling (C_FP·P(self))/(C_FN·P(nonself)), where C_FP is the cost of attacking self and C_FN the cost of missing a threat. Since the adversary adapts, the feature distribution under nonself is not stationary, so the operating point must be re-estimated rather than fixed (A58).

## 16. Parameters and ranges
- sensitivity for detecting genuine nonself | Se | 0 to 1, estimated against a declared reference standard | dimensionless | [authoring judgment]
- specificity for sparing self | Sp | 0 to 1, estimated against a declared reference standard | dimensionless | [authoring judgment]
- cost-optimal likelihood-ratio threshold | LR_threshold | (C_FP times prior of self) divided by (C_FN times prior of nonself) | dimensionless | [authoring judgment]
- innate pattern-recognition classification latency | t_innate | minutes | min | [S1, high]
- time to establish adaptive discrimination on first encounter | t_adaptive | days | days | [S1, high]

## 17. Computational realization
A `SelfNonselfDiscrimination` classifier record `{candidate, features[], classification, confidence, gated_action, Se, Sp, reference_standard}` whose output is consumed by a gate rather than by a belief store. RT05 refuses an effector action with no classification attached and refuses a classification with no declared features or reference standard; RT09 (assurance kernel) implements the gate, and under an unknown classification requires abstention or escalation rather than default action (A12, P016); RT11 monitors both error directions concurrently, since lowering one raises the other (A21's logic); RT03 resolves what counts as "self" from the profile, making the declaration explicit and versioned rather than implicit. [authoring judgment]

## 18. Predicate roles
No predicate names Self-nonself discrimination in its source basis. Its output is the precondition P007 ActionAdmissible checks before a defensive action, and an unknown classification is exactly the case P016 SafeAbstentionRequired covers: a consequence-bearing action must abstain or escalate when the gating evidence is unknown [S7, high]. [authoring judgment]

## 19. Executable check
`validate_discrimination(d)` refuses an effector action gated on no classification, refuses a classification with no declared discriminating features, refuses sensitivity or specificity reported without the reference standard they were estimated against, and refuses to default an unknown classification to either self or nonself (it must abstain or escalate).

## 20. Falsifier
If removing the declared discriminating feature from a candidate left the gating decision unchanged, that feature is not what the classification uses. For the class as a whole, if a system with its central tolerance mechanism disabled showed no increase in effector action against its own components, the mechanism was not performing the discrimination this record attributes to it; the AIRE-deficiency syndrome is the natural experiment that goes the other way [S2, high].

## 21. Competency questions
- On what features was this target classified as foreign, and how good is that classification?
- Which error is being traded for which, and what are the two costs?
- What happens when the classification is unknown?

## 22. Axiom bindings
- A03 Observation-state separation: an autoantibody result is an observation about the discrimination, not the discrimination itself.
- A12 Uncertainty explicitness: unknown classifications remain representable and do not default to an action.
- A32 Safety priority: the gate is a safety invariant in front of destructive effector action.
- A58 Adversarial distinction: pathogens and tumours adapt to the features used, so the classification problem is adversarial, not a random-noise problem.

## 23. Source register
- S1: Murphy K and Weaver C, 2022, Janeway's Immunobiology, 10th edition, W. W. Norton; chapters on self-tolerance, central and peripheral tolerance and autoimmunity; edition and page to confirm.
- S2: Anderson MS et al., 2002, Projection of an immunological self shadow within the thymus by the aire protein, Science 298(5597):1395 to 1401.
- S3: Hoffbrand AV and Moss PAH, 2016, Hoffbrand's Essential Haematology, 7th edition, Wiley-Blackwell; chapters on blood transfusion and on paroxysmal nocturnal haemoglobinuria; edition and page to confirm.
- S4: Postow MA, Sidlow R and Hellmann MD, 2018, Immune-related adverse events associated with immune checkpoint blockade, New England Journal of Medicine 378(2):158 to 168.
- S5: Regenstrief Institute, LOINC, autoantibody analyte entries, https://loinc.org.
- S6: Hill A, DeZern AE, Kinoshita T and Brodsky RA, 2017, Paroxysmal nocturnal haemoglobinuria, Nature Reviews Disease Primers 3:17028.
- S7: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P007 and P016.

## 24. Known gaps and limitations
"Self" in the definition is treated as a given, but what counts as the system's own legitimate components is a declaration relative to a boundary (A01), and the same tissue can be self for one boundary and foreign for another (a transplanted organ, a fetus, the microbiome); the class as written cannot express boundary-relative self without borrowing System boundary BCSO:0004. The dichotomy also omits altered-self, which is how tumour and infected-cell recognition actually works and which the attribute list has to add. The release puts the class under Process while its content is a decision rule with an operating point; Decision rule BCSO:0273 carries that structure, and the relation between the two is unstated. Wanted links (Tier 2 and 3): classes for tolerance and for immune evasion, neither in scope at Tier 1.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
