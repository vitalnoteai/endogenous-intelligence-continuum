---
id: BCSO:0681
label: Awareness
module: M23
parent: BCSO:0013
constraints: A03, A12, A44
predicates: none
links:
  - BCSOR:097 BCSO:0630 | awareness is coupled to arousal state: it requires some arousal but dissociates from it (eyes-open wakefulness without awareness)
  - BCSOR:104 BCSO:0187 | assessed by: the class is defined operationally, so awareness exists in a record only as the result of a structured bedside assessment
  - BCSOR:102 BCSO:0189 | indicated by: command following, visual pursuit, object recognition and intelligible verbal output are the signs that indicate awareness
  - BCSOR:111 BCSO:0355 | inhibited by: cerebral hypoperfusion and hypoxia (class IV haemorrhagic shock, cardiac arrest) impair awareness
  - BCSOR:067 BCSO:0212 | has counterexample: cognitive motor dissociation, command following detected only by functional imaging or EEG, bounds a behaviour-only definition
---
# BCSO:0681 Awareness

## 1. Identity
ID BCSO:0681, label Awareness, module M23 Cognition & Learning, parent BCSO:0013 Function. Tier 2, RC-3.0 draft addition.
Definition: "A clinically operational capacity shown by purposeful, reproducible, stimulus-specific responses indicating processing of self or environment, distinct from arousal."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A realizable capacity (disposition), which fits the parent Function. The definition is operational: it identifies the capacity through behaviour that shows it, deliberately leaving aside phenomenal consciousness. The record keeps that restriction. [authoring judgment]

## 3. Scope and distinctions
An instance needs a person (or system), a stimulus, a response that is purposeful (goal-directed rather than reflexive), reproducible (seen on repeated trials) and stimulus-specific (follows this stimulus, not any stimulus), and an assessment that recorded it. A patient after traumatic brain injury who follows "squeeze my hand" on three of four trials shows it; a patient with eyes open, sleep-wake cycles and only reflex responses does not.
- Arousal state BCSO:0630: global activation (eye opening, wakefulness). Test: are the eyes open but responses only reflexive? Then arousal is present and awareness is not shown (unresponsive wakefulness syndrome).
- Attention BCSO:0668: selection among inputs; awareness can be shown with poor attention (delirium), and inattention is graded within aware patients.
- Decision-making capacity BCSO:0445: a decision-specific ability that presupposes awareness but needs understanding, appreciation and reasoning as well.
- Metacognitive monitoring BCSO:0674: evaluation of one's own processing; awareness of the environment does not require it.
- Phenomenal consciousness: not in scope; the class makes no claim about experience in the absence of responses (A12).

## 4. Necessary conditions
- A response that is purposeful, not reflexive. Withdrawal to pain or startle alone does not count.
- Reproducibility across trials or examinations. A single possible response is insufficient.
- Stimulus specificity: the response matches the command or object. Generalized agitation does not count.
- Arousal sufficient to respond. A patient in coma cannot show the class even if it is present, so absence of evidence is not evidence of absence (A12).

## 5. Required attributes
- `subject_ref`, `assessment_ref` with procedure (for example CRS-R) and time (A02, A44).
- `arousal_level`, `responses[]` each with stimulus, response, trials and hits.
- `sedation_and_confounders` (sedatives, neuromuscular block, aphasia, motor or visual deficits), `result` (shown, not shown, untestable).

## 6. Connections
- is_a BCSO:0013 Function.
- coupled to (BCSOR:097) BCSO:0630 Arousal state: arousal is required but not sufficient.
- assessed by (BCSOR:104) BCSO:0187 Assessment: the class exists only as assessed.
- indicated by (BCSOR:102) BCSO:0189 Sign: the bedside behaviours that indicate it.
- inhibited by (BCSOR:111) BCSO:0355 Resource-deprivation injury: cerebral hypoperfusion and hypoxia.
- has counterexample (BCSOR:067) BCSO:0212 Counterexample: cognitive motor dissociation.

## 7. Domain profile bindings
Not warranted: no clean external code identifies awareness as a capacity; terminologies code the disorders of consciousness and scale scores, which belong to the assessment and condition classes.

## 8. Physiological exemplar
The minimally conscious state is defined by limited but clearly discernible evidence of self or environmental awareness, shown by reproducible behaviours such as simple command following, intelligible verbalization or purposeful behaviour [S1, high]. The vegetative state, renamed unresponsive wakefulness syndrome, has eye opening and sleep-wake cycles without such behaviours [S2, high]. The Coma Recovery Scale-Revised operationalizes these behaviours in auditory, visual, motor, oromotor, communication and arousal subscales [S3, high]. Haemorrhage exemplar: in the ATLS classification, mental status moves from slightly anxious in class I to confused and lethargic in class IV haemorrhage, as cerebral perfusion fails [S4, moderate].

## 9. Failure and pathophysiology
Loss: diffuse cortical or thalamic injury, hypoxic-ischaemic injury after cardiac arrest, cerebral hypoperfusion in shock, sedative drugs, metabolic encephalopathy. Reasoning failures: about 41 percent of patients diagnosed by clinical consensus as vegetative were found minimally conscious on standardized CRS-R assessment [S5, high], so absence of observed responses was wrongly read as absence of awareness (A12). Some behaviourally unresponsive patients modulate brain activity to commands on functional imaging [S6, high] [S7, high]; in acute brain injury, EEG detected such activation in about 15 percent of unresponsive patients [S8, moderate].

## 10. Observables and measurement
CRS-R total score (0 to 23) and subscale behaviours, with repeated examinations because responses fluctuate [S3, high] [S9, high]; Glasgow Coma Scale verbal and motor components as a coarse screen [S10, high]; command-following paradigms on functional MRI or EEG where behaviour is uninformative [S7, high]. Procedure matters: a single examination under sedation can misclassify (A44). [S5, high]

## 11. Temporal behaviour
Awareness fluctuates over hours in disorders of consciousness and in delirium, so assessment is repeated [S9, high]. After traumatic brain injury, recovery of awareness may occur months after injury; the guideline drops the term permanent vegetative state and uses chronic, because late recovery occurs [S9, high]. In shock, mental status changes as perfusion falls and can recover within minutes of restored perfusion. [authoring judgment]

## 12. Clinical reasoning use
Question: does this patient process self or environment, shown by reproducible purposeful responses, and how confident is that judgement? It drives prognosis, rehabilitation access and decisions about life-sustaining treatment. Ignoring the operational criteria, or collapsing "not shown" into "absent", produces misdiagnosis of minimally conscious patients as vegetative [S5, high] and premature withdrawal decisions [S9, high].

## 13. Intervention and pharmacological evidence
- Amantadine 100 to 200 mg twice daily for 4 weeks accelerated functional recovery during treatment in patients 4 to 16 weeks after traumatic brain injury in vegetative or minimally conscious state [Evidence: RCT] [S11, high]; the practice guideline recommends prescribing it in that group [Evidence: guideline] [S9, high].
- The guideline recommends serial standardized assessment by experienced clinicians and treating confounders (sedation, infection) before concluding on the level of awareness [Evidence: guideline] [S9, high].

## 14. Non-biological realization
A running system whose responses are correct and specific to its inputs, as opposed to one that is merely alive: a service that answers health checks (liveness, the analogue of arousal) while returning wrong or generic results (no stimulus-specific processing). Mapping kind: analogy; TM0. It carries no claim about machine consciousness, as the class itself makes none. [authoring judgment]

## 15. Mathematical representation
A latent binary or graded capacity Aw ∈ {absent, present} (or levels) inferred from trial data: for command c, hits h_c out of n_c trials; awareness is indicated when h_c/n_c exceeds the rate expected from spontaneous movement p_0, for example a one-sided binomial test P(H ≥ h_c given p_0) < α. Posterior P(Aw = present given assessments) combines repeated examinations; a result is UNTESTABLE when arousal or motor output is insufficient. CRS-R total = Σ subscale scores, 0 to 23 [S3, high].

## 16. Parameters and ranges
- CRS-R total score range | CRS_R | 0 to 23 | points | [S3, high]
- proportion of clinically diagnosed vegetative patients found minimally conscious on CRS-R | p_misdx | about 41 | percent | [S5, high]
- amantadine dose tested after traumatic brain injury | D_amant | 100 to 200 twice daily | mg per dose | [S11, high]

## 17. Computational realization
An `AwarenessAssessment`: subject, procedure, time, arousal, trial-level responses, confounders, result with confidence. RT05 (semantic validator) refuses a result of "absent" when confounders are unaddressed and returns "not shown" instead (A12). RT11 (monitor) schedules repeated assessment. RT07 (reasoning engine) carries the result into prognosis and decision-making capacity with its uncertainty. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: decisions that depend on a patient's ability to participate must read the latest awareness assessment with its time and procedure.

## 19. Executable check
Given an instance, verify procedure, time, arousal level and trial counts. It refuses "awareness absent" from a single examination or under unaddressed sedation, refuses a reflexive response counted as purposeful, and returns UNKNOWN (not "absent") when arousal or motor output make the test uninformative.

## 20. Falsifier
If standardized repeated CRS-R examination found no more minimally conscious patients than consensus diagnosis in comparable cohorts, the record's claim that unstandardized assessment misses awareness would be wrong; if command-following on imaging never coincided with later behavioural recovery or other evidence of processing, the counterexample link would be weakened.

## 21. Competency questions
- Has this patient shown reproducible, purposeful, stimulus-specific responses, on which assessment and when?
- Is a negative result informative, or confounded by sedation, arousal or motor deficit?
- Has awareness changed since the last assessment?

## 22. Axiom bindings
- A03 Observation-state separation: observed responses indicate the capacity; their absence is not the capacity's absence.
- A12 Uncertainty explicitness: "not shown" and "untestable" must not be collapsed into "absent".
- A44 Procedure dependence: the result depends on the assessment procedure, its repetition and the confounders present.

## 23. Source register
- S1: Giacino JT et al., 2002, The minimally conscious state: definition and diagnostic criteria, Neurology 58(3):349 to 353.
- S2: Laureys S et al., 2010, Unresponsive wakefulness syndrome: a new name for the vegetative state or apallic syndrome, BMC Medicine 8:68.
- S3: Giacino JT, Kalmar K and Whyte J, 2004, The JFK Coma Recovery Scale-Revised: measurement characteristics and diagnostic utility, Archives of Physical Medicine and Rehabilitation 85(12):2020 to 2029.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, chapter on shock (edition and page to confirm).
- S5: Schnakers C et al., 2009, Diagnostic accuracy of the vegetative and minimally conscious state: clinical consensus versus standardized neurobehavioral assessment, BMC Neurology 9:35.
- S6: Owen AM et al., 2006, Detecting awareness in the vegetative state, Science 313(5792):1402.
- S7: Monti MM et al., 2010, Willful modulation of brain activity in disorders of consciousness, New England Journal of Medicine 362(7):579 to 589.
- S8: Claassen J et al., 2019, Detection of brain activation in unresponsive patients with acute brain injury, New England Journal of Medicine 380(26):2497 to 2505.
- S9: Giacino JT et al., 2018, Practice guideline update recommendations summary: disorders of consciousness, Neurology 91(10):450 to 460.
- S10: Teasdale G and Jennett B, 1974, Assessment of coma and impaired consciousness: a practical scale, Lancet 2(7872):81 to 84.
- S11: Giacino JT et al., 2012, Placebo-controlled trial of amantadine for severe traumatic brain injury, New England Journal of Medicine 366(9):819 to 826.

## 24. Known gaps and limitations
- Release finding: the definition is an operational, behaviour-based capacity, yet the class also counts as present in cognitive motor dissociation, where behaviour is absent; the record treats imaging evidence as a counterexample bounding the definition (BCSOR:067) rather than as a second criterion. A profile could add "or validated non-behavioural command following".
- The ATLS mental-status gradient is cited from a closed manual (S4) and could not be checked page by page here.
- Relation wished: "requires / required by" for a capacity that requires another (awareness requires arousal); coupled to (BCSOR:097) is weaker.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
