---
id: BCSO:0771
label: Defense hypersensitivity
module: M25
parent: BCSO:0746
constraints: A02, A18, A21, A32
predicates: none
links:
  - BCSOR:105 BCSO:0061 | triggered by: a harmless or minor perturbation (allergen, drug, insect venom) sets off the response
  - BCSOR:026 BCSO:0757 | mediated by: prior sensitization retained as defense memory (specific IgE on mast cells, primed T cells)
  - BCSOR:025 BCSO:0088 | anaphylaxis contributes to acute failure: distributive shock and airway obstruction within minutes
  - BCSOR:126 BCSO:0553 | counteracted by: adrenaline's physiological antagonism of mast-cell mediator effects (vasoconstriction, bronchodilation)
  - BCSOR:111 BCSO:0754 | inhibited by: regulatory checkpoints (regulatory T cells, IL-10) that maintain tolerance to harmless antigens
  - BCSOR:028 BCSO:0095 | manifests as: urticaria, angioedema, bronchospasm, hypotension, or delayed rash and organ involvement
---
# BCSO:0771 Defense hypersensitivity

## 1. Identity
ID BCSO:0771, label Defense hypersensitivity, module M25 Defense, Immunity & Repair, parent BCSO:0746 Defense-induced damage (RC-3.0 draft addition, Tier 3).
Definition: "Defense response to a harmless or minor stimulus whose magnitude or form causes disproportionate harm."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
The definition names a process (a defense response); the parent Defense-induced damage BCSO:0746 is a quality (damage, under BCSO:0342). The two do not match: the response causes defense-induced damage rather than being it (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: anaphylaxis to peanut or penicillin (immediate, IgE-mediated); allergic rhinitis and asthma; immune-complex serum sickness; contact dermatitis to nickel and severe cutaneous adverse drug reactions (delayed, T-cell-mediated), following the Gell and Coombs types [S1, high].
- Self-directed defense BCSO:0765: the target is the system's own components; here the stimulus is external and harmless.
- Inflammatory response BCSO:0759 to a real threat: proportionate in intent even when harmful; here the stimulus does not warrant a response.
- Defense-induced damage BCSO:0746: the damage; this class is the miscalibrated response that causes it.
- Adverse effect BCSO:0149 of a drug: pharmacological (dose-related, predictable) reactions are not hypersensitivity; drug allergy is immune-mediated and largely dose-independent above a threshold.
- Sensitization BCSO:0330 (pharmacology): increased response to repeated agent exposure through a target mechanism; immunological sensitization is the defense memory that precedes this class.

## 4. Necessary conditions
- A stimulus that is harmless or minor in itself at the exposure received.
- A defense response to it.
- Harm disproportionate to the threat the stimulus posed. If the stimulus was a real pathogen and the response proportionate, the class does not apply.

## 5. Required attributes
- `stimulus_ref` (allergen, drug, venom), `mechanism_type` (IgE, immune complex, T cell, non-immune mast cell activation), `sensitization_evidence`, `onset_after_exposure` (A02), `severity` (grade), `organ_systems[]`, `treatment_given[]`, `contraindicated_agents[]` (A18).

## 6. Connections
- is_a BCSO:0746 Defense-induced damage (release parent).
- triggered by (BCSOR:105) BCSO:0061 Perturbation: re-exposure to the stimulus.
- mediated by (BCSOR:026) BCSO:0757 Defense memory: prior sensitization.
- contributes to (BCSOR:025) BCSO:0088 Acute failure: anaphylactic shock.
- counteracted by (BCSOR:126) BCSO:0553 Physiological antagonism: adrenaline acts through adrenoceptors to oppose histamine and leukotriene effects at different targets.
- inhibited by (BCSOR:111) BCSO:0754 Defense checkpoint: tolerance mechanisms that fail in allergy.
- manifests as (BCSOR:028) BCSO:0095 Manifestation.

## 7. Domain profile bindings
Clinical profiles code allergies and intolerances (SNOMED CT allergy and hypersensitivity findings; HL7 FHIR AllergyIntolerance resource with type, category and criticality) [S7, moderate]. These bind patient-level allergy statements, not the class.

## 8. Physiological exemplar
Anaphylaxis is the link to the shock exemplar: mast cell and basophil mediators cause vasodilation and capillary leak, producing distributive shock with relative hypovolaemia, often with bronchospasm and angioedema [S2, high] [S3, high]. In fatal reactions the median time from exposure to cardiorespiratory arrest was about 5 minutes for iatrogenic, 15 minutes for venom and 30 minutes for food triggers [S4, moderate]. A patient on a beta-blocker may have a more severe reaction that responds less to adrenaline, the same masking problem as in the pressor and beta-blocker case [S3, moderate].

## 9. Failure and pathophysiology
The failure is miscalibrated threat estimation: tolerance to a harmless antigen is lost or never established, and memory makes each re-exposure faster [S1, high]. Biphasic reactions recur hours after apparent resolution [S3, moderate]. Reasoning failures: labelling a predictable pharmacological adverse effect as allergy (over-labelling, notably penicillin), which leads to worse alternative antibiotics; and missing anaphylaxis when skin signs are absent [S3, high]. [authoring judgment]

## 10. Observables and measurement
Clinical criteria for anaphylaxis (acute onset with skin or mucosal involvement plus respiratory compromise or hypotension, or hypotension after exposure to a known allergen) [S2, high]; serum tryptase drawn within a few hours of onset; specific IgE and skin prick testing; patch testing for delayed reactions; supervised drug challenge as the reference standard for drug allergy [S3, high].

## 11. Temporal behaviour
Immediate (IgE) reactions start within minutes to an hour of exposure; delayed T-cell reactions within days to weeks [S1, high]. Biphasic recurrence can occur hours later, which sets observation periods after treated anaphylaxis [S3, moderate]. Sensitization requires a prior exposure, so first-exposure reactions point to cross-reactivity or non-IgE mechanisms.

## 12. Clinical reasoning use
Question: is this reaction a disproportionate defense response, and is the trigger avoidable or reversible? It sets immediate treatment (adrenaline first), future contraindications (A18) and whether delabelling testing is appropriate. Ignoring it treats anaphylactic shock as hypovolaemia alone, or treats a mislabelled allergy as fact. [authoring judgment]

## 13. Intervention and pharmacological evidence
Intramuscular adrenaline is first-line treatment of anaphylaxis, 0.01 mg/kg of 1 mg/mL solution to a maximum of 0.5 mg in adults, repeated after 5 minutes if needed; antihistamines and glucocorticoids are not substitutes [Evidence: guideline] [S3, high] [S5, high]. Refractory anaphylaxis may need intravenous adrenaline infusion, and glucagon is suggested in patients on beta-blockers who do not respond [Evidence: guideline] [S3, moderate]. Early introduction of peanut in high-risk infants reduced peanut allergy (LEAP) [Evidence: RCT] [S6, high]. Allergen immunotherapy induces tolerance for venom and aeroallergens [Evidence: RCT] [S5, moderate].

## 14. Non-biological realization
A false-alarm overreaction: an intrusion detection system or content filter tuned so tightly that benign traffic triggers lockdowns, account suspensions or refusals that cause more harm than the threat. Each repeated alarm makes the rule fire faster (learned signatures). Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Response magnitude R = g(s, m) for stimulus threat s and memory state m, with harm H(R). Proportionality is H(R) ≤ λ·Threat(s). Hypersensitivity is the set {s : Threat(s) ≈ 0 and H(R(s, m)) > h_crit}. In detection terms, a threshold θ set too low gives false-positive defense activation with a cost function weighted by response harm. [authoring judgment]

## 16. Parameters and ranges
- intramuscular adrenaline dose for anaphylaxis | D_adr_IM | 0.01 | mg/kg (maximum 0.5 mg adult) | [S3, high]
- interval before repeating intramuscular adrenaline | t_repeat_adr | about 5 | min | [S5, high]
- median time to arrest in fatal food anaphylaxis | t_arrest_food | about 30 | min | [S4, moderate]

## 17. Computational realization
A `HypersensitivityReaction` record with stimulus, mechanism, onset, severity and evidence, and a derived `Contraindication` on the patient. RT09 (assurance kernel) enforces contraindication precedence when an agent with the recorded sensitivity is ordered (A18); RT05 (semantic validator) refuses an allergy label without reaction description; RT11 (monitor) keeps the post-anaphylaxis observation window open for biphasic reactions. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Defense hypersensitivity; anaphylactic shock enters P004 Decompensated through haemodynamic state, not through this class.

## 19. Executable check
`validate_hypersensitivity(x)` refuses an instance whose stimulus is a real pathogen with a proportionate response, refuses a drug-allergy label with no reaction description, and refuses re-administration of the implicated agent without an override or supervised challenge.

## 20. Falsifier
If a reaction classed as hypersensitivity occurred with no defense mechanism involved (a purely pharmacological effect, such as dose-dependent vancomycin flushing without mast cell degranulation by an immune mechanism), it would be misclassified; a high rate of negative supervised challenges in labelled patients shows such misclassification.

## 21. Competency questions
- Is this reaction disproportionate to a harmless stimulus, and by which mechanism?
- Which agents are now contraindicated, and is delabelling testing warranted?
- Has the observation window for a biphasic reaction closed?

## 22. Axiom bindings
- A02 State-time binding: onset after exposure classifies the mechanism.
- A18 Contraindication precedence: a recorded hypersensitivity blocks re-exposure unless overridden.
- A21 Adverse response monitoring: reactions to interventions are recorded and monitored.
- A32 Safety priority: adrenaline is given before diagnostic certainty in suspected anaphylaxis.

## 23. Source register
- S1: Gell PGH and Coombs RRA (eds), 1963, Clinical Aspects of Immunology, Blackwell Scientific, Oxford.
- S2: Sampson HA et al., 2006, Second symposium on the definition and management of anaphylaxis: summary report, Journal of Allergy and Clinical Immunology 117(2):391 to 397.
- S3: Shaker MS et al., 2020, Anaphylaxis: a 2020 practice parameter update, systematic review, and GRADE analysis, Journal of Allergy and Clinical Immunology 145(4):1082 to 1123.
- S4: Pumphrey RS, 2000, Lessons for management of anaphylaxis from a study of fatal reactions, Clinical and Experimental Allergy 30(8):1144 to 1150.
- S5: Muraro A et al., 2022, EAACI guidelines: anaphylaxis (2021 update), Allergy 77(2):357 to 377.
- S6: Du Toit G et al., 2015, Randomized trial of peanut consumption in infants at risk for peanut allergy, New England Journal of Medicine 372(9):803 to 813.
- S7: HL7 International, FHIR R4, AllergyIntolerance resource; https://hl7.org/fhir/R4/allergyintolerance.html.

## 24. Known gaps and limitations
Release finding: the definition describes a response (process) while the parent Defense-induced damage BCSO:0746 is a quality; a parent Defense mechanism BCSO:0295 or Pathological process BCSO:0081 with "causes BCSO:0746" would match. "Harmless or minor" is judged at the exposure received: a bee sting is minor, and the class should say the threat is assessed against the stimulus, not against the system's sensitivity. Non-immune mast cell activation (opioids, contrast media) produces the same picture without a defense memory; the mediated-by link holds only for IgE- and T-cell-mediated cases. Wished relation: a "miscalibrated against" or "disproportionate to" relation between a response and the threat it answers.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
