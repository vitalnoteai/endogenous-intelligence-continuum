---
id: BCSO:0637
label: Signalling messenger
module: M22
parent: Information-bearing entity
constraints: A01, A02, A34, A42
predicates: none
links:
  - BCSOR:120 BCSO:0635 | binds: a messenger binds the receptor that recognises it
  - BCSOR:110 BCSO:0523 | bears role: a messenger bears the ligand role at its receptor
  - BCSOR:003 BCSO:0638 | a messenger participates in the signalling process that releases and decodes it
  - BCSOR:077 BCSO:0240 | has quantity kind: messenger level is a concentration or an amount-of-substance rate
  - BCSOR:125 BCSO:0579 | has exposure: the amount of messenger a receiver site sees over an interval is its exposure
---
# BCSO:0637 Signalling messenger

## 1. Identity
ID BCSO:0637, label Signalling messenger, module M22 Signalling & Neuromodulation, parent Information-bearing entity (RC-3.0 draft addition, Tier 1).
Definition: "Entity or quantity released by an emitter whose presence, concentration or timing carries information to receivers bearing a matching receptor (ligand, first messenger)."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A material entity in an information-bearing role: the molecule is matter, the information is carried by its concentration or timing at a receiver. The parent "Information-bearing entity" captures the role but sits uneasily over a molecule (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is a releasable entity or quantity whose level or timing at a receiver conveys information decoded by a matching receptor: noradrenaline, adrenaline, vasopressin, angiotensin II, cortisol, acetylcholine, insulin, a cytokine.
- Ligand BCSO:0523: the binding role at a target; a messenger is a ligand plus an emitter and an informational function. Test: is it released by an emitter of the same system?
- Signal BCSO:0854: the varying quantity. The messenger is the entity whose quantity varies.
- Administered agent BCSO:0574: an exogenous entity given to the system; infused noradrenaline is both, which is exactly what makes catecholamine therapy replacement rather than a foreign input.
- Second messenger BCSO:0650 (Tier 2): internal to the receiver, downstream of the receptor.
- Resource BCSO:0046: consumed for work; a messenger acts by being recognised, not consumed for energy.

## 4. Necessary conditions
- Release (or regulated availability) by an emitter.
- At least one receiver with a receptor that recognises it selectively.
- Information carried by presence, concentration or timing, so that a change in level changes receiver behaviour.

## 5. Required attributes
- `identity` (chemical or class), `emitter_ref`, `receptor_refs[]`, `medium` (synaptic cleft, interstitium, plasma).
- `concentration` with quantity kind and unit (A42, A34), `free_fraction` where carrier-bound, `half_life`, `coding` (level, pulse frequency, or phasic transient), `time` (A02).

## 6. Connections
- is_a Information-bearing entity (upper-level parent).
- binds (BCSOR:120) BCSO:0635 Receptor: noradrenaline binds alpha-1, alpha-2, beta-1 and beta-2 adrenoceptors.
- bears role (BCSOR:110) BCSO:0523 Ligand: at its receptor, the messenger is the ligand.
- participates in (BCSOR:003) BCSO:0638 Signalling process: the messenger is the middle term of emitter, messenger, receiver.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: plasma concentration (amount per volume) or infusion rate (mass per mass per time).
- has exposure (BCSOR:125) BCSO:0579 Exposure: the receptor site's exposure over an interval, not the ordered dose, is what the receiver decodes.

## 7. Domain profile bindings
Noradrenaline, adrenaline, cortisol and vasopressin have substance codes in SNOMED CT and analyte codes in LOINC for their measurement, and IUPHAR/BPS lists them as endogenous ligands with their targets [S4, high]; which code applies is a domain-profile decision, since the substance and the analyte are different objects (A03).

## 8. Physiological exemplar
In haemorrhage, plasma noradrenaline and adrenaline rise with sympathetic activation, with adrenaline rising proportionally more because the adrenal medulla is recruited; vasopressin and angiotensin II rise over minutes [S1, high]. Resting plasma noradrenaline in supine adults is of the order of 1 to 2 nmol/L, rising several-fold with sympathetic activation [S1, moderate]. Infused noradrenaline has a plasma half-life of about 2 to 3 minutes, which is why therapy is an infusion and not a bolus [S2, high].

## 9. Failure and pathophysiology
Messenger-level failures: deficiency (adrenal insufficiency, relative vasopressin deficiency in late septic shock), excess (phaeochromocytoma), altered free fraction (carrier-protein changes), and shortened or prolonged availability (clearance changes in shock) [S1, high] [S2, high]. The reasoning error is reading a total level without the free fraction or without the receiver's responsiveness, so a normal messenger level is taken as a normal signal [authoring judgment].

## 10. Observables and measurement
Plasma or urine concentrations by immunoassay or mass spectrometry (nmol/L, pmol/L), with sampling conditions (posture, stress, time of day) that materially change the result (A44) [S1, moderate]. Catecholamine assays are preanalytically sensitive, so a single value is weak evidence of emitter activity [authoring judgment].

## 11. Temporal behaviour
Half-life sets the bandwidth: catecholamines, 1 to 3 minutes; vasopressin, of the order of 10 to 35 minutes; cortisol, of the order of an hour and a half [S1, moderate] [S2, moderate]. A short half-life lets the messenger encode fast events; a long one restricts it to context.

## 12. Clinical reasoning use
Question: is the signal at the receiver adequate, given level, free fraction, timing and clearance? Ignoring the class leads to treating an ordered dose as though it were the signal, when exposure at the site is what the receiver decodes (A20 requires adequate exposure before nonresponse). [authoring judgment]

## 13. Intervention and pharmacological evidence
Replacing the messenger is first-line in shock: noradrenaline is recommended as the first-choice vasopressor in septic shock, titrated to a MAP of 65 mmHg [Evidence: guideline] [S3, high]; vasopressin is added as a second agent to reduce noradrenaline dose [Evidence: guideline] [S3, high]. Typical noradrenaline infusion rates are about 0.01 to 1 microgram per kg per minute in common practice, with higher rates used in refractory shock (the US label doses in microgram per minute, 8 to 12 then 2 to 4) [Evidence: expert consensus] [authoring judgment].

## 14. Non-biological realization
A typed payload or a scalar broadcast register: a published message whose meaning is fixed by the subscriber's decoder, where "level" corresponds to a numeric field and "timing" to the publication schedule [authoring judgment]. Mapping kind: functional; TM0. It does not carry diffusion, binding equilibrium or clearance, so dose-response reasoning does not transport without a profile.

## 15. Mathematical representation
A messenger is a time series c(t) of concentration at a declared site, with dc/dt = s(t)/V − CL·c(t)/V for a one-compartment description, carrying information through occupancy occ(c) = c/(c + K_d) at a matching receptor. Encoding may be by level (c), by pulse frequency (inter-pulse interval), or by phasic deviation (c − c̄).

## 16. Parameters and ranges
- noradrenaline plasma half-life | t_half_NA | 2 to 3 | min | [S2, high]
- noradrenaline infusion rate range in shock (weight-based bedside range from common practice, not stated on the US label, which doses 8 to 12 then 2 to 4 microgram/min) | R_NA | 0.01 to 1 | microgram/kg/min | [authoring judgment]
- resting supine plasma noradrenaline | C_NA_rest | about 1 to 2 | nmol/L | [S1, moderate]
- MAP target to which messenger replacement is titrated | MAP_target | 65 | mmHg | [S3, high]
- vasopressin plasma half-life | t_half_AVP | about 10 to 35 | min | [S1, moderate]

## 17. Computational realization
A typed `Messenger` value `{identity, site, concentration{value, kind, unit}, free_fraction, half_life, coding}`. RT04 (type and unit checker) refuses a concentration without quantity kind and unit and refuses comparing a plasma level with an infusion rate (A43); RT05 (semantic validator) refuses treating an ordered dose as a messenger level; RT11 (monitor) carries the series used for exposure and target-engagement checks. [authoring judgment]

## 18. Predicate roles
No predicate names Signalling messenger in its source basis. Messenger exposure is the evidence that makes "adequate exposure" true, which P017 ReassessmentRequired needs before nonresponse is declared, and messenger levels are evidence items evaluated by P006 EvidenceSufficient [S5, high]. [authoring judgment]

## 19. Executable check
`validate_messenger(m)` refuses a messenger with no emitter and no receptor, refuses a concentration with no unit or quantity kind, refuses a total concentration used as the active signal where a free fraction is declared, and refuses an infusion rate substituted for a site concentration.

## 20. Falsifier
If a receiver's response tracked the ordered dose but not the measured concentration at its site across a range where clearance varied, then concentration at the site is not what carries the information, and this record's account of the messenger would be wrong.

## 21. Competency questions
- What is the messenger, where is it measured, and in what unit?
- Is the information carried by level, by pulse frequency or by a phasic transient?
- Was exposure at the receiver adequate before nonresponse is asserted?

## 22. Axiom bindings
- A01 Contextualized identity: the site and medium at which the messenger acts are part of its declaration.
- A02 State-time binding: a messenger level is a time-indexed quantity.
- A34 Semantic determinacy: identity, unit and value domain are declared so a profile can validate instances.
- A42 Measurement determinacy: a messenger concentration carries quantity kind, value and unit.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; autonomic and endocrine chapters; edition and page to confirm.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenergic agonists chapter; edition and page to confirm.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: IUPHAR/BPS Guide to Pharmacology, adrenoceptor family and endogenous ligand entries, https://www.guidetopharmacology.org.
- S5: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P006 and P017.

## 24. Known gaps and limitations
The parent "Information-bearing entity" is an upper-level label not otherwise used in the release; a molecule bearing information is really a material entity in a role, and a later release could use BCSOR:110 to Ligand instead of a parent of this kind. "Entity or quantity" in the definition conflates the molecule with its level. Wanted links (Tier 2): BCSOR:001 part of BCSO:0660 Carrier-bound reservoir, and subclass relation to BCSO:0643 Hormone.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
