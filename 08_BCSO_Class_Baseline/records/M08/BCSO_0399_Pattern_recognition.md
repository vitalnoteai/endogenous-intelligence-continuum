---
id: BCSO:0399
label: Pattern recognition
module: M08
parent: BCSO:0389
constraints: A09, A11, A30, A39
predicates: none
links:
  - BCSOR:105 BCSO:0393 | triggered by: the features of the presenting problem trigger retrieval of a stored condition schema
  - BCSOR:034 BCSO:0113 | updates belief in: the retrieved hypothesis enters the differential already carrying high confidence
  - BCSOR:027 BCSO:0385 | moderated by: availability, representativeness and anchoring act on what is retrieved and how firmly it is held
  - BCSOR:024 BCSO:0388 | causes: premature closure after a fast match is one route to diagnostic error, under the model named in field 9
  - BCSOR:097 BCSO:0398 | coupled to: clinicians move between retrieval and deliberate testing within one episode
  - BCSOR:018 BCSO:0386 | constrained by: only conditions for which a schema or exemplar has been stored can be recognized
---
# BCSO:0399 Pattern recognition

## 1. Identity
ID BCSO:0399, label Pattern recognition, module M08 Diagnostic Reasoning, release parent BCSO:0389 Diagnostic reasoning mode, tier 3.
Release definition (RC-3.0 draft): "A diagnostic reasoning mode in which a hypothesis is retrieved directly by matching the presentation to a stored condition schema or exemplar."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process type: one way an inference episode can run. Parent Diagnostic reasoning mode BCSO:0389 fits. The class is about retrieval, which is why the stored representation it draws on, Condition schema BCSO:0386, is a separate class: the schema is the content, this is the act. [authoring judgment]

## 3. Scope and distinctions
An instance is an episode, or part of one, in which a diagnosis was available to the reasoner before deliberate hypothesis testing began, by similarity to stored cases or schemas. Both representations are supported by evidence and neither excludes the other: experts appear to use abstracted schemas and remembered individual exemplars together, and non-analytic similarity-based reasoning contributes to expert accuracy rather than detracting from it [S2, moderate] [S3, moderate].
- Diagnostic reasoning mode BCSO:0389: the parent; this is one of its values.
- Hypothetico-deductive reasoning BCSO:0398: the sibling. The separating test is whether the hypothesis was retrieved whole from similarity or constructed and then checked.
- Condition schema BCSO:0386: the stored representation retrieved. Without a schema there is nothing to match, which is why knowledge deficits and not only biases cause errors in this mode [S5, moderate].
- Cognitive bias BCSO:0385: a systematic distortion. Biases operate in this mode conspicuously but are not confined to it, and attributing error to fast thinking alone is not supported [S4, moderate] [S5, moderate].
- Red flag BCSO:0379 and Can't-miss hypothesis BCSO:0383: safety constructs that exist partly to interrupt this mode, by forcing a check the match itself would not prompt.
- Prediction model BCSO:0376 and Discrimination BCSO:0390: a statistical classifier is the formal analogue, not an instance; the class is about the reasoner's retrieval, and conflating them would make every model use a reasoning mode.
- Triage BCSO:0380: an assessment process that relies heavily on this mode under time pressure, which is where its error profile matters most.

## 4. Necessary conditions
- A stored schema or set of exemplars for the condition, acquired from experience or training.
- A presentation whose features are matched against that store.
- A hypothesis available to the reasoner without an intervening derivation step (remove this and the mode is deliberate reasoning that happens to be fast).
- Experience dependence: the mode is unavailable for a condition the reasoner has never encountered or studied, which is the sharpest contrast with the deliberate mode.

## 5. Required attributes
- `episode_ref`, `retrieved_hypothesis` with time (A02), `matching_features[]`, `discrepant_features[]` deliberately noted, `confidence_at_retrieval`, `verification_performed` flag, `switch_to_analytic` event if any, `agent_ref`, `experience_context` (the reasoner's exposure to the condition).

## 6. Connections
- is_a BCSO:0389 Diagnostic reasoning mode (release parent, M08).
- triggered by (BCSOR:105) BCSO:0393 Presenting problem: the presentation's features are what initiate retrieval.
- updates belief in (BCSOR:034) BCSO:0113 Hypothesis: the retrieved candidate enters the differential already weighted, which is the mode's speed and its danger.
- moderated by (BCSOR:027) BCSO:0385 Cognitive bias: availability and representativeness act on what is retrieved; anchoring acts on how firmly it is held.
- causes (BCSOR:024) BCSO:0388 Diagnostic error: asserted under the premature-closure model named in field 9, and only as one route among several (A09, A14).
- coupled to (BCSOR:097) BCSO:0398 Hypothetico-deductive reasoning: the modes alternate, and the trigger to switch is itself worth recording.
- constrained by (BCSOR:018) BCSO:0386 Condition schema: the store bounds what can be recognized, so absence of a schema produces failure to consider rather than a wrong match.
- Incoming: Differential set BCSO:0115 is what a retrieved hypothesis joins; Independent reassessment BCSO:0391 exists partly to defeat an anchored match; Red flag BCSO:0379 interrupts it deliberately.

## 7. Domain profile bindings
Not warranted: a reasoning mode is a description of how inference ran and has no terminology code; a profile may record the mode on an episode as structured metadata for audit.

## 8. Physiological exemplar
A patient arrives pale, cold and tachycardic after a high-energy road collision, and the receiving clinician has "haemorrhagic shock" before any measurement, because the presentation matches a stored pattern. That retrieval is correct and useful: it starts transfusion and haemorrhage control minutes earlier than a derivation from first principles would [authoring judgment]. The same mode produces the characteristic error of the running exemplar, in the other direction: a young patient with a normal blood pressure and a heart rate of 105 does not match the stored pattern of shock, so the match fails and compensated class II haemorrhage is missed, while a falling heart rate during phase II decompensation can even be read as improvement [S6, moderate] [authoring judgment]. The mode cannot represent a presentation that the schema does not contain, which is why the compensated patient is the standing test case for it.

## 9. Failure and pathophysiology
The error profile is specific. Premature closure: the retrieved diagnosis is accepted and the differential is never opened, which is among the most frequently identified contributors in reviews of diagnostic error [S5, moderate] [S7, moderate]. Availability: a recently or vividly encountered condition is retrieved preferentially, an effect demonstrated experimentally in residents, whose accuracy on later cases fell after exposure to similar-looking ones, and was partly recovered by deliberate reflection [S4, moderate]. Failure to consider: the condition has no schema, so nothing is retrieved and the differential never includes it; this is a knowledge deficit, not a bias, and the two require different remedies [S5, moderate]. The literature does not support the simple claim that fast recognition is the dominant cause of error: controlled comparisons of fast and reflective reasoning found no consistent accuracy difference, and knowledge deficits are at least as important [S4, moderate] [S5, moderate]. This record therefore asserts the error route in field 6 only under the premature-closure model and not as a general property of the mode (A39).

## 10. Observables and measurement
Observable in an episode as time to first stated diagnosis, the features cited as matching, whether discrepant features were noted, confidence at retrieval against final accuracy, and whether verification occurred. Experimentally, response time, the effect of instructed reflection, and the effect of prior exposure to similar cases are the established manipulations [S3, moderate] [S4, moderate].

## 11. Temporal behaviour
Retrieval is effectively immediate, within seconds of the presentation and before systematic data collection; its influence persists through the episode as an anchor, so the time at which the first hypothesis appeared is a useful audit field [S2, moderate] [S3, moderate]. Expertise changes the time course rather than the mode: with more stored cases the match becomes faster and more often correct, which is why the mode's reliability is a property of the reasoner and the condition, not of the mode [S3, moderate].

## 12. Clinical reasoning use
Question: what does this presentation look like, and what else looks like it? The first half is the mode's contribution and is indispensable under time pressure; the second half is what must be added deliberately, because the match itself does not generate alternatives. The error from ignoring the class is designing workflows as though every diagnosis were derived, with no interruption built in for the anchored match; the error from distrusting it is slowing emergency care for a deliberation that adds no accuracy [S1, high] [S4, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: a reasoning mode is not an intervention and has no pharmacological content; the evidence about reflection and debiasing is cited in fields 9 and 12 where it belongs.

## 14. Non-biological realization
Nearest-neighbour or learned feed-forward classification and cached retrieval, as the release row's translation note has it: a model that maps features to a label in one pass, or a lookup that returns a previously seen case. The correspondence is close enough to be useful and carries the same two limits, that performance is bounded by what is in the store and that confidence at retrieval is not calibrated to correctness unless it has been made so [S1, high]. Mapping kind: functional; TM0, because nothing about human retrieval transfers as evidence to the model case or back. [authoring judgment]

## 15. Mathematical representation
Similarity-based retrieval over a stored set: for presentation x and stored exemplars {(x_j, y_j)}, the retrieved hypothesis is argmax_h Σ_{j : y_j = h} k(x, x_j) for a similarity kernel k, which is the exemplar reading; the schema reading replaces the exemplar set with a prototype per condition, argmax_h k(x, μ_h). Both give a hypothesis with no explicit likelihood, which is the formal difference from BCSO:0398: there is no p(e | h) derived before the evidence, so the belief is not updatable by the same machinery until the retrieved candidate is turned into a hypothesis to be tested [authoring judgment]. Availability is the kernel weighted by recency, k'(x, x_j) = k(x, x_j)·w(t − t_j) with w decreasing in elapsed time, which reproduces the experimental finding that recent similar cases distort later judgments [S4, moderate].

## 16. Parameters and ranges
- time from presentation to first retrieved hypothesis | t_retrieval | seconds, before systematic data collection | s | [S2, moderate]
- recency weighting of stored exemplars, the formal account of availability | w_recency | decreasing function of time since the exemplar | dimensionless | [authoring judgment]
- relation between retrieval confidence and accuracy | calibration_retrieval | not assumed; must be measured per reasoner and condition | dimensionless | [S4, moderate]
- effect of instructed reflection on accuracy in the referenced controlled trials | d_reflection | no consistent advantage found | accuracy difference | [S4, moderate]

## 17. Computational realization
An episode annotation plus a safeguard: a `RetrievedHypothesis` with its time, matching features and confidence, and a differential manager that refuses to treat it as the differential. RT07 (differential manager) adds the mandatory alternatives for the retrieved condition's presentation and keeps them representable until excluded (A11); RT05 (semantic validator) refuses an episode record whose only hypothesis was retrieved and never verified against a discrepant feature; RT09 (assurance kernel) requires red-flag checks regardless of the match, since the match cannot raise what it does not contain; RT12 records time to first hypothesis and confidence at retrieval for audit of anchoring (A26). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, though an unverified retrieved hypothesis is a common reason P006 EvidenceSufficient should be FALSE for a consequence-bearing use.

## 19. Executable check
`recognition_episode_valid(episode)` refuses an episode in which the retrieved hypothesis is the only member of the differential, refuses closure when discrepant features were recorded but not addressed, refuses to accept retrieval confidence as a calibrated probability in a decision that reads a threshold, and refuses to mark red-flag screening as complete merely because the retrieved condition does not call for it.

## 20. Falsifier
If experienced clinicians' fast retrieved diagnoses were systematically less accurate than their own deliberately derived ones on matched cases, the record's refusal to treat this mode as the inferior one would be wrong; the controlled comparisons available found no such consistent difference, which is why the claim is stated that way [S4, moderate] [S5, moderate]. Conversely, if prior exposure to similar-looking cases did not distort subsequent diagnoses, the availability account in field 15 would be refuted.

## 21. Competency questions
- What was the first diagnosis available to the reasoner, and when?
- What else presents this way, and was any of it excluded?
- Were there features the retrieved diagnosis does not explain, and what was done about them?

## 22. Axiom bindings
- A09 Many-to-many manifestation: a matched presentation may arise from several mechanisms, so a match is not an exclusion of the others.
- A11 Differential preservation: a retrieved hypothesis does not close the differential; alternatives stay representable until excluded.
- A30 Counterexample obligation: the record names the observation that would overturn its stance on this mode's accuracy.
- A39 Model-error allowance: the premature-closure account is one model of how this mode fails, not an established general cause of diagnostic error.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0399.
- S2: Elstein AS, Shulman LS and Sprafka SA, 1978, Medical Problem Solving: An Analysis of Clinical Reasoning, Harvard University Press, Cambridge MA; page to confirm.
- S3: Norman GR and Brooks LR, 1997, The non-analytical basis of clinical reasoning, Advances in Health Sciences Education 2(2):173 to 184.
- S4: Mamede S, van Gog T, van den Berge K, Rikers RMJP, van Saase JLCM, van Guldener C and Schmidt HG, 2010, Effect of availability bias and reflective reasoning on diagnostic accuracy among internal medicine residents, JAMA 304(11):1198 to 1203.
- S5: Norman GR, Monteiro SD, Sherbino J, Ilgen JS, Schmidt HG and Mamede S, 2017, The causes of errors in clinical reasoning: cognitive biases, knowledge deficits, and dual process thinking, Academic Medicine 92(1):23 to 30.
- S6: American College of Surgeons Committee on Trauma, Advanced Trauma Life Support student course manual, classification of haemorrhage and the physiology of compensation; edition and page to confirm.
- S7: Graber ML, Franklin N and Gordon R, 2005, Diagnostic error in internal medicine, Archives of Internal Medicine 165(13):1493 to 1499.

## 24. Known gaps and limitations
Release finding: the release row's why_needed says this mode is "prone to specific biases", which overstates what the evidence supports; biases operate in deliberate reasoning too, and knowledge deficits account for at least as much diagnostic error, so the record carries the error link only under a declared model (A39). Release finding: the definition offers "schema or exemplar" as alternatives without saying that both are supported and that nothing in the class depends on choosing between them; field 3 makes that explicit. Release finding: this class and Hypothetico-deductive reasoning BCSO:0398 both describe parts of a single episode, and the release provides no way to say that an episode ran in both; BCSOR:097 coupled to is used as the nearest fit, and a relation for "alternates with" or a mode-fraction attribute would serve better. The ATLS manual is cited for the compensation physiology without opening it, as the brief requires, so its edition and page are unconfirmed.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
