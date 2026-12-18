---
id: BCSO:0398
label: Hypothetico-deductive reasoning
module: M08
parent: BCSO:0389
constraints: A10, A11, A30, A40
predicates: none
links:
  - BCSOR:001 BCSO:0823 | has part: hypothesis generation, which in this mode happens early and from few cues
  - BCSOR:112 BCSO:0113 | tests: each candidate hypothesis is used to derive predicted findings that the next question or test can check
  - BCSOR:025 BCSO:0131 | contributes to: questions and tests are chosen for the information they would add, not for completeness
  - BCSOR:034 BCSO:0123 | updates belief in: the posterior belief over the differential is revised after each deliberate test
  - BCSOR:097 BCSO:0399 | coupled to: in practice clinicians move between this mode and pattern recognition within one episode
  - BCSOR:010 BCSO:0478 | sensed by: the inquiry act is how the derived predictions are checked against the patient's account
---
# BCSO:0398 Hypothetico-deductive reasoning

## 1. Identity
ID BCSO:0398, label Hypothetico-deductive reasoning, module M08 Diagnostic Reasoning, release parent BCSO:0389 Diagnostic reasoning mode, tier 3.
Release definition (RC-3.0 draft): "A diagnostic reasoning mode that generates candidate hypotheses early, derives their predicted findings, and selects evidence to confirm or exclude them iteratively."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process type: a way of running a diagnostic inference episode. Parent Diagnostic reasoning mode BCSO:0389 fits. The class describes the structure of the inference, not a cognitive architecture: it is defined by what the reasoner does with hypotheses, and so applies unchanged to a human clinician and to a tool-using agent. [authoring judgment]

## 3. Scope and distinctions
An instance is an episode, or a stretch of one, in which hypotheses were generated early from few cues, predicted findings were derived from them, and evidence was then sought to discriminate. Elstein and colleagues' observational work established the shape: clinicians generated a small number of hypotheses within the first minutes of an encounter and used the remainder of the consultation to test them, rather than collecting data exhaustively first [S2, moderate].
- Diagnostic reasoning mode BCSO:0389: the parent. This is one of its values.
- Pattern recognition BCSO:0399: the sibling mode, in which the hypothesis is retrieved rather than deliberately derived. The separating test is whether the hypothesis set was generated and then tested, or recognized and then confirmed.
- Testing strategy BCSO:0395: the plan for which tests to order. This mode produces such strategies; it is not identical to them.
- Diagnostic revision BCSO:0132: the update step, which both modes perform.
- Independent reassessment BCSO:0391: a governance step, deliberately re-running the reasoning afresh; it may use either mode.
- Falsification test BCSO:0821 in M27: the same logical shape applied to a knowledge claim rather than to a patient's diagnosis.
- Exhaustive data gathering, the possibility-tree approach of collecting everything then interpreting, is a different mode, not this one; the hypothesis-first step is what this class requires [S2, moderate].

## 4. Necessary conditions
- An explicit, enumerable set of candidate hypotheses, generated before the data collection is complete.
- Derivation of findings each hypothesis predicts, including findings it predicts should be absent.
- Selection of the next question, examination or test by what it would discriminate (remove this and the mode is data collection with hypotheses attached).
- Iteration: the differential is revised and the cycle repeats until a decision threshold is reached (A11).

## 5. Required attributes
- `episode_ref`, `hypotheses[]` with times of generation (A02), `predicted_findings[]` per hypothesis with expected presence or absence, `discriminating_tests[]` with the hypotheses each separates, `revisions[]`, `closure_reason`, `decision_threshold_ref` (BCSO:0130), `agent_ref`.

## 6. Connections
- is_a BCSO:0389 Diagnostic reasoning mode (release parent, M08).
- has part (BCSOR:001) BCSO:0823 Hypothesis generation: the early generation step, which in this mode is deliberate and enumerable.
- tests (BCSOR:112) BCSO:0113 Hypothesis: the mode's defining act is deriving checkable predictions from each candidate.
- contributes to (BCSOR:025) BCSO:0131 Information gain: the next action is chosen by what it would discriminate, which is the formal counterpart of the mode.
- updates belief in (BCSOR:034) BCSO:0123 Posterior belief: each cycle revises the belief over the differential.
- coupled to (BCSOR:097) BCSO:0399 Pattern recognition: the two modes alternate within one episode, and the switch is itself an observable.
- sensed by (BCSOR:010) BCSO:0478 Inquiry act: the predicted findings about symptoms, exposures and history are checked by questioning, which is how most of the discriminating evidence is actually obtained.
- Incoming: Differential set BCSO:0115 is what the mode maintains; Can't-miss hypothesis BCSO:0383 is the member it must keep in the set until excluded; Safety-netting plan BCSO:0394 is what it produces when closure is reached without exclusion.

## 7. Domain profile bindings
Not warranted: a reasoning mode is a description of how inference ran and has no terminology code; a profile may record the mode on an episode as structured metadata for audit, which is a local field rather than a binding.

## 8. Physiological exemplar
Undifferentiated shock in the emergency department. The clinician generates four hypotheses within a minute of seeing the patient, haemorrhage, sepsis, cardiogenic failure and obstruction, and derives what each predicts: haemorrhage predicts an identifiable source, a falling haemoglobin and a response to volume; tamponade predicts distended neck veins, muffled sounds and a pericardial collection; sepsis predicts a focus and a warm periphery early. Each subsequent act is chosen to separate these, so focused ultrasound is performed because it discriminates several hypotheses at once rather than because it is routine, and a bedside lactate and a haemoglobin are obtained because their predicted values differ between them [authoring judgment]. The running exemplar makes the mode's value visible: a compensating patient with a normal blood pressure is not reassuring, because the hypotheses predict normal pressure during compensation, and the test chosen must discriminate between compensation and absence of injury [S6, high] [authoring judgment].

## 9. Failure and pathophysiology
The mode fails in three ways. Confirmation-seeking: evidence is selected that the leading hypothesis predicts rather than evidence that would separate it from its rivals, so the cycle generates agreement without information [S4, moderate]. Too narrow a generated set, in which the correct diagnosis was never a candidate, and no amount of careful testing can recover it; this is why the differential's breadth and the can't-miss members matter more than the testing discipline [S3, moderate] [S5, moderate]. Premature closure, stopping the cycle at the first adequate explanation (A11) [S5, moderate]. The claim that this mode is safer than pattern recognition is not established: experimental comparisons of fast and deliberate reasoning have found no consistent accuracy advantage for either, and errors are at least as often knowledge deficits as process failures [S4, moderate] [S5, moderate].

## 10. Observables and measurement
Observable in an episode as the hypotheses recorded with their times, the number generated before data collection ended, the proportion of tests whose results would have differed between hypotheses, the number of revisions, and the stated reason for closure. In research, think-aloud protocols and chart-stimulated recall are the established instruments [S2, moderate] [S3, moderate].

## 11. Temporal behaviour
Hypotheses appear in the first minutes of an encounter and the number held concurrently stays small, typically a handful, which is a working-memory constraint rather than a choice [S2, moderate] [S3, moderate]. The cycle time is set by the slowest discriminating test: in an emergency the iteration runs in minutes on bedside findings, while in an outpatient setting one cycle can take weeks, which is why a safety-netting plan must bridge the gap.

## 12. Clinical reasoning use
Question: what would each of these diagnoses predict that I could check next, and which check separates them best? The error from ignoring the class is undirected data gathering, in which tests are ordered for completeness and their results interpreted after the fact; the release row's why_needed, that the mode drives targeted history, examination and testing, holds, with the caveat that it is not thereby more accurate than recognition [S1, high] [S4, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: a reasoning mode is not an intervention and has no pharmacological content; the evidence about teaching and debiasing it belongs in fields 9 and 12, where it is cited.

## 14. Non-biological realization
Generate-and-test search, and the tool-using agent that proposes hypotheses and designs discriminating probes, as the release row's translation note has it: the agent enumerates candidate explanations for a failure, derives what each predicts in the logs or in a probe's output, and runs the probe whose result differs most between candidates. The failure modes transfer exactly, including the one that matters most, a candidate set that never contained the real cause [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Sequential Bayesian experimental design over a hypothesis set H = {h_1 … h_k}: beliefs p(h_i) are updated by p(h_i | e) ∝ p(e | h_i)p(h_i), and the next test t is chosen to maximize expected information gain, EIG(t) = H(p) − E_{e~p(e|t)}[H(p(· | e, t))], where H is the Shannon entropy of the belief over hypotheses. The mode stops when the posterior crosses the decision threshold BCSO:0130 for the consequence at stake, which is a loss-weighted rather than an entropy criterion [authoring judgment]. The deductive step in the name is the derivation of p(e | h_i): hypothetico-deductive reasoning is distinguished by making that likelihood explicit before the evidence is sought, which is what allows a test to be chosen rather than interpreted.

## 16. Parameters and ranges
- number of hypotheses generated early in an encounter, as observed in the foundational studies | n_hyp | about 4 to 5 | count | [S2, moderate]
- time from the start of the encounter to the first hypothesis | t_first_hyp | within the first minutes | min | [S2, moderate]
- expected information gain of a candidate test | EIG | entropy of the belief minus its expected entropy after the result | bits | [authoring judgment]
- posterior at which the cycle stops | p_threshold | the consequence-specific decision threshold, not a fixed value | dimensionless | [authoring judgment]

## 17. Computational realization
A control loop over a differential: a `HypothesisSet` with priors, a `predict(hypothesis)` function giving expected findings, a test selector scoring candidate observations by expected information gain or by a loss-weighted equivalent, and a closure rule reading a decision threshold. RT05 (semantic validator) refuses an episode record in which no test result could have discriminated between the hypotheses held; RT07 (differential manager) keeps hypotheses representable until excluded and refuses closure while a can't-miss member is unexcluded (A11); RT08 (planner) ranks next actions by discrimination rather than by protocol completeness; RT12 records the hypotheses, predictions and closure reason so that the reasoning, not only the conclusion, can be audited (A26). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, although it is the process by which P017 ReassessmentRequired is discharged once the differential has been reopened.

## 19. Executable check
`hd_episode_valid(episode)` refuses an episode with fewer than two hypotheses recorded, refuses an episode in which no recorded test had different predicted results across the hypotheses held, refuses closure while a hypothesis marked can't-miss is neither excluded nor covered by a safety-netting plan, and refuses to score the episode as hypothesis-driven when every hypothesis was generated after the data collection was complete.

## 20. Falsifier
If episodes conducted in this mode showed no better selection of discriminating tests than episodes of undirected data gathering, matched for the reasoner's knowledge, the mode's one claimed advantage, efficiency of evidence selection, would be unfounded. The record deliberately makes no accuracy claim, because the controlled comparisons of deliberate against fast reasoning did not find one [S4, moderate] [S5, moderate].

## 21. Competency questions
- Which hypotheses are currently held, and when was each generated?
- What does each predict that the next available observation could check?
- Which of the available next actions best separates the hypotheses, and why was it not chosen if another was?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the hypotheses and the evidence sought for them are separate objects in the episode record.
- A11 Differential preservation: competing hypotheses remain representable until excluded or made decision-irrelevant.
- A30 Counterexample obligation: the mode's own claimed benefit is stated with the observation that would count against it.
- A40 Falsifiability: predicted findings are derived before the evidence is sought, so the hypotheses can fail.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0398.
- S2: Elstein AS, Shulman LS and Sprafka SA, 1978, Medical Problem Solving: An Analysis of Clinical Reasoning, Harvard University Press, Cambridge MA; page to confirm.
- S3: Kassirer JP, 1989, Diagnostic reasoning, Annals of Internal Medicine 110(11):893 to 900.
- S4: Norman G, Sherbino J, Dore K, Wood T, Young M, Gaissmaier W, Kreuger S and Monteiro S, 2014, The etiology of diagnostic errors: a controlled trial of system 1 versus system 2 reasoning, Academic Medicine 89(2):277 to 284.
- S5: Norman GR, Monteiro SD, Sherbino J, Ilgen JS, Schmidt HG and Mamede S, 2017, The causes of errors in clinical reasoning: cognitive biases, knowledge deficits, and dual process thinking, Academic Medicine 92(1):23 to 30.
- S6: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.

## 24. Known gaps and limitations
Release finding: the release row's why_needed calls this "System 2 diagnosis (Elstein)", which conflates two separate claims, that hypotheses are generated early and tested deliberately, which Elstein observed, and that this corresponds to a slow analytical system of dual-process theory, which is a theoretical overlay the evidence does not settle. The record keeps the first and drops the second, as the BCSO:0389 record does for the parent. Release finding: field 13 is marked not warranted because a reasoning mode has no pharmacological content, which means the checker's expectation of an evidence tag never applies to any member of this part of M08. Release finding: the class and Pattern recognition BCSO:0399 are siblings with no release statement that an episode can run in both at once, which it routinely does; BCSOR:097 coupled to is used here as the nearest fit, and a relation for "alternates with" would be better. The field 16 count of four to five hypotheses comes from the foundational observational work and should not be treated as a target.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
