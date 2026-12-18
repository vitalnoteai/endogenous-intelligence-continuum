---
id: BCSO:0690
label: Extinction
module: M23
parent: BCSO:0680
constraints: A02, A56
predicates: none
links:
  - BCSOR:026 BCSO:0677 | mediated by: omission of the expected outcome produces a negative prediction error that drives extinction learning
  - BCSOR:111 BCSO:0707 | inhibits: the new inhibitory association competes with and suppresses retrieval of the original association
  - BCSOR:066 BCSO:0213 | extinction holds mainly in the context where it was learned; a change of context (renewal) or time (spontaneous recovery) is its boundary condition
  - BCSOR:098 BCSO:0288 | has hazard: because the original association survives, the response can return (renewal, reinstatement, spontaneous recovery), the learning analogue of relapse
  - BCSOR:003 BCSO:0412 | extinction learning participates in exposure-based behavioural interventions for anxiety and addiction
  - BCSOR:064 BCSO:0176 | maps to: an override layered on a retained default, rather than deletion of the default, is the artifact counterpart (heuristic)
---
# BCSO:0690 Extinction

## 1. Identity
ID BCSO:0690, label Extinction, module M23 Cognition & Learning, parent BCSO:0680 Associative learning. Tier 2, RC-3.0 draft addition.
Definition: "Learning in which a previously acquired response declines when its predictive contingency is removed, forming a new inhibitory association rather than erasing the original."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, a subclass of Associative learning: new learning (an inhibitory association) whose effect is the decline of a previously learned response. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a previously acquired association, repeated presentation of the cue (or performance of the action) without the outcome, a decline in the response, and evidence that the original association persists (recovery tests). A rat conditioned to fear a tone that stops freezing after many tone-alone trials, and fear that returns when tested in a new context, is the classic case.
- Forgetting BCSO:0691: loss of accessibility over time without new learning. Test: did the decline need cue presentations without the outcome? Extinction does; forgetting does not.
- Habituation BCSO:0693: decline to a repeated stimulus that was never conditioned.
- Reconsolidation (Tier 3, BCSO:0720): updating or weakening the original trace after retrieval; extinction leaves it intact.
- Desensitization BCSO:0328: receptor-level loss of responsiveness, not new learning.
- Remission BCSO:0158: a clinical state of absent disease activity; an extinguished response is suppressed, not removed, so relapse risk persists.

## 4. Necessary conditions
- A previously acquired association. Without one there is nothing to extinguish.
- Removal of the contingency (cue without outcome, or action without outcome).
- Decline in the learned response.
- Survival of the original association, shown by renewal, reinstatement or spontaneous recovery. If the original were erased, the class definition would not apply.

## 5. Required attributes
- `original_association_ref`, `extinction_trials` with times and `context` (A02).
- `response_measure` before, during and after; `recovery_tests` (context change, delay, outcome re-exposure).
- `intervention_ref` if done therapeutically (exposure therapy), `adjuncts` (for example D-cycloserine).

## 6. Connections
- is_a BCSO:0680 Associative learning.
- mediated by (BCSOR:026) BCSO:0677 Prediction error: negative error on omission.
- inhibits (BCSOR:111) BCSO:0707 Retrieval: suppresses retrieval of the original association.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: context and time dependence.
- has hazard (BCSOR:098) BCSO:0288 Hazard: return of the response.
- participates in (BCSOR:003) BCSO:0412 Behavioral intervention: exposure therapy.
- maps to (BCSOR:064) BCSO:0176 Override: override rather than deletion.
- Incoming: Associative learning BCSO:0680 precedes it.

## 7. Domain profile bindings
Not warranted: extinction is a learning process with no clinical terminology or laboratory code of its own.

## 8. Physiological exemplar
Pavlov observed that conditioned salivation declined when the stimulus was presented without food and returned after a rest (spontaneous recovery) [S1, high]. Extinguished responses return when the cue is tested outside the extinction context (renewal), after unsignalled outcomes (reinstatement) and with time, showing that extinction is context-dependent new learning [S2, high] [S3, high]. Neurons in rat infralimbic medial prefrontal cortex signal the recall of fear extinction, and their stimulation reduces fear [S4, high].

## 9. Failure and pathophysiology
Impaired extinction or extinction recall is proposed in post-traumatic stress disorder and anxiety disorders [S5, moderate]. Relapse after successful exposure treatment, when the patient meets the feared cue in a new setting, is the clinical form of renewal [S2, high]. In addiction, cue exposure in the clinic extinguishes reactivity there but not in the patient's environment [S6, moderate]. Reasoning failure: treating an absent response after extinction as cure and stopping follow-up (A56).

## 10. Observables and measurement
Decline of the conditioned response across extinction trials; tests for renewal (context change), reinstatement and spontaneous recovery (delay) [S3, high]; in therapy, symptom ratings and behavioural approach tests at follow-up and in new contexts. [authoring judgment]

## 11. Temporal behaviour
Extinction typically needs more trials than acquisition and is consolidated over hours; the original response recovers with time since extinction (spontaneous recovery) [S3, high]. Return of fear after exposure therapy can occur weeks to months later [S5, moderate].

## 12. Clinical reasoning use
Question: has the learned response been suppressed by new learning that may not generalize, or removed? It explains relapse after exposure therapy and addiction treatment, and it argues for conducting exposure in multiple contexts and for follow-up. Ignoring it treats response absence in the clinic as cure. [S2, high] [S5, moderate]

## 13. Intervention and pharmacological evidence
- Exposure-based therapy for anxiety disorders is designed as extinction learning; varying contexts and violating expectancies are recommended to improve retention [Evidence: expert consensus] [S5, moderate].
- D-cycloserine, an NMDA receptor partial agonist, enhanced extinction in animals and was trialled as an adjunct to exposure therapy; an individual-participant meta-analysis found at most a small benefit [Evidence: RCT] [S7, moderate].
- Cue exposure for addiction has shown little consistent benefit [Evidence: expert consensus] [S6, moderate].

## 14. Non-biological realization
Unlearning by override rather than deletion: a safety fine-tune that suppresses an unwanted model behaviour while the capability remains in the weights, and can resurface after further fine-tuning [S8, moderate]; a rule-engine override on a retained default. Mapping kind: analogy; TM0. [authoring judgment]

## 15. Mathematical representation
Two-association model: excitatory V_E (acquired) and inhibitory V_I (learned in extinction, context-gated): response R = f(V_E − g(c)·V_I), with gate g(c) ≈ 1 in the extinction context and below 1 elsewhere (renewal). In Rescorla-Wagner, extinction trials set λ = 0 so ΔV = α·β·(0 − ΣV) [S9, high], but this erases V and cannot produce renewal; the two-association form is needed to match S2. [authoring judgment]

## 16. Parameters and ranges
- context gate on the inhibitory association outside the extinction context | g(c) | 0 to 1 | dimensionless | [authoring judgment]
- D-cycloserine doses used as an exposure adjunct in early trials | D_DCS | 50 to 500 | mg per session | [S7, low]

## 17. Computational realization
An `Extinction` record: original association, inhibitory association, context, trials, recovery tests. RT06 (event-sourced state store) keeps both associations, never deleting the original (the analogue of an override log). RT11 (monitor) schedules follow-up tests in new contexts. RT09 (assurance kernel) treats a suppressed artificial behaviour as still present for hazard analysis. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: hazard analysis that relies on a behaviour being absent must treat an extinguished (suppressed) behaviour as latent.

## 19. Executable check
Given an instance, verify a prior association, extinction trials and a response decline. It refuses an extinction claim without a prior acquisition, refuses to classify a decline as erasure without recovery tests, and returns UNKNOWN when renewal or spontaneous recovery were not tested.

## 20. Falsifier
If extinguished responses never returned with context change, delay or reinstatement across preparations, the inhibitory new-learning account in the definition would be wrong and extinction would be erasure.

## 21. Competency questions
- Was the response extinguished, and in which context?
- Has return of the response been tested in other contexts and after delay?
- Is a suppressed artificial behaviour still latent in the model?

## 22. Axiom bindings
- A02 State-time binding: extinction trials, context and recovery tests are time-indexed; spontaneous recovery depends on elapsed time.
- A56 Regime awareness: extinction does not reverse acquisition; the system does not return to its pre-conditioning state.

## 23. Source register
- S1: Pavlov IP, 1927, Conditioned Reflexes: An Investigation of the Physiological Activity of the Cerebral Cortex, translated by Anrep GV, Oxford University Press.
- S2: Bouton ME, 2004, Context and behavioral processes in extinction, Learning and Memory 11(5):485 to 494.
- S3: Rescorla RA, 2004, Spontaneous recovery, Learning and Memory 11(5):501 to 509.
- S4: Milad MR and Quirk GJ, 2002, Neurons in medial prefrontal cortex signal memory for fear extinction, Nature 420(6911):70 to 74.
- S5: Craske MG, Treanor M, Conway CC, Zbozinek T and Vervliet B, 2014, Maximizing exposure therapy: an inhibitory learning approach, Behaviour Research and Therapy 58:10 to 23.
- S6: Conklin CA and Tiffany ST, 2002, Applying extinction research and theory to cue-exposure addiction treatments, Addiction 97(2):155 to 167.
- S7: Mataix-Cols D et al., 2017, D-cycloserine augmentation of exposure-based cognitive behavior therapy for anxiety, obsessive-compulsive, and posttraumatic stress disorders: a systematic review and meta-analysis of individual participant data, JAMA Psychiatry 74(5):501 to 510.
- S8: Qi X et al., 2024, Fine-tuning aligned language models compromises safety, even when users do not intend to, International Conference on Learning Representations (ICLR 2024); arXiv 2310.03693.
- S9: Rescorla RA and Wagner AR, 1972, A theory of Pavlovian conditioning: variations in the effectiveness of reinforcement and nonreinforcement, in Black AH and Prokasy WF (eds), Classical Conditioning II: Current Research and Theory, Appleton-Century-Crofts, pages 64 to 99.

## 24. Known gaps and limitations
- Wanted link (Tier 3): BCSOR:044 BCSO:0720 Reconsolidation (contrast: updating the original trace versus adding an inhibitory one), Tier 3.
- The D-cycloserine dose range (S7, low) is from memory of the trials pooled; values to confirm against the meta-analysis tables. The exact pooled effect is stated qualitatively for the same reason.
- The S8 analogy (safety fine-tuning undone by further fine-tuning) shows resurfacing but not that the mechanism is an inhibitory association; graded moderate and mapped as analogy.
- Relation wished: "recurs after" (BCSOR:051) is defined for clinical recurrence after recovery; a learning-level "returns after / recovery of" relation would express renewal directly.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
