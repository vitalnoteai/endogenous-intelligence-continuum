---
id: BCSO:0692
label: Habit
module: M23
parent: BCSO:0013
constraints: A39, A56
predicates: none
links:
  - BCSOR:005 BCSO:0033 | a habit is realized in stimulus-triggered actions performed without consulting the outcome's current value
  - BCSOR:105 BCSO:0854 | triggered by: a learned contextual cue (a signal) triggers the habitual action
  - BCSOR:003 BCSO:0316 | the habitual controller participates in controller arbitration, competing with goal-directed control according to reliability and cost
  - BCSOR:111 BCSO:0688 | inhibited by: executive control can override a habit when the goal or outcome value has changed
  - BCSOR:025 BCSO:0075 | habit dominance contributes to maladaptation: compulsions, drug seeking, persisting low-value clinical routines
  - BCSOR:064 BCSO:0274 | maps to: a cached or model-free decision policy is the artifact counterpart (heuristic)
---
# BCSO:0692 Habit

## 1. Identity
ID BCSO:0692, label Habit, module M23 Cognition & Learning, parent BCSO:0013 Function. Tier 2, RC-3.0 draft addition.
Definition: "An action disposition triggered by stimuli through learned associations and insensitive to current outcome value."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A disposition (the definition says so), realized in actions when the cue occurs. The parent Function is a disposition that "contributes to an intended, selected, or clinically relevant role"; a habit need not contribute to any role and is often maladaptive, so the parent fits only by its disposition genus (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance needs a learned cue-action association, an action triggered by the cue, and insensitivity to the current value of the outcome (shown by outcome devaluation or contingency change). A rat that keeps pressing a lever for food it has been made averse to after extended training, a smoker reaching for a cigarette on finishing a meal, and a clinician who orders a routine daily blood panel regardless of whether results will change care are instances.
- Goal-directed action: sensitive to outcome value and to the action-outcome contingency. Test: does devaluing the outcome reduce the action? If yes, it is goal-directed, not habitual.
- Associative learning BCSO:0680: the learning that produces habits; habit is the resulting disposition.
- Reflex: innate stimulus-response, not learned.
- Decision policy BCSO:0274: an explicit strategy; a habit is a cached policy in a learner (mapped).
- Physical dependence BCSO:0335: physiological adaptation to an agent; drug habits and dependence co-occur but are distinct.

## 4. Necessary conditions
- A learned stimulus-action association. Innate responses are not habits.
- Triggering by the stimulus or context.
- Insensitivity to the current outcome value. If the action tracks outcome value, it is goal-directed.

## 5. Required attributes
- `bearer_ref`, `cue` and `action`, `training_history` (amount, schedule).
- `devaluation_test` or `contingency_test` result with time (A02).
- `strength` or automaticity measure, `context`, `competing_goal` if any.

## 6. Connections
- is_a BCSO:0013 Function (disposition genus only; field 24).
- realized in (BCSOR:005) BCSO:0033 Control action: cue-triggered action.
- triggered by (BCSOR:105) BCSO:0854 Signal: the learned cue.
- participates in (BCSOR:003) BCSO:0316 Controller arbitration: competes with goal-directed control.
- inhibited by (BCSOR:111) BCSO:0688 Executive control: override.
- contributes to (BCSOR:025) BCSO:0075 Maladaptation.
- maps to (BCSOR:064) BCSO:0274 Decision policy: cached policy.
- Incoming: Associative learning BCSO:0680 contributes to it; Executive control BCSO:0688 inhibits it.

## 7. Domain profile bindings
Not warranted: habit is a behavioural disposition with no clean clinical terminology code; habit disorders are coded as conditions.

## 8. Physiological exemplar
After limited training, rats reduce lever pressing for a food that has been paired with illness (goal-directed); after extended training they continue pressing (habitual) [S1, high] [S2, high]. Dorsomedial striatum supports goal-directed action and dorsolateral striatum supports habits in rodents [S3, high]. Arbitration between model-based (goal-directed) and model-free (habitual) control by their relative uncertainty explains the shift to habit with training [S4, high]. In everyday behaviour, the time for a new daily behaviour to reach 95 percent of its maximal automaticity had a median of 66 days, ranging from 18 to 254 days [S5, moderate].

## 9. Failure and pathophysiology
Habit dominance is proposed in addiction, where drug seeking shifts from goal-directed to habitual control with ventral-to-dorsal striatal recruitment [S6, moderate], and in obsessive-compulsive disorder, where patients showed more habitual responding after outcome devaluation than controls [S7, moderate]. Tics in Tourette syndrome are treated with habit-reversal methods [S8, high]. In organizations, habitual low-value routines persist after evidence changes. Reasoning failure: assuming behaviour reflects current goals and values when it is habitual (A39).

## 10. Observables and measurement
Outcome devaluation and contingency degradation tests [S1, high]; self-report automaticity indices [S5, moderate]; slips of action toward a previously trained response; in clinics, persistence of a practice after its rationale was withdrawn. [authoring judgment]

## 11. Temporal behaviour
Habits form over extended repetition (weeks to months in humans) [S5, moderate]; once formed they persist and recur in the original context even after a period of control (A56). Stress and cognitive load shift control toward habits. [authoring judgment]

## 12. Clinical reasoning use
Question: is this behaviour driven by current goals, or by a cue-triggered habit insensitive to consequences? It shapes treatment of addiction and compulsions (changing cues and contexts, competing responses rather than information alone) and de-implementation of low-value care. Ignoring it relies on education to change behaviour that does not consult outcomes. [S6, moderate] [S8, high]

## 13. Intervention and pharmacological evidence
- Comprehensive behavioural intervention for tics, built on habit reversal, produced response in 52.5 percent of children with Tourette syndrome versus 18.5 percent with supportive therapy [Evidence: RCT] [S8, high].

## 14. Non-biological realization
Cached or model-free policies, reflexive shortcuts and hard-coded defaults in software agents that fire on a pattern without recomputing value; macros and order sets that persist after guidelines change. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Model-free cached value Q_MF(s,a) updated by temporal-difference error, versus model-based Q_MB(s,a) = Σ_s′ T(s,a,s′)·[R(s′) + γ·max_a′ Q(s′,a′)]. Habitual control: action chosen by Q_MF, unchanged when R is devalued until relearned. Arbitration: weight w = f(uncertainty_MB, uncertainty_MF); Q = w·Q_MB + (1 − w)·Q_MF [S4, high].

## 16. Parameters and ranges
- median time for a new daily behaviour to reach 95 percent of maximal automaticity | T_habit | 66 (range 18 to 254) | days | [S5, moderate]
- CBIT response rate in children with Tourette syndrome | p_CBIT | 52.5 | percent | [S8, high]

## 17. Computational realization
A `CachedPolicy` attached to an agent: cue pattern, action, training provenance, last value check. RT09 (assurance kernel) requires cached policies in governed systems to be revalidated when objectives or evidence change (A39). RT11 (monitor) detects actions fired by cached policies whose rationale has been withdrawn. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: intervention rationale checks (A16) catch habitual orders that have no current rationale.

## 19. Executable check
Given an instance, verify a learned cue-action association and an outcome-insensitivity test. It refuses a habit claim without a devaluation or contingency test (it may be goal-directed), refuses an innate reflex labelled habit, and returns UNKNOWN when only repetition frequency is known.

## 20. Falsifier
If extended training never produced devaluation-insensitive responding in any species, the class would not describe a real disposition; if dorsolateral striatal lesions did not restore goal-directed responding after overtraining, the neural exemplar would be wrong.

## 21. Competency questions
- Is this behaviour sensitive to its outcome's current value?
- Which cue triggers it, and in which context?
- Which cached rules in our systems still fire after their rationale was withdrawn?

## 22. Axiom bindings
- A39 Model-error allowance: a habit is a cached policy that does not update when the environment changes; models must represent that inadequacy.
- A56 Regime awareness: once formed, habits do not reverse simply because the conditions that built them are removed.

## 23. Source register
- S1: Adams CD and Dickinson A, 1981, Instrumental responding following reinforcer devaluation, Quarterly Journal of Experimental Psychology B 33(2):109 to 121.
- S2: Dickinson A, 1985, Actions and habits: the development of behavioural autonomy, Philosophical Transactions of the Royal Society of London B 308(1135):67 to 78.
- S3: Yin HH and Knowlton BJ, 2006, The role of the basal ganglia in habit formation, Nature Reviews Neuroscience 7(6):464 to 476.
- S4: Daw ND, Niv Y and Dayan P, 2005, Uncertainty-based competition between prefrontal and dorsolateral striatal systems for behavioral control, Nature Neuroscience 8(12):1704 to 1711.
- S5: Lally P, van Jaarsveld CHM, Potts HWW and Wardle J, 2010, How are habits formed: modelling habit formation in the real world, European Journal of Social Psychology 40(6):998 to 1009.
- S6: Everitt BJ and Robbins TW, 2005, Neural systems of reinforcement for drug addiction: from actions to habits to compulsion, Nature Neuroscience 8(11):1481 to 1489.
- S7: Gillan CM et al., 2011, Disruption in the balance between goal-directed behavior and habit learning in obsessive-compulsive disorder, American Journal of Psychiatry 168(7):718 to 726.
- S8: Piacentini J et al., 2010, Behavior therapy for children with Tourette disorder: a randomized controlled trial, JAMA 303(19):1929 to 1937.

## 24. Known gaps and limitations
- Release finding: the definition calls a habit an "action disposition", but the parent Function adds that the capacity "contributes to an intended, selected, or clinically relevant role"; many habits are maladaptive and serve no role. Disposition (upper level) would be the consistent parent, as for Plasticity BCSO:0675.
- Whether human everyday habits are devaluation-insensitive in the strict sense is debated; S5 measures self-reported automaticity, not outcome insensitivity.
- Relation wished: "has disposition / disposition of" to attach a habit to its bearer (also wished by Plasticity BCSO:0675).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
