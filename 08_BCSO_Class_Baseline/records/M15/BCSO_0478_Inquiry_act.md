---
id: BCSO:0478
label: Inquiry act
module: M15
parent: BCSO:0236
constraints: A03, A41, A44, A13
predicates: none
links:
  - BCSOR:074 BCSO:0190 | observes: symptoms and experienced states are acquired by questioning and by no other procedure
  - BCSOR:075 BCSO:0096 | has result: the answer becomes an observation record whose informant is part of the record
  - BCSOR:076 BCSO:0244 | uses procedure: open, structured or instrument-based questioning, each with different error properties
  - BCSOR:031 BCSO:0109 | has provenance: who was asked, by whom, when and through what channel is provenance, not metadata (A13)
  - BCSOR:025 BCSO:0131 | contributes to: the question to ask next is chosen by the information it would add
  - BCSOR:102 BCSO:0102 | indicator of: informant reliability is a determinant of the evidence quality of everything obtained this way
---
# BCSO:0478 Inquiry act

## 1. Identity
ID BCSO:0478, label Inquiry act, module M15 Measurement, Quantity & Data Semantics, release parent BCSO:0236 Observation act, tier 3.
Release definition (RC-3.0 draft): "An observation act that acquires information by questioning an informant about experienced states, past events, exposures or context, with the informant's reliability recorded."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: an act of observation whose instrument is a question and whose transducer is another person. Parent Observation act BCSO:0236 fits, and filing history-taking here rather than in the clinical modules is the substantive move the class makes: a history is measurement, with a procedure, an error structure and a provenance, and not a narrative preamble to measurement [S1, high]. [authoring judgment]

## 3. Scope and distinctions
An instance names the informant, the questioner, the questions, the channel, the time, and the resulting record. Instances: history-taking from a patient; collateral history from a relative, a carer or a paramedic; a structured instrument such as a symptom questionnaire or a patient-reported outcome measure; an occupational or exposure history; and a request to another agent or to a record system in the computational case.
- Observation act BCSO:0236: the parent. The subclass is marked by the informant: the quantity is reported, not read off an instrument.
- Measurement act BCSO:0237: an act producing a quantity on a scale. An inquiry act may produce one, as with a numeric pain or distress score, but typically produces a categorical or narrative result.
- Observation record BCSO:0096 and Self-reported outcome BCSO:0369: the results. A03 and A41 keep the act and the record apart, which matters here because an answer is often treated as the state it reports.
- Symptom BCSO:0190: the finding type obtainable only this way; this is the class's strongest claim to exist, since no other observation act can reach an experienced state.
- Sign BCSO:0189: obtained by examination or instrument instead.
- Measurement procedure BCSO:0244: the question set and its administration, which is the procedure in A44's sense, and changing it changes the answer.
- Assessment BCSO:0187 and Diagnostic test BCSO:0119: larger processes that contain inquiry acts.
- Consent BCSO:0444 is not an inquiry act: asking for a decision is a governance act, while asking about an experience is an observation. The distinction matters because the two have different error models and different obligations.

## 4. Necessary conditions
- An informant capable of reporting, and a questioner.
- A question or question set, which is the instrument (remove the question and nothing was acquired by inquiry).
- A subject matter that is an experienced state, a past event, an exposure or a context, that is, something the informant has access to and the questioner does not.
- A recorded informant identity and relation to the subject, since the release definition makes reliability part of the act.
- A time index: both the time of asking and the time the report refers to, which are different and are routinely conflated (A02).

## 5. Required attributes
- `informant_ref` with relation to the subject (self, proxy, professional, record), `questioner_ref`, `question_set_ref` or instrument with version, `channel` (face to face, telephone, written, interpreted), `time_of_act` and `reference_period` of the content, `reliability_assessment` with its basis, `language` and interpretation used, `result_record_ref`, `missingness` where a question was not answerable (BCSO:0105).

## 6. Connections
- is_a BCSO:0236 Observation act (frozen parent, M15).
- observes (BCSOR:074) BCSO:0190 Symptom: experienced states are reachable by no other observation act, which is this class's principal justification.
- has result (BCSOR:075) BCSO:0096 Observation record: the answer is a record, distinct from the state it reports (A03, A41).
- uses procedure (BCSOR:076) BCSO:0244 Measurement procedure: the question set and its administration, whose variation changes the result (A44).
- has provenance (BCSOR:031) BCSO:0109 Provenance record: informant, questioner, channel, language and time are provenance for every downstream inference (A13).
- contributes to (BCSOR:025) BCSO:0131 Information gain: in a hypothesis-driven episode the next question is selected for what it would discriminate.
- indicator of (BCSOR:102) BCSO:0102 Evidence quality: the informant's reliability propagates into the quality of everything the inquiry produced.
- Incoming: Hypothetico-deductive reasoning BCSO:0398 in M08 uses it to check derived predictions; Presenting problem BCSO:0393 is usually established by it; Measurement reliability BCSO:0475 applies to the instrument-based forms.

## 7. Domain profile bindings
A profile can bind structured instruments as measurement procedures with their own identifiers, and informant relation as a coded value set; the act itself is a general observation act and needs no separate code, while the specific questionnaires do. This record names no code values, as the author could not verify specific identifiers in this session [authoring judgment].

## 8. Physiological exemplar
Not warranted: an inquiry act is an observation process rather than a physiological entity, and the exemplar content of the class is in fields 9, 10 and 12.

## 9. Failure and pathophysiology
The error structure is specific to the transducer being a person. Recall error and recall bias: reports of past events and exposures degrade with time and differ systematically between those with and without the outcome, which is the standard limitation of retrospective exposure histories [S4, moderate]. Informant effects: proxy reports differ systematically from self-reports, generally agreeing better for observable function than for internal states such as pain, mood or fatigue [S5, moderate]. Question effects: wording, order, response options and whether the question is asked openly or as a checklist change the answer, which is why A44 applies with full force here [S3, moderate]. Channel and language effects, including interpretation. Capacity and willingness: an informant may be unable or unwilling to report, which produces structured missingness rather than noise [S5, moderate]. In the running exemplar these failures are not minor: mechanism of injury, time of onset, anticoagulant use and last oral intake are all obtained only by inquiry, from a patient who may be confused or from a paramedic whose own source was a bystander, and a haemorrhage history with an unrecorded informant chain is weak evidence presented as fact [authoring judgment].

## 10. Observables and measurement
What is observed is the informant's report, which stands in a declared relation to the state of interest: never identical to it (A03). Properties to record are the instrument and version, the reference period, the response format, the completeness, and where available the instrument's reliability and validity in the population used [S3, moderate] [S5, moderate]. Classic studies of the diagnostic contribution of history-taking found that the history alone yielded the eventual diagnosis in roughly three quarters of medical outpatients, which is the quantitative case for treating it as a measurement procedure with quality requirements rather than as preamble [S2, moderate] [S6, moderate].

## 11. Temporal behaviour
Two clocks, which must not be merged: the time of the act and the reference period of its content, which may be the present moment, the last week, or a decade ago. Accuracy falls with the distance between them, and the acceptable distance depends on what is asked: current pain is reportable now, a medication list is reportable with moderate accuracy, and the date of an exposure twenty years ago is not [S4, moderate]. Repeat inquiry is not a repeat measurement in the usual sense, since answering once changes later answers.

## 12. Clinical reasoning use
Question: what is known only because somebody said so, who said it, and how good is that? The error from ignoring the class is the laundered history, in which a statement enters the record without its informant and is then treated as established; the release row's why_needed, that history-taking is information acquisition and that the informant changes evidence quality, holds and is the main reason to have the class [S1, high]. The practical consequence is that a record must be able to answer "who told us this" for every reported item, and that an inference resting on an unattributed report is weaker than it appears.

## 13. Intervention and pharmacological evidence
Not warranted: an inquiry act is an observation process with no intervention or pharmacological content; the medication and exposure histories it produces feed the pharmacological reasoning that other classes carry.

## 14. Non-biological realization
Active querying of a user, another agent or a log store, and clarifying-question selection in an assistant, as the release row's translation note has it. The structure transfers well, including its error model: the informant may be unreliable or may not know, the question's wording changes the answer, and the answer must be recorded with its source rather than absorbed into the agent's own state. The agent case adds a failure the clinical case mostly lacks, an informant who produces a confident answer with no underlying knowledge, which is the strongest reason to keep informant and content separate in the record [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A measurement model with an informant layer: the reported value R = g(X, informant, question, channel, Δt) + ε, where X is the state of interest, Δt the recall interval, and the error term has a systematic component that depends on the informant's relation to the subject and on the outcome, which is what makes recall bias differential rather than random [S4, moderate]. For question selection, the same expected-information-gain criterion as in BCSO:0398 applies, with the candidate action being a question: choose the question maximizing the expected reduction in entropy over the differential, subject to the cost and acceptability of asking [authoring judgment]. Reliability for instrument-based forms is an intraclass correlation or kappa between repeated administrations or between raters, which is a property of instrument and population jointly, not of the instrument alone (A45) [S3, moderate].

## 16. Parameters and ranges
- share of diagnoses attributable to the history alone in the referenced outpatient studies | f_history_dx | about 75 to 80 | percent of cases | [S6, moderate]
- recall interval, the distance between the act and the period it asks about | dt_recall | from minutes to decades, declared per question | days | [S4, moderate]
- informant relations distinguished in the record | n_informant_types | 4 (self, proxy, professional, record) | count | [authoring judgment]
- agreement between self and proxy report, higher for observable function than for internal states | kappa_proxy | varies by domain; no single value is defensible | dimensionless | [S5, moderate]

## 17. Computational realization
An `InquiryAct` record: informant with relation, questioner, question set and version, channel, language, time of act, reference period, result reference, reliability assessment, missingness. RT04 (type and unit checker) refuses a reported quantity without its instrument and reference period; RT05 (semantic validator) refuses a clinical assertion derived from an inquiry act whose informant is unrecorded, and refuses to treat an answer as the state it reports (A03, A41); RT06 (provenance recorder) keeps the informant chain, including the paramedic-from-bystander case, so that a later reviewer can see how far the claim is from the event (A13); RT08 (planner) selects the next question by information gain subject to acceptability. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, although informant reliability bears directly on P006 EvidenceSufficient through the provenance and uncertainty policy it names.

## 19. Executable check
`inquiry_record_valid(record)` refuses a record with no informant or no informant relation, refuses one whose reference period is absent where the content is historical, refuses to merge self-reported and proxy-reported values of the same item into one series without a declared conversion, refuses an instrument-based score without instrument version, and refuses to promote a report to a state assertion without a declared inference step.

## 20. Falsifier
If recorded histories obtained from proxies agreed with self-reports as closely for internal states such as pain and mood as for observable function, the informant-dependence this record builds on would be overstated for those items. If diagnoses in general medical outpatients were established by examination and investigation largely independently of the history, the measurement status this class claims for history-taking would rest on much less than field 10 asserts.

## 21. Competency questions
- Who reported this, in what relation to the patient, and when?
- What period does the report refer to, and is that distance compatible with accurate recall?
- Which question would most change the differential, and is it acceptable to ask it?

## 22. Axiom bindings
- A03 Observation-state separation: a report is not the state it reports, which is this class's central discipline.
- A41 Observation act/result separation: the asking and the recorded answer are separate objects, as for any observation act.
- A44 Procedure dependence: the question set, its order and its response options are preserved, because they change the result.
- A13 Provenance requirement: informant, questioner, channel and time are the provenance a high-consequence inference from a report needs.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0478.
- S2: Hampton JR, Harrison MJ, Mitchell JR, Prichard JS and Seymour C, 1975, Relative contributions of history-taking, physical examination, and laboratory investigation to diagnosis and management of medical outpatients, BMJ 2(5969):486 to 489.
- S3: Streiner DL, Norman GR and Cairney J, 2015, Health Measurement Scales: A Practical Guide to Their Development and Use, 5th edition, Oxford University Press; chapters on question wording and reliability, page to confirm.
- S4: Coughlin SS, 1990, Recall bias in epidemiologic studies, Journal of Clinical Epidemiology 43(1):87 to 91.
- S5: US Food and Drug Administration, 2009, Patient-reported outcome measures: use in medical product development to support labeling claims, guidance for industry; section on proxy report, page to confirm.
- S6: Peterson MC, Holbrook JH, Von Hales D, Smith NL and Staker LV, 1992, Contributions of the history, physical examination, and laboratory investigation in making medical diagnoses, Western Journal of Medicine 156(2):163 to 165.

## 24. Known gaps and limitations
Release finding: the definition requires that the informant's reliability be recorded but says nothing about how, and reliability here is not one quantity: it combines the informant's access to the facts, their capacity, their incentive and the instrument's measurement reliability, which have different remedies. Field 5 carries it as an assessment with a declared basis rather than as a score. Release finding: the definition does not distinguish the time of the act from the reference period of its content, which is the most common error in records of this kind; field 4 adds both. Release finding: the class is in M15 while Symptom BCSO:0190 and Presenting problem BCSO:0393 are in M12 and M08, so the act and the things it produces are three modules apart; this is defensible but makes the history-taking story hard to find. Release finding: asking a patient for a decision, as in consent, is not covered and should not be, but nothing in the release records the boundary; field 3 states it. The two classic studies of the history's diagnostic contribution are cited for figures of the same order from different settings and eras, and neither was opened in this session, so the field 16 range is given as approximate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
