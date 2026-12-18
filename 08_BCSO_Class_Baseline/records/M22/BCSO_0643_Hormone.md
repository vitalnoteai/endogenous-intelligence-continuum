---
id: BCSO:0643
label: Hormone
module: M22
parent: BCSO:0637
constraints: A01, A02, A03, A42
predicates: none
links:
  - BCSOR:120 BCSO:0635 | binds: a hormone acts by binding receptors on distant receivers
  - BCSOR:003 BCSO:0642 | a hormone participates in endocrine signalling as its messenger
  - BCSOR:110 BCSO:0191 | bears role: a measured hormone level (cortisol, copeptin, renin) bears the biomarker role
  - BCSOR:117 BCSO:0611 | has quality: many hormones circulate largely carrier-bound, so their unbound fraction sets the active level
---
# BCSO:0643 Hormone

## 1. Identity
ID BCSO:0643, label Hormone, module M22 Signalling & Neuromodulation, parent BCSO:0637 Signalling messenger (RC-3.0 draft addition, Tier 2).
Definition: "Signalling messenger secreted into the circulation by an emitter and acting on receptors of distant receivers at low concentration."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A material entity (a molecular kind) bearing the messenger role in endocrine signalling. The parent Signalling messenger fits. [authoring judgment]

## 3. Scope and distinctions
Instances: cortisol, vasopressin, adrenaline (as an adrenal medullary hormone), aldosterone, insulin, thyroxine.
- Neurotransmitter acting synaptically (BCSO:0656): released into a cleft, not the circulation. Noradrenaline is mainly a transmitter; adrenaline mainly a hormone; the same molecule can be both.
- Paracrine mediator (BCSO:0647): acts locally without entering the circulation (nitric oxide, histamine in gastric mucosa).
- Administered agent BCSO:0574: an exogenous hormone (infused hydrocortisone) is an administered agent bearing the messenger's role at its receptor.

## 4. Necessary conditions
- Secretion into the circulation by an emitter.
- Action at receptors of distant receivers.
- Effective at low concentration (typically picomolar to nanomolar).

## 5. Required attributes
- `molecule`, `emitter_ref` (gland), `receptor_ref`, `concentration` with unit (A42), `bound or free` state, `half_life`, `time` with diurnal phase where relevant (A02).

## 6. Connections
- is_a BCSO:0637 Signalling messenger (parent).
- binds (BCSOR:120) BCSO:0635 Receptor: cortisol binds the glucocorticoid receptor; vasopressin binds V1a and V2.
- participates in (BCSOR:003) BCSO:0642 Endocrine signalling.
- bears role (BCSOR:110) BCSO:0191 Biomarker: copeptin, cortisol and renin activity used in assessment.
- has quality (BCSOR:117) BCSO:0611 Unbound fraction: most circulating cortisol and nearly all thyroxine are protein-bound.

## 7. Domain profile bindings
In a clinical profile, hormone measurements bind to LOINC observation codes for the specific analyte and specimen (for example serum cortisol), and the molecules to ChEBI entries; the profile chooses the exact code [S2, moderate].

## 8. Physiological exemplar
In haemorrhage, vasopressin rises steeply as blood volume falls and contributes vasoconstriction (V1a) and renal water retention (V2); adrenaline from the adrenal medulla adds cardiac stimulation; cortisol rises with ACTH and supports vascular responsiveness to catecholamines [S1, high]. Roughly 90 to 95 per cent of plasma cortisol is bound to cortisol-binding globulin and albumin, so total cortisol overstates the active fraction when binding proteins change [S1, moderate].

## 9. Failure and pathophysiology
Deficiency (adrenal insufficiency, central diabetes insipidus), excess (Cushing syndrome), resistance at receivers (BCSO:0652), and abnormal binding proteins that change total but not free levels [S1, high]. In critical illness, low binding protein can make total cortisol look low while free cortisol is adequate [S3, moderate].

## 10. Observables and measurement
Immunoassay or mass spectrometry of plasma or serum (cortisol nmol/L; vasopressin pmol/L, usually via copeptin because vasopressin is unstable ex vivo); free hormone by equilibrium dialysis or calculated [S2, moderate]. Diurnal rhythm and pulsatility require timed sampling (A02) [S1, high].

## 11. Temporal behaviour
Half-lives range from minutes (vasopressin, adrenaline) to about an hour or more (cortisol) to days (thyroxine, about a week) [S1, moderate]. Effects can outlast the hormone when they act through gene transcription [S1, high].

## 12. Clinical reasoning use
Question: is the circulating messenger present at an adequate active (free) concentration for the receivers' need? The error from ignoring binding and timing is diagnosing deficiency from one total level drawn at the wrong time or with abnormal binding protein [S3, moderate].

## 13. Intervention and pharmacological evidence
Exogenous hormones are used as replacement or pharmacological agents: vasopressin and hydrocortisone in septic shock are suggested by the Surviving Sepsis Campaign 2021 [Evidence: guideline] [S4, high]. Prolonged supraphysiological glucocorticoid suppresses the HPA axis (BCSO:0332) [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
A global scalar or vector message on a broadcast bus with system-wide reach and slow kinetics, decoded only by modules with a matching handler [authoring judgment]. Mapping kind: functional; TM0. Carrier binding has a counterpart only in a buffered cache (Tier 3 BCSO:0660).

## 15. Mathematical representation
Total C_tot = C_free + C_bound with C_free = f_u·C_tot; receiver effect depends on C_free through occupancy C_free/(C_free + K_d). [authoring judgment]

## 16. Parameters and ranges
- fraction of plasma cortisol protein-bound | f_bound_cortisol | about 0.90 to 0.95 | dimensionless | [S1, moderate]
- plasma half-life of thyroxine | t_half_T4 | about 7 | d | [S1, moderate]

## 17. Computational realization
A `Messenger` subtype `Hormone` with `{molecule, gland, receptors, concentration, free_fraction, half_life, sample_time}`. RT04 refuses a hormone level without unit or sample time; RT03 binds the analyte to the profile's terminology; RT07 uses free rather than total level when binding is abnormal. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names Hormone in its source basis, and hormone levels reach predicates only as biomarker indicators read through other classes.

## 19. Executable check
`validate_hormone(h)` refuses a level without unit or sample time, refuses a hormone with no declared receptor, and refuses a deficiency claim from total level alone when the binding-protein state is declared abnormal.

## 20. Falsifier
If the declared effect at distant receivers persisted with the hormone undetectable in the circulation and its receptor blocked, the effect is not mediated by this hormone.

## 21. Competency questions
- What is the free concentration of this hormone at the time it matters?
- Which tissues respond to it, through which receptor?

## 22. Axiom bindings
- A01 Contextualized identity: hormone, gland and receptor are declared together.
- A02 State-time binding: levels are time-indexed, including diurnal phase.
- A03 Observation-state separation: a measured total level is not the active signal.
- A42 Measurement determinacy: concentration has quantity kind, value and unit.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; endocrinology chapters; edition and page to confirm.
- S2: LOINC, Regenstrief Institute, https://loinc.org, and ChEBI, EMBL-EBI, https://www.ebi.ac.uk/chebi; specific codes to confirm per profile.
- S3: Hamrahian AH, Oseni TS, Arafah BM, 2004, Measurements of serum free cortisol in critically ill patients, New England Journal of Medicine 350(16):1629 to 1638.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
The definition requires secretion "into the circulation", which excludes neurohormones acting via portal systems only by stretching the term circulation; Tier 3 BCSO:0664 Neuroendocrine signalling covers that. Adrenaline and noradrenaline are both hormones and transmitters, so class membership is per role and context, not per molecule.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
