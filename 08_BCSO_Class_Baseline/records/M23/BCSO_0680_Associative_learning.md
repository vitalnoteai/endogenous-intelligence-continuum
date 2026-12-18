---
id: BCSO:0680
label: Associative learning
module: M23
parent: BCSO:0672
constraints: A02, A14, A15
predicates: none
links:
  - BCSOR:026 BCSO:0677 | mediated by: acquisition is driven by the discrepancy between the outcome received and the outcome predicted by all present cues (Rescorla-Wagner)
  - BCSOR:027 BCSO:0709 | moderated by: the salience of the cue and of the outcome sets how fast an association is acquired (alpha and beta in Rescorla-Wagner)
  - BCSOR:027 BCSO:0227 | moderated by: the delay between cue and outcome (or action and outcome) changes the rate and strength of acquisition
  - BCSOR:025 BCSO:0692 | repeated reinforced stimulus-response association, overtrained, contributes to the formation of a habit
  - BCSOR:025 BCSO:0075 | learned associations contribute to maladaptation: conditioned fear, drug cue reactivity, anticipatory nausea
  - BCSOR:044 BCSO:0690 | precedes: an association must be acquired before it can be extinguished
---
# BCSO:0680 Associative learning

## 1. Identity
ID BCSO:0680, label Associative learning, module M23 Cognition & Learning, parent BCSO:0672 Learning. Tier 2, RC-3.0 draft addition.
Definition: "Learning in which a system acquires a predictive relation between stimuli (classical conditioning) or between actions and outcomes (instrumental conditioning)."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, a subclass of Learning: its input is paired experience (cue and outcome, or action and outcome) and its lasting product is an association (a memory trace, BCSO:0673) with a predictive weight. Parent Learning fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a learner, two event types whose relation is experienced (a conditioned stimulus and an unconditioned stimulus, or an action and its outcome), a lasting change in the strength of their predictive relation, and a change in behaviour that depends on that relation. A dog salivating to a bell paired with food is one; a patient who becomes nauseated on entering the chemotherapy unit is another; a clinician who has come to expect a bleed whenever a trauma patient arrives with a particular injury pattern is a third.
- Habituation BCSO:0693: non-associative; the response to one repeated stimulus declines with no second event. Test: is there a contingency between two events? Habituation needs none.
- Extinction BCSO:0690: the subclass in which a learned response declines when the contingency is removed. Test: is the learner acquiring a relation, or learning that a learned relation no longer holds?
- Error-driven learning BCSO:0686: needs an instance-by-instance target supplied from outside; associative learning needs only the co-occurrence of events, although its acquisition is itself error-driven in Rescorla-Wagner form.
- Reinforcement learning BCSO:0678: overlaps with instrumental conditioning; reinforcement learning is defined by optimizing reward, associative learning by acquiring a predictive relation whether or not it is valued.
- Habit BCSO:0692: a disposition that associative learning can produce; not the learning process itself.
- Causal model BCSO:0117: a learned association is a prediction, not a causal claim (A15). Test: does the relation survive intervention? Association learning does not check.

## 4. Necessary conditions
- Two event types (stimulus and stimulus, or action and outcome) experienced in some temporal relation. A single repeated stimulus gives no association.
- A contingency: the outcome is more (or less) probable given the cue or action than without it. Pairing without contingency produces little conditioning.
- A lasting change in the predictive weight, shown after a delay. A transient response bias does not count.
- A change in behaviour (conditioned response, or changed action rate) attributable to that weight.

## 5. Required attributes
- `learner_ref`, `cue_or_action_ref`, `outcome_ref`, `paradigm` (classical or instrumental).
- `contingency` (P(outcome given cue) minus P(outcome given no cue)), `interval` (cue to outcome delay), and trial times (A02).
- `associative_strength` before and after, `conditioned_response_measure`, `context_ref` (needed for renewal, see BCSO:0690).

## 6. Connections
- is_a BCSO:0672 Learning.
- mediated by (BCSOR:026) BCSO:0677 Prediction error: acquisition is proportional to the outcome not yet predicted.
- moderated by (BCSOR:027) BCSO:0709 Salience: cue and outcome salience set the rate.
- moderated by (BCSOR:027) BCSO:0227 Latency: the cue-outcome or action-outcome delay changes acquisition.
- contributes to (BCSOR:025) BCSO:0692 Habit: overtrained stimulus-response associations become outcome-insensitive.
- contributes to (BCSOR:025) BCSO:0075 Maladaptation: conditioned fear, drug cue reactivity and conditioned nausea.
- precedes (BCSOR:044) BCSO:0690 Extinction: the subclass that presupposes a prior association.
- Incoming: Extinction BCSO:0690 is a subclass.

## 7. Domain profile bindings
Not warranted: associative learning is a domain-neutral learning process with no clinical terminology or laboratory code of its own.

## 8. Physiological exemplar
Pavlov paired a neutral stimulus with food and found that the stimulus alone came to evoke salivation (classical conditioning) [S1, high]. Conditioning depends on contingency rather than pairing alone: rats given shocks equally often with and without a tone learned no fear of the tone [S2, high]; a cue added to an already predictive cue is not learned (blocking) [S3, high]. Instrumental conditioning was shown by Thorndike's animals, whose escape responses that led to release became more frequent (law of effect) [S4, high]. Clinical exemplar: children receiving chemotherapy acquired an aversion to a novel ice cream eaten before treatment, a one-trial taste-outcome association [S5, high].

## 9. Failure and pathophysiology
Maladaptive associations: drug cues come to evoke craving and physiological responses (cue reactivity), which is consistent across substances in meta-analysis [S6, high]; rats with a history of heroin in a specific environment died more often from a large dose given in a novel environment than in the usual one, consistent with conditioned compensatory responses contributing to tolerance [S7, moderate]. Conditioned fear underlies exposure-based accounts of anxiety disorders [S8, high]. Failure to learn: impaired contingency learning in amnesia and in sedated states. Reasoning failure: treating a learned association as causal (A15), for example a clinician who has seen several bleeds after a particular drug concludes the drug causes bleeds without a comparison group. [authoring judgment]

## 10. Observables and measurement
Conditioned response magnitude or probability (salivation, skin conductance, startle potentiation, freezing) on cue-alone test trials; response rate in instrumental tasks; contingency judgements in humans [S2, high]. Acquisition curves across trials; tests after a delay show the change lasts. Cue reactivity in addiction is measured as self-reported craving and autonomic change to drug cues versus neutral cues [S6, high].

## 11. Temporal behaviour
Acquisition is usually gradual over trials and negatively accelerated (each trial changes strength in proportion to the remaining error) [S3, high], though taste aversion can be acquired in one trial with delays of hours [S5, high]. Acquisition depends on the ratio of the cue-outcome interval to the interval between outcomes rather than on either alone [S9, moderate]. Associations persist for long periods and survive extinction (BCSO:0690). [authoring judgment]

## 12. Clinical reasoning use
Question: has this patient, clinician or model learned to expect an outcome from a cue, and is the expectation driving the behaviour seen? It explains anticipatory nausea, environment-specific relapse and conditioned fear, and it explains why clinicians' pattern recognition is reliable only where cues are truly predictive. Ignoring it treats learned responses as primary pathology, or treats a learned association as evidence of cause (A15). [S5, high] [S6, high]

## 13. Intervention and pharmacological evidence
- Cue exposure treatment, which presents drug cues without drug use to extinguish cue reactivity, has shown little consistent benefit in addiction trials, explained in part by renewal of the original association outside the clinic [Evidence: expert consensus] [S10, moderate].
- Exposure-based therapy for anxiety disorders is designed around the acquisition of new inhibitory associations [Evidence: mechanistic] [S8, high].

## 14. Non-biological realization
Learning co-occurrence or contingency statistics (association rules, a logistic model fitted to cue-outcome data, a recommender learning item-item associations) and action-outcome models in agents. Mapping kind: functional (a predictive relation is acquired from paired experience); TM0. An artificial association, like a biological one, is a prediction and carries no causal warrant (A14, A15). [authoring judgment]

## 15. Mathematical representation
Rescorla-Wagner update on trial n for each cue X present: ΔV_X = α_X·β·(λ − Σ_i V_i), with α_X cue salience, β outcome learning rate, λ the asymptote the outcome supports (0 when absent) and Σ_i V_i the summed prediction of all present cues [S3, high]. Contingency: ΔP = P(O given C) − P(O given not C) [S2, high]. Instrumental: Δq(s,a) = η·(r − q(s,a)) for an action-outcome value estimate. Blocking follows because a pre-trained cue leaves λ − Σ V ≈ 0.

## 16. Parameters and ranges
- cue salience and outcome learning-rate parameters of Rescorla-Wagner | α_X, β | 0 to 1 | dimensionless | [S3, high]
- asymptote of associative strength when outcome present, absent | λ | 1, 0 (by convention) | dimensionless | [S3, high]
- cue-outcome delay over which taste aversion can be acquired | Δt_CTA | up to several hours | time | [S5, moderate]

## 17. Computational realization
An `Association` record: cue or action, outcome, context, weight, update history, paradigm. RT07 (reasoning engine) may use learned associations as priors but must keep them typed as predictive, never as causal edges (A14, A15). RT06 (event-sourced state store) logs each pairing and weight change with time (A02). RT05 (semantic validator) refuses to promote an association into a Causal model BCSO:0117 without declared identification assumptions. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: the causal-claim discipline enforced on BCSOR:024 links applies when an association is offered as evidence for a cause.

## 19. Executable check
Given an instance, verify two event types, a contingency estimate, a lasting change after a delay and a behavioural measure. It refuses an instance with only one repeated stimulus (that is habituation), refuses an instance whose association is asserted as a causal relation without a causal model, and returns UNKNOWN when contingency was not measured (pairing counts alone).

## 20. Falsifier
If conditioning in a preparation tracked the number of cue-outcome pairings regardless of how often the outcome occurred without the cue, the contingency condition would be wrong; if a cue added to an already fully predictive cue were learned as strongly as the first (no blocking), the prediction-error account in field 15 would be wrong for that preparation.

## 21. Competency questions
- Which cue or action has this system learned to predict which outcome, in which context?
- Is the learned relation contingent or only due to frequent pairing?
- Is a response seen in the clinic a conditioned response that will return in the original context?

## 22. Axiom bindings
- A02 State-time binding: pairings, weights and tests are time-indexed; the cue-outcome interval is part of the instance.
- A14 Causal-claim burden: a learned association offered as a causal relation must declare the causal model it relies on.
- A15 Association non-equivalence: an acquired predictive relation does not by itself entail causation.

## 23. Source register
- S1: Pavlov IP, 1927, Conditioned Reflexes: An Investigation of the Physiological Activity of the Cerebral Cortex, translated by Anrep GV, Oxford University Press.
- S2: Rescorla RA, 1968, Probability of shock in the presence and absence of CS in fear conditioning, Journal of Comparative and Physiological Psychology 66(1):1 to 5.
- S3: Rescorla RA and Wagner AR, 1972, A theory of Pavlovian conditioning: variations in the effectiveness of reinforcement and nonreinforcement, in Black AH and Prokasy WF (eds), Classical Conditioning II: Current Research and Theory, Appleton-Century-Crofts, pages 64 to 99.
- S4: Thorndike EL, 1911, Animal Intelligence: Experimental Studies, Macmillan, New York.
- S5: Bernstein IL, 1978, Learned taste aversions in children receiving chemotherapy, Science 200(4347):1302 to 1303.
- S6: Carter BL and Tiffany ST, 1999, Meta-analysis of cue-reactivity in addiction research, Addiction 94(3):327 to 340.
- S7: Siegel S, Hinson RE, Krank MD and McCully J, 1982, Heroin "overdose" death: contribution of drug-associated environmental cues, Science 216(4544):436 to 437.
- S8: Craske MG, Treanor M, Conway CC, Zbozinek T and Vervliet B, 2014, Maximizing exposure therapy: an inhibitory learning approach, Behaviour Research and Therapy 58:10 to 23.
- S9: Gallistel CR and Gibbon J, 2000, Time, rate, and conditioning, Psychological Review 107(2):289 to 344.
- S10: Conklin CA and Tiffany ST, 2002, Applying extinction research and theory to cue-exposure addiction treatments, Addiction 97(2):155 to 167.

## 24. Known gaps and limitations
- The definition joins classical and instrumental conditioning; their neural substrates and failure modes differ, and profiles may need two subclasses.
- The definition says "predictive relation"; some associative accounts (stimulus-response habit learning) acquire a response tendency without a represented prediction. Such cases fit Habit BCSO:0692 better than this class.
- No relation "predicts / predicted by" exists to state the acquired cue-outcome relation as a link; moderated by (BCSOR:027) and precedes (BCSOR:044) are approximations.
- Wanted link (Tier 3): BCSOR:044 BCSO:0717 Non-associative sensitization (contrast class), Tier 3; not linked because no honest relation joins them.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
