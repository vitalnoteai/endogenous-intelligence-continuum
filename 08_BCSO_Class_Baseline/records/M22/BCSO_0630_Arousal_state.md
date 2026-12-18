---
id: BCSO:0630
label: Arousal state
module: M22
parent: BCSO:0634
constraints: A01, A02, A03, A08
predicates: none
links:
  - BCSOR:121 BCSO:0312 | modulates: arousal sets the gain of sensory and motor processing
  - BCSOR:121 BCSO:0668 | modulates: arousal level sets how much processing capacity attention can allocate
  - BCSOR:102 BCSO:0126 | indicator of: a fall in arousal is an indicator of severity in shock
  - BCSOR:027 BCSO:0025 | moderated by: performance depends non-monotonically on arousal
  - BCSOR:019 BCSO:0062 | perturbed by: stressors, hypoperfusion and sedatives move the arousal state
---
# BCSO:0630 Arousal state

## 1. Identity
ID BCSO:0630, label Arousal state, module M22 Signalling & Neuromodulation, parent BCSO:0634 Modulatory state (RC-3.0 draft addition, Tier 1).
Definition: "Modulatory state of global activation that sets readiness, sensory responsiveness and gain across processing systems."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A time-indexed state, graded rather than categorical, inherited from Modulatory state BCSO:0634 and so from System state BCSO:0016. [authoring judgment]

## 3. Scope and distinctions
An instance is the global activation level of a system at a time: alert, drowsy, sedated, obtunded, comatose, hyperaroused. The anxious, alert patient in class II haemorrhage and the confused, lethargic patient in class IV are two instances of the same variable at different values [S1, high].
- Modulatory state BCSO:0634 (parent): the full vector; arousal is its global activation dimension.
- Attention BCSO:0668: selective allocation among inputs. Arousal is how much there is to allocate, not where it goes.
- Consciousness content: not a BCSO class; arousal is the level, not the content.
- Functional performance BCSO:0025: the output; arousal is one determinant of it, non-monotonically.
- Pathological state BCSO:0080: coma or delirium is a pathological state whose arousal dimension this class names.

## 4. Necessary conditions
- A graded global activation level, applying across processing systems rather than to one.
- A time index (A02).
- Observable consequences in responsiveness: with no change in readiness or responsiveness, nothing was aroused.

## 5. Required attributes
- `level` with the scale used (RASS, GCS, AVPU, or a declared continuous proxy), `scale_ref`, `measurement_basis`.
- `confounders`: sedation, analgesia, hypoperfusion, hypoxia, hypoglycaemia, intoxication; `time` (A02).

## 6. Connections
- is_a BCSO:0634 Modulatory state (parent).
- modulates (BCSOR:121) BCSO:0312 Gain: arousal raises the slope of sensory and motor input-output functions.
- modulates (BCSOR:121) BCSO:0668 Attention: arousal bounds the resources attention allocates.
- indicator of (BCSOR:102) BCSO:0126 Severity: falling arousal in haemorrhage marks class III to IV loss.
- moderated by (BCSOR:027) BCSO:0025 Functional performance: performance rises then falls as arousal increases.
- perturbed by (BCSOR:019) BCSO:0062 Stressor: haemorrhage, hypoxia and sedatives all move it.

## 7. Domain profile bindings
Clinical profiles bind this to the instrument they use: the Glasgow Coma Scale, the Richmond Agitation-Sedation Scale, and SNOMED CT clinical findings for levels of consciousness; the instrument is part of the binding because the scales are not interchangeable (A44) [S2, high] [S3, high].

## 8. Physiological exemplar
Mental status is one of the vital-sign groups by which haemorrhage classes are graded: anxiety in early loss, progressing to confusion and then lethargy as loss exceeds about 30 to 40 percent of blood volume [S1, high]. In a 70 kg adult with a blood volume of about 5 L, that is roughly 1.5 to 2 L [S4, high]. The mechanism is global: falling cerebral oxygen delivery plus the sympathetic activation that precedes it [S4, high].

## 9. Failure and pathophysiology
Arousal fails downward (sedation, hypoperfusion, hypoxia, hypoglycaemia, intoxication, structural brain injury) and upward (agitation, hyperactive delirium). Two reasoning errors matter. First, falling arousal in a bleeding patient is a late sign: compensation preserves cerebral perfusion until it cannot, so normal mental status does not exclude significant loss (A08) [S1, high]. Second, arousal is read through an instrument, and sedation makes the instrument uninformative about the underlying state (A03) [S3, high].

## 10. Observables and measurement
Richmond Agitation-Sedation Scale, −5 to +4, by structured observation [S3, high]; Glasgow Coma Scale, 3 to 15, by stimulus and response [S2, high]; AVPU as a coarse triage level [S1, moderate]; pupil diameter and heart-rate variability as autonomic proxies [S5, moderate]. Each has a validated procedure and all are confounded by sedatives and analgesics, so the sedation state must be recorded with the score (A44). [authoring judgment]

## 11. Temporal behaviour
Seconds to minutes for changes driven by perfusion or by intravenous sedatives; hours for the circadian component and for delirium fluctuation, which characteristically waxes and wanes over a day [S3, high] [S6, high]. A change over minutes in a bleeding patient is a deterioration signal; fluctuation over hours suggests delirium. [authoring judgment]

## 12. Clinical reasoning use
Question: is global activation adequate, and if reduced, is the cause perfusion, oxygenation, substrate, drugs or brain injury? The error from ignoring the class is treating preserved consciousness as reassurance in compensated haemorrhage, and the mirror error of attributing a drop to sedation when it is hypoperfusion [S1, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Arousal is pharmacologically moved in both directions: propofol, benzodiazepines and dexmedetomidine lower it, and guidelines recommend targeting light rather than deep sedation in ventilated adults, with daily assessment using a validated scale [Evidence: guideline] [S3, high]. Dexmedetomidine lowers arousal while leaving patients rousable, through alpha-2 adrenergic action on the locus coeruleus [Evidence: mechanistic] [S7, moderate]. In haemorrhage, the intervention that restores arousal is restoring oxygen delivery, not a stimulant [Evidence: guideline] [S1, high].

## 14. Non-biological realization
The global compute-allocation and responsiveness level of an agent: idle, alert or emergency mode, where polling rate, model size and interrupt sensitivity move together [authoring judgment]. Mapping kind: control; TM0. The inverted-U has an honest counterpart only where raising responsiveness also raises false triggering, as it does for an alerting threshold; it is not a general property of compute budgets, so the mapping must not be read as predicting a performance optimum in software.

## 15. Mathematical representation
A scalar a(t) on a declared scale, entering receivers as a gain multiplier g(a) and entering performance non-monotonically: P = P_max·exp(−(a − a*)²/2σ²) is one simple inverted-U form, with a* the task-dependent optimum, lower for difficult tasks (Yerkes-Dodson) [S8, moderate]. Where a is measured by an instrument, a_obs = q(a, sedation, pain) and the inverse is not identified without the confounders (A03).

## 16. Parameters and ranges
- Richmond Agitation-Sedation Scale range | RASS | −5 to +4 | scale points | [S3, high]
- recommended sedation target in ventilated adults | RASS_target | −2 to 0 | scale points | [S3, high]
- Glasgow Coma Scale range | GCS | 3 to 15 | scale points | [S2, high]
- blood loss at which mental status is typically altered | L_mental | above about 30 to 40 | percent of blood volume | [S1, high]
- arousal optimum for performance | a_star | task-dependent, lower for harder tasks | scale points | [S8, moderate]

## 17. Computational realization
An `ArousalState` field `{level, scale, instrument, sedation_state, confounders[], time}` in Z_t. RT04 refuses a level without the scale it was measured on and refuses arithmetic across scales (a GCS and a RASS are not addable, A43); RT05 refuses an arousal claim with no instrument and refuses using arousal as evidence against shock when sedatives are active; RT11 compares successive levels only within the same instrument and flags a fall over minutes as deterioration rather than fluctuation. [authoring judgment]

## 18. Predicate roles
No predicate names Arousal state in its source basis. Reduced arousal is one of the function-outside-target findings that falsifies FunctionWithinTarget in P002 Compensated and supports the transition P004 Decompensated; it is also commonly part of a profile's viability envelope in P001 Viable [S9, high]. [authoring judgment]

## 19. Executable check
`validate_arousal(a)` refuses a level without a named instrument and time, refuses comparison or arithmetic across different instruments, refuses to treat normal arousal as evidence against significant haemorrhage, and refuses to attribute a fall to sedation when no sedative exposure is recorded.

## 20. Falsifier
If restoring cerebral oxygen delivery in a hypoperfused patient, with no sedative on board and no structural injury, left arousal unchanged across the expected window, then global activation in that case was not set by the perfusion-dependent mechanism this record describes.

## 21. Competency questions
- What is this patient's arousal, on which instrument, and under what sedation?
- Is a fall in arousal a late sign of blood loss or an effect of drugs?
- Is performance limited by too little arousal or too much?

## 22. Axiom bindings
- A01 Contextualized identity: arousal is declared for a system in a context, with the instrument used.
- A02 State-time binding: each level is time indexed, and trend is read within one instrument.
- A03 Observation-state separation: a RASS or GCS score is an observation of arousal, not arousal itself.
- A08 Health beyond output: preserved consciousness is not evidence of adequate perfusion reserve.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, classes of haemorrhage; edition and page to confirm.
- S2: Teasdale G and Jennett B, 1974, Assessment of coma and impaired consciousness: a practical scale, Lancet 2(7872):81 to 84.
- S3: Devlin JW et al., 2018, Clinical practice guidelines for the prevention and management of pain, agitation/sedation, delirium, immobility, and sleep disruption in adult patients in the ICU, Critical Care Medicine 46(9):e825 to e873.
- S4: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; circulatory shock and cerebral blood flow chapters; edition and page to confirm.
- S5: Joshi S and Gold JI, 2020, Pupil size as a window on neural substrates of cognition, Trends in Cognitive Sciences 24(6):466 to 480.
- S6: Inouye SK, Westendorp RGJ and Saczynski JS, 2014, Delirium in elderly people, Lancet 383(9920):911 to 922.
- S7: Nelson LE et al., 2003, The alpha2-adrenoceptor agonist dexmedetomidine converges on an endogenous sleep-promoting pathway to exert its sedative effects, Anesthesiology 98(2):428 to 436.
- S8: Yerkes RM and Dodson JD, 1908, The relation of strength of stimulus to rapidity of habit-formation, Journal of Comparative Neurology and Psychology 18:459 to 482.
- S9: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P001, P002 and P004.

## 24. Known gaps and limitations
Arousal is a dimension of the modulatory vector rather than a kind of modulatory state, so the parent BCSO:0634 reads as a projection treated as a subclass; the record keeps the parent but notes that a quality-of-state relation would be more accurate. The class is also measured only through instruments that are not mutually convertible, which means instances are comparable only within a profile. Wanted links (Tier 2): BCSOR:027 moderated by BCSO:0644 Inverted-U modulation, which states the non-monotonicity this record has to express through BCSOR:027 to Functional performance instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
