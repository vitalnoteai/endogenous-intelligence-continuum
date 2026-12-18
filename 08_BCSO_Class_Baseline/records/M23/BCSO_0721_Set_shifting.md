---
id: BCSO:0721
label: Set shifting
module: M23
parent: BCSO:0688
constraints: A02, A03, A11
predicates: none
links:
  - BCSOR:020 BCSO:0061 | set shifting is a response to a change in task demands or contingencies
  - BCSOR:026 BCSO:0132 | mediated by: revising a diagnosis in the light of new data is accomplished by shifting the active hypothesis set
  - BCSOR:111 BCSO:0692 | inhibited by: a strongly established habit resists the shift and produces perseveration
  - BCSOR:121 BCSO:0632 | modulated by: dopaminergic and noradrenergic modulatory signals set how readily the system abandons the current rule
  - BCSOR:099 BCSO:0385 | mitigated by: a deliberate shift of the active hypothesis is the countermeasure to anchoring and premature closure
  - BCSOR:112 BCSO:0391 | tested by: independent reassessment is how a failure to shift is detected from outside the reasoner
  - BCSOR:064 BCSO:0316 | maps to: switching between rules corresponds to arbitration between controllers in a system with several control policies (heuristic)
---
# BCSO:0721 Set shifting

## 1. Identity
ID BCSO:0721, label Set shifting, module M23 Cognition & Learning, parent BCSO:0688 Executive control (RC-3.0 draft addition, Tier 3).
Definition: "An executive process that switches between tasks, rules or mental sets in response to changed demands (cognitive flexibility)."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, a subclass of Executive control, whose object is the currently active task set or rule. Parent fits: it is one of the standard executive components alongside inhibitory control and updating. [authoring judgment]

## 3. Scope and distinctions
An instance requires an active rule or task set, a change in demands, and a switch to a different rule with a measurable cost or failure: sorting cards by colour and then by shape when the feedback changes; a clinician moving from a cardiac to a dissection hypothesis when the pulse deficit is found; a team switching from a damage-control to a definitive-repair plan.
- Executive control BCSO:0688 (parent): the whole family, including maintenance and inhibition.
- Inhibitory control BCSO:0695: suppressing a prepotent response; shifting needs it but is not it. Test: is something being suppressed, or is the governing rule being replaced?
- Working memory BCSO:0715: holds the rule; shifting changes which rule is held active.
- Habit BCSO:0692: an automated response that resists shifting; perseveration is the failure.
- Diagnostic revision BCSO:0132 (M08): the clinical-reasoning act this process implements; the BCSO class there is the revision, this one is the cognitive operation.
- Exploration BCSO:0689: sampling alternatives to learn their value; shifting is the switch itself, which may or may not follow exploration.

## 4. Necessary conditions
- An established active set: without a prior rule in force there is nothing to shift from.
- A change in demands, contingencies or feedback.
- A switch of the governing rule, observable as a change in which stimulus dimension or task controls responding.
- A cost or an error signature: switch trials are slower or less accurate than repeat trials, and failure appears as perseveration on the old rule. Remove the cost and the "shift" was not a reconfiguration.

## 5. Required attributes
- `prior_set` and `new_set`, `demand_change_event` with time (A02).
- `switch_cost` (reaction time or accuracy difference against repeat trials) with unit, `perseverative_errors` count.
- `cue_type` (cued or uncued switch) and `preparation_interval`, `candidate_set` of rules considered (A11).

## 6. Connections
- is_a BCSO:0688 Executive control (parent).
- responds to (BCSOR:020) BCSO:0061 Perturbation: the change in demands is what is responded to.
- mediated by, read as mediating (BCSOR:026) BCSO:0132 Diagnostic revision: revision is accomplished by shifting the active hypothesis.
- inhibited by (BCSOR:111) BCSO:0692 Habit: an established habit resists the shift.
- modulated by (BCSOR:121) BCSO:0632 Learning-rate modulation: modulatory signals set how readily the current rule is abandoned.
- mitigated by, read as mitigating (BCSOR:099) BCSO:0385 Cognitive bias: a deliberate shift counters anchoring and premature closure.
- tested by (BCSOR:112) BCSO:0391 Independent reassessment: a second reasoner detects a failure to shift.
- maps to (BCSOR:064) BCSO:0316 Controller arbitration: switching rules corresponds to arbitrating between control policies.

## 7. Domain profile bindings
The assessment instruments are coded rather than the process: neuropsychological tests such as the Trail Making Test and card-sorting tasks have procedure concepts in clinical terminologies, and a profile binds the assessment and reports the score as a measurement (A27) [S5, moderate].

## 8. Physiological exemplar
Card-sorting tasks measure the process directly: the participant infers a sorting rule from feedback, the rule then changes without warning, and the number of perseverative errors indexes the failure to shift; patients with frontal lobe damage make characteristically many such errors [S1, high] [S2, high]. In task-switching paradigms, responses on switch trials are reliably slower than on repeat trials, and the residual cost that survives long preparation intervals is evidence that reconfiguration is not purely a matter of advance preparation [S3, high]. Performance depends on catecholaminergic state, and dopaminergic manipulation shifts the balance between maintaining and abandoning the current set, with effects that depend on baseline [S4, moderate]. The clinical case: in the haemorrhage exemplar, a team committed to a chest source must shift when the abdomen is found to be the bleeding site, and the cost of that shift is measurable in minutes [authoring judgment].

## 9. Failure and pathophysiology
Perseveration is the measurable failure mode: continuing to apply a rule after it has stopped working. It is prominent after frontal damage, in delirium, in some neurodegenerative syndromes, and in schizophrenia [S2, high]. In clinical reasoning the same failure is diagnostic momentum and premature closure, and it is one of the commonest contributors to diagnostic error [S6, moderate]. The mirror failure, excessive shifting, is distractibility: abandoning a rule that was still working, which costs the stability that task completion requires; the two are the ends of one stability-flexibility trade-off [S4, moderate].

## 10. Observables and measurement
Perseverative error count and categories completed on card-sorting tasks; switch cost in reaction time and accuracy in task-switching paradigms; part B minus part A time on the Trail Making Test as a clinical proxy [S1, high] [S3, high] [S5, moderate]. In practice, the observable in a clinical team is the time and the trigger at which the working diagnosis changed, which can be read from the record. A test score is an observation of performance on that task, and inferring a general flexibility capacity from one instrument conflates the task with the construct (A03) [authoring judgment].

## 11. Temporal behaviour
Switch costs are of the order of tens to a few hundred milliseconds per trial and shrink, but do not vanish, with preparation intervals of several hundred milliseconds [S3, high]. At the level of clinical reasoning the same process runs over minutes to hours, and perseveration is scored by how long an abandoned hypothesis continued to govern action after disconfirming data arrived [S6, moderate]. Capacity changes over the lifespan: set shifting matures through adolescence and declines in later life [S2, moderate].

## 12. Clinical reasoning use
Question: has the working diagnosis been revised now that the data no longer fit, and if not, what is holding it in place? The class names the operation that diagnostic safety practices try to force: differential preservation, a deliberate time-out, and an independent second look all exist because the shift does not happen reliably on its own [S6, moderate] [S7, moderate]. The error from ignoring it is attributing a missed diagnosis to absent information when the information was present and the set did not shift. In the haemorrhage exemplar it has a concrete form: a falling heart rate in phase II decompensation is not recovery, and reading it as recovery is a failure to shift away from the compensation hypothesis when the data have changed [authoring judgment].

## 13. Intervention and pharmacological evidence
- Diagnostic time-outs, checklists and structured reflection are proposed debiasing strategies aimed at forcing a reconsideration of the active hypothesis; evidence of effect on diagnostic accuracy is mixed and mostly from simulation studies [Evidence: observational] [S7, moderate].
- Dopaminergic manipulation changes set-shifting performance in a baseline-dependent way, improving it in some individuals and worsening it in others, which is why no pharmacological intervention is used clinically to improve flexibility [Evidence: RCT] [S4, moderate].
- No licensed intervention targets set shifting itself; treatment addresses the underlying condition (delirium, for example) in which perseveration appears [Evidence: expert consensus] [S2, moderate].

## 14. Non-biological realization
Task switching and context reconfiguration in a multi-task agent: swapping the active policy, tool set or system prompt when the goal changes, with a measurable cost in latency and in errors on the first steps after the swap, and a failure mode of continuing to apply the previous context after the goal has changed [authoring judgment]. Mapping kind: functional; TM0. The mapping carries switch cost and perseveration; it does not carry the baseline-dependent modulatory effect unless the agent has an explicit stability-flexibility parameter, which makes that parameter the thing to expose in a built system.

## 15. Mathematical representation
Let the active set be a discrete state r in R with a stickiness parameter β. The probability of switching to r' given evidence e is P(r' | e) ∝ exp((V(r' | e) + β·1[r' = r])/T): β encodes the stability-flexibility trade-off and T the decision temperature. Reaction time decomposes as RT = RT_base + c_switch·1[switch] − p(d)·c_switch where p(d) is the fraction of the cost removed by preparation interval d, with p(d) saturating below 1 (the residual cost). Perseveration is the case where V(r' | e) exceeds V(r | e) yet β keeps r active; the perseverative error count is the number of trials for which that holds.

## 16. Parameters and ranges
- switch cost in reaction time on task-switching trials | c_switch | tens to a few hundred | ms | [S3, high]
- residual switch cost remaining after a long preparation interval | c_resid | a fraction of c_switch, not zero | ms | [S3, high]
- perseverative errors as the scored failure index on card sorting | n_persev | count per administration, population-normed | count | [S1, high]
- stickiness of the active set | beta_set | agent-specific, baseline-dependent | dimensionless | [S4, moderate]
- Trail Making Test part B minus part A as a clinical proxy | dT_TMT | seconds, population-normed | s | [S5, moderate]

## 17. Computational realization
An `ActiveSet` record `{current_rule, candidate_rules[], evidence_against_current, last_switch_time, stickiness}` with an arbitration step that re-scores candidates when evidence arrives. RT05 refuses to drop candidate hypotheses from the differential while they remain unexcluded (A11); RT07 schedules a re-score when a declared trigger fires; RT09 raises a flag when evidence against the current rule has exceeded a declared threshold for longer than a declared interval, which is the computable definition of perseveration; RT10 (review) routes that flag to an independent reassessment. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. The class is the cognitive counterpart of P017 ReassessmentRequired: nonresponse or a paradoxical response should force a shift of the active hypothesis, and a system that records reassessment without changing the governing hypothesis has satisfied the letter of the predicate and not its intent. It also bears on P016 SafeAbstentionRequired, since a reasoner who cannot shift should abstain rather than act on a hypothesis the data have left behind.

## 19. Executable check
`validate_set_shift(s)` requires a prior set, a demand-change event with a time, a new set, and either a switch cost or a perseverative-error count. It refuses a shift claim with no prior active set, refuses one where the candidate set was never scored against the new evidence, refuses to record a revision whose timestamp precedes the disconfirming evidence, and returns UNKNOWN when the disconfirming evidence cannot be time-ordered against the recorded revision.

## 20. Falsifier
If switch trials were no slower or less accurate than repeat trials across tasks and populations, after controlling for cue processing, there would be no reconfiguration process to name and the class would be empty. If frontal damage left perseverative errors on card sorting unchanged while impairing other executive measures, the localization claim in the exemplar would be wrong.

## 21. Competency questions
- Has the working hypothesis changed now that the data no longer support it?
- How long did an abandoned hypothesis continue to govern action after disconfirming data arrived?
- Is this reasoner's failure one of missing information or one of not shifting?

## 22. Axiom bindings
- A02 State-time binding: the active set is a time-indexed state, and perseveration is defined by the interval between disconfirming evidence and the switch.
- A03 Observation-state separation: a test score is an observation of task performance, not a direct measure of flexibility.
- A11 Differential preservation: competing rules and hypotheses must remain representable until excluded, which is what makes a shift possible at all.

## 23. Source register
- S1: Heaton RK, Chelune GJ, Talley JL, Kay GG and Curtiss G, 1993, Wisconsin Card Sorting Test manual, revised and expanded, Psychological Assessment Resources; edition and page to confirm.
- S2: Lezak MD, Howieson DB, Bigler ED and Tranel D, 2012, Neuropsychological Assessment, 5th edition, Oxford University Press; executive function and frontal lobe syndromes; edition and page to confirm.
- S3: Monsell S, 2003, Task switching, Trends in Cognitive Sciences 7(3):134 to 140.
- S4: Cools R and D'Esposito M, 2011, Inverted-U-shaped dopamine actions on human working memory and cognitive control, Biological Psychiatry 69(12):e113 to e125.
- S5: Tombaugh TN, 2004, Trail Making Test A and B: normative data stratified by age and education, Archives of Clinical Neuropsychology 19(2):203 to 214.
- S6: Graber ML, Franklin N and Gordon R, 2005, Diagnostic error in internal medicine, Archives of Internal Medicine 165(13):1493 to 1499.
- S7: Graber ML et al., 2012, Cognitive interventions to reduce diagnostic error: a narrative review, BMJ Quality and Safety 21(7):535 to 557.

## 24. Known gaps and limitations
The definition treats shifting as a single process, while the literature distinguishes at least the shift of an attended stimulus dimension, the shift of a response rule, and the shift of a whole task set; they dissociate after damage and this record keeps `prior_set` and `new_set` generic rather than taking a position. The definition also contains its own alias in parentheses ("cognitive flexibility"), which is broader than set shifting in common use and will attract instances the class does not cover. Parent Executive control BCSO:0688 is right, and that record's field 24 already asks for this class as a subclass link, which only the lead can add. Release findings on relations: BCSOR:099 mitigated by and BCSOR:026 mediated by both had to be used in the reverse of their label reading (this class mitigates bias; this class mediates diagnostic revision), so the notes state the reading; one-way "mitigates" and "mediates" relations would remove a recurring awkwardness that M22 and M23 records both report. The stickiness parameter beta_set has no sourced value and is given as a form row; a dose-response or case test should not expect a number here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
