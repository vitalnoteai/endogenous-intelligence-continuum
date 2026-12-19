---
id: BCSO:0308
label: Cognitive function
module: M02
parent: BCSO:0013
constraints: A01, A03, A45, A53
predicates: none
links:
  - BCSOR:005 BCSO:0014 | realized in: a cognitive function is realized in information-processing processes such as encoding, retrieval and deliberation
  - BCSOR:001 BCSO:0668 | has part: attention is one component cognitive function within the set
  - BCSOR:018 BCSO:0630 | constrained by: arousal state sets a ceiling on every cognitive function
  - BCSOR:027 BCSO:0333 | moderated by: fatigue lowers achieved performance of the function without abolishing the capacity
  - BCSOR:028 BCSO:0775 | manifests as: loss of a cognitive function manifests as a cognitive impairment
  - BCSOR:102 BCSO:0099 | indicated by: test scores and bedside instruments stand in for the function, which is not observed directly
---
# BCSO:0308 Cognitive function

## 1. Identity
ID BCSO:0308, label Cognitive function, module M02 Function & State, release parent BCSO:0013 Function, tier 2.
Release definition (RC-3.0 draft): "A function realized by acquiring, transforming, storing, retrieving or using information to guide behaviour, e.g. perceiving, learning, remembering, attending, deciding."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A function, that is a realizable disposition of a system to produce a process of a certain kind, consistent with the release parent Function BCSO:0013. It is not the process (which is Process BCSO:0014), not the achieved level (Functional performance BCSO:0025), and not the measured score (Indicator BCSO:0099). [authoring judgment]

## 3. Scope and distinctions
An instance names the bearer (a person, or a declared information-processing system), the domain (attention, memory, language, executive control, visuospatial processing, social cognition), the reference against which it is judged, and the processes that realize it. Perceiving, learning, remembering, attending and deciding are instances by definition.
- Function BCSO:0013: the parent. Cognitive function is the subset whose realization consists in information handling that guides behaviour; a pump function is not cognitive even though it is regulated.
- Functional performance BCSO:0025: the level achieved on an occasion. A fatigued or sedated person can have intact cognitive function and poor performance, which is the separating test.
- Impairment BCSO:0775 (M26): the deficit state. The function is what is impaired; the impairment is not the function.
- Learning BCSO:0672 and Attention BCSO:0668 (M23): particular cognitive functions with their own records; this class is the hook they hang from, and M23 carries the mechanism.
- Cognitive bias BCSO:0385 (M08): a systematic departure of a reasoning process, not a function class.
- Awareness BCSO:0681 and Arousal state BCSO:0630: level of consciousness, a precondition rather than a cognitive function; delirium changes both and that is why the two are separated.

## 4. Necessary conditions
- A bearer with an information-handling capability: remove the capability and the attribution is empty.
- Behaviour-guiding use: a transformation of information that cannot influence behaviour or report is not a cognitive function under this definition.
- A declared reference (age, education, premorbid level or specification) against which the function is judged, otherwise "impaired" has no meaning (A45).
- Realizability in a nameable process, so the attribution can be tested (A03 keeps the test distinct from the function).

## 5. Required attributes
- `bearer_ref`, `domain` (attention, memory, executive, language, visuospatial, social), `reference_basis` (normative sample, premorbid estimate or specification), `assessment_refs[]`, `state_dependencies` (arousal, sedation, pain, fatigue), `scale` (A53: person-level unless declared otherwise), `time` (A01, A02 inherited through System state).

## 6. Connections
- is_a BCSO:0013 Function (release parent).
- realized in (BCSOR:005) BCSO:0014 Process: encoding, retrieval and deliberation processes realize it.
- has part (BCSOR:001) BCSO:0668 Attention: attention is a constituent cognitive function, and its M23 record carries the mechanism.
- constrained by (BCSOR:018) BCSO:0630 Arousal state: an unarousable patient cannot demonstrate any cognitive function, so arousal is assessed first.
- moderated by (BCSOR:027) BCSO:0333 Fatigue: fatigue changes measured performance at constant underlying capacity.
- manifests as (BCSOR:028) BCSO:0775 Impairment: the functional loss appears as a named impairment in the functioning vocabulary.
- indicated by (BCSOR:102) BCSO:0099 Indicator: scores such as the MMSE or a CAM assessment are indicators, not the function itself (A03).
- Incoming: Delirium and dementia reasoning in M06 and M08 treats this class as the function that is lost; Fatigue BCSO:0333 and Arousal state BCSO:0630 modulate it.

## 7. Domain profile bindings
In a clinical profile, SNOMED CT has a "Cognitive function" finding-site-free concept hierarchy and ICF carries the mental functions chapter (b110 to b199), which is the closest clean match for the domain subdivisions [S1, moderate]. LOINC codes exist for the instruments (for example the MMSE total score) but code the measurement, not the function, so they bind to Indicator BCSO:0099 instead [S1, moderate].

## 8. Physiological exemplar
Attention and working memory in a patient during haemorrhagic shock: cerebral perfusion falls, and confusion and agitation appear in the ATLS class III description of blood loss before hypotension is marked; this is a cognitive function failing as a downstream consequence of a circulatory deficit rather than a primary brain disorder [S2, moderate] (edition and page to confirm). The reference instance of assessment is the Mini-Mental State Examination, a 30-point screen of orientation, registration, attention and calculation, recall, language and construction [S3, high], and of acute change the Confusion Assessment Method, which keys on acute onset and fluctuation, inattention, disorganized thinking and altered level of consciousness [S4, high].

## 9. Failure and pathophysiology
Failure modes are loss (dementia, a chronic progressive loss across domains), acute reversible disturbance (delirium, with inattention and fluctuation on a background of a medical precipitant) and selective deficits (amnesia, aphasia, neglect) [S4, high] [S5, moderate]. The reasoning failures are two: attributing a low score to a fixed deficit when arousal, pain, sedation, hearing or language explain it, and accepting a normal headline score as evidence that the function is intact in a highly educated patient whose premorbid level was far higher [S3, high] [authoring judgment].

## 10. Observables and measurement
Not observed directly; estimated from performance on a declared task under declared conditions. MMSE total score, 0 to 30 points, administered as specified, with the conventional screening threshold of 24 and a well-documented dependence on age and education [S3, high]. CAM yields a present or absent delirium classification from four features, with high reported sensitivity and specificity in validation settings and poorer performance in routine unstructured use [S4, high]. Limits: ceiling effects in high-functioning people, floor effects in severe impairment, and a test-retest practice effect.

## 11. Temporal behaviour
Time scales differ by instance: attention fluctuates over seconds to minutes, delirium over hours to days with characteristic fluctuation, dementia over months to years [S4, high] [S5, moderate]. This spread is why a single assessment cannot classify the trajectory, and why the time index of the assessment is a required attribute.

## 12. Clinical reasoning use
Question: which information-handling capability is affected, is the change acute or chronic, and is the cause inside or outside the brain? The error from ignoring the class is treating "confused" as one undifferentiated finding, which hides both the inattention that marks delirium and the circulatory or metabolic cause that produced it [S4, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Management of delirium is dominated by treating the precipitant and by multicomponent non-pharmacological prevention: the HELP programme reduced incident delirium in hospitalized older patients [Evidence: RCT] [S6, high]. Antipsychotics do not shorten delirium or improve survival in critically ill patients: the MIND-USA trial found no difference in days alive without delirium or coma with haloperidol or ziprasidone against placebo [Evidence: RCT] [S7, high]. Cholinesterase inhibitors produce small average improvements on cognitive scales in Alzheimer disease without altering the underlying loss [Evidence: RCT] [S5, moderate].

## 14. Non-biological realization
An information-processing capability of an engineered system assessed against a declared reference: retrieval, planning or inference quality of a model, measured on a benchmark that stands to the capability as a cognitive test stands to the function. The hazard transfers too: a benchmark score is an indicator, and optimizing it is not the same as improving the capability. Mapping kind: analogy; TM0. [authoring judgment]

## 15. Mathematical representation
A function as a mapping with a performance measure: f: I -> B, from information states to behaviour, with achieved performance P = g(f, context) on a declared task set. A measurement model separates capability from occasion: Y_it = theta_i - b_t + e_it, where theta_i is the latent capability of bearer i, b_t the difficulty of item or task t and e_it error, the standard item-response formulation that makes "impaired" a statement about theta against a reference distribution rather than about a raw score. Impairment is then declared as theta_i below a quantile of a reference population, which is where A45 bites.

## 16. Parameters and ranges
- MMSE total score range | S_MMSE | 0 to 30 | points | [S3, high]
- conventional MMSE screening cut-off for cognitive impairment | S_MMSE_cut | 24 (below this suggests impairment; education-dependent) | points | [S3, high]
- CAM feature count required for a delirium classification | N_CAM | features 1 and 2 plus either 3 or 4 | count | [S4, high]
- time scale of delirium fluctuation | tau_delirium | hours to days | h | [S4, high]

## 17. Computational realization
A `CognitiveFunction` declaration `{bearer, domain, reference_basis, assessments[], state_dependencies, time}` with assessments held as separate Indicator records. RT05 (semantic validator) refuses to promote a test score to a function-level claim when arousal or a sensory or language barrier is undeclared; RT07 (reasoning engine) holds domain-level function estimates and their references; RT11 (monitor) tracks change against the declared reference rather than against the previous raw score. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class in its source basis. It supplies the function term that P001 Viable and P002 Compensated read when a profile puts cognitive function inside the viability envelope or among the required functions, and a drop in it is one of the response patterns that triggers P017 ReassessmentRequired. [authoring judgment]

## 19. Executable check
`validate_cognitive_function(claim)` refuses a claim with no declared reference basis, refuses an impairment classification derived from a single instrument administered outside its validated conditions, and refuses to compare two scores from different instruments as if they were the same quantity (A43). It returns UNKNOWN rather than impaired when arousal state is not documented at the time of testing.

## 20. Falsifier
If a bearer scored in the impaired range on the declared instrument and, with arousal, sensory access, language and fatigue held constant, performed at the reference level on independent tasks in the same domain, the impairment attribution for that function is wrong. If a domain declared as a separate cognitive function never dissociated from another domain across any population, the subdivision used here is not supported.

## 21. Competency questions
- Which cognitive domain is affected, and against what reference is it judged?
- Is the change acute and fluctuating, or chronic and progressive?
- Is the low score a property of the function, of the state the bearer was in, or of the test conditions?

## 22. Axiom bindings
- A01 Contextualized identity: the function is declared with its bearer, reference and time horizon, without which "impaired" is not interpretable.
- A03 Observation-state separation: a test score is not the function; this class and Indicator BCSO:0099 stay distinct.
- A45 Reference contextuality: the normative sample, education and language of the reference must be declared.
- A53 Scale binding: the function is attributed at the person level, not at the level of a brain region or a population.

## 23. Source register
- S1: World Health Organization, 2001, International Classification of Functioning, Disability and Health (ICF), WHO; chapter 1, mental functions b110 to b199; page to confirm.
- S2: American College of Surgeons Committee on Trauma, Advanced Trauma Life Support student course manual, 10th edition; classes of haemorrhage and their mental-status descriptions; edition and page to confirm, cited as the book, not from a copy.
- S3: Folstein MF, Folstein SE and McHugh PR, 1975, "Mini-mental state": a practical method for grading the cognitive state of patients for the clinician, Journal of Psychiatric Research 12(3):189 to 198.
- S4: Inouye SK, van Dyck CH, Alessi CA, Balkin S, Siegal AP and Horwitz RI, 1990, Clarifying confusion: the Confusion Assessment Method, Annals of Internal Medicine 113(12):941 to 948.
- S5: Birks J, 2006, Cholinesterase inhibitors for Alzheimer's disease, Cochrane Database of Systematic Reviews, CD005593.
- S6: Inouye SK, Bogardus ST, Charpentier PA et al., 1999, A multicomponent intervention to prevent delirium in hospitalized older patients, New England Journal of Medicine 340(9):669 to 676.
- S7: Girard TD, Exline MC, Carson SS et al., 2018, Haloperidol and ziprasidone for treatment of delirium in critical illness (MIND-USA), New England Journal of Medicine 379(26):2506 to 2516.

## 24. Known gaps and limitations
Release finding: the definition lists examples ("perceiving, learning, remembering, attending, deciding") that are already separate Tier 1 classes in M23 (Attention BCSO:0668, Learning BCSO:0672, Memory trace BCSO:0673), so this class is a cover term whose extension overlaps M23 almost entirely; the division of labour (M02 holds the function hook, M23 holds the mechanism) is an authoring decision, not something the release states, and a reviewer may prefer to make the M23 classes explicit children of this one. The parent Function BCSO:0013 is right for the capability reading but the record has to keep saying that the class is not the process and not the score, which suggests the release could use a sibling "Cognitive process" rather than relying on Process BCSO:0014. Wanted link: an "assessed by" relation to a specific instrument class; BCSOR:102 indicated by is the closest available and blurs the instrument with its output.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
