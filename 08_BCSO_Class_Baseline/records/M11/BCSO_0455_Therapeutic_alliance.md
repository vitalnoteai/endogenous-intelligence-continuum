---
id: BCSO:0455
label: Therapeutic alliance
module: M11
parent: Quality
constraints: A02, A45, A51, A52
predicates: none
links:
  - BCSOR:117 BCSO:0186 | quality of: the encounter and the continuing relationship it is part of bear this quality
  - BCSOR:025 BCSO:0400 | contributes to: a stronger alliance is associated with better adherence to an agreed plan
  - BCSOR:097 BCSO:0496 | coupled to: alliance and shared decision-making reinforce one another, since agreement on goals is a component of both
  - BCSOR:102 BCSO:0269 | indicator of: alliance measured early in treatment is a modest predictor of the benefit eventually realized
  - BCSOR:018 BCSO:0458 | constrained by: continuity of care limits how much alliance can form, since it is built across repeated contact
---
# BCSO:0455 Therapeutic alliance

## 1. Identity
ID BCSO:0455, label Therapeutic alliance, module M11 Governance & Workflow, release parent Quality (upper level), tier 3.
Release definition (RC-3.0 draft): "Quality of the collaborative relationship between intervening agent and recipient regarding goals, tasks and bond."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality, and like Host compatibility BCSO:0431 a relational one: it inheres in the dyad, not in either party. Bordin's formulation, which the definition follows, makes it a three-part quality of agreement on goals, agreement on tasks, and an affective bond, so an instance is a vector rather than a scalar and is specific to a pair at a time [S2, moderate]. [authoring judgment]

## 3. Scope and distinctions
An instance names the two parties, the episode, the time of measurement, the rater (client, therapist or observer, who disagree systematically), and the three component scores. The construct was introduced to be pan-theoretical, applying to any form of change-directed work rather than to one school of psychotherapy, which is what makes it usable outside its field of origin [S2, moderate] [S3, moderate].
- Duty of care BCSO:0454: what the clinician owes. The alliance is how well the pair is actually working together, which is neither a requirement nor a consequence of one; a clinician can discharge the duty with a poor alliance.
- Adherence BCSO:0400: the recipient's following of an agreed plan. The alliance is a plausible determinant of adherence, not the same quality.
- Shared decision process BCSO:0496: a process. The alliance is the quality of the relationship such a process happens in, and agreement on goals is shared between the two constructs.
- Trust is not in the release as a class; the bond component covers part of it, and a profile needing calibrated trust specifically must define it.
- Competence BCSO:0450 and Intervention fidelity BCSO:0405: what the clinician brings. Alliance research separates these deliberately, since a technically faithful intervention can be delivered within a poor alliance.
- Therapeutic alliance applied to an automated agent is a translation, not an instance: nothing establishes that a bond component exists in that case, and field 14 says so.

## 4. Necessary conditions
- Two parties in a change-directed working relationship, one intervening and one receiving.
- Shared work with declared goals and tasks, since two of the three components are about agreement on these (remove the shared task and there is nothing to agree on).
- An affective bond component, which is what separates alliance from mere procedural agreement.
- A declared rater and time index, because the construct is measured and the measures disagree between raters and drift over an episode (A02, A45).

## 5. Required attributes
- `clinician_ref`, `recipient_ref`, `episode_ref`, `instrument` and version, `rater` (client, therapist, observer), `time_point` with session number (A02), `goal_score`, `task_score`, `bond_score`, `total_score`, `population_context`, `continuity_context`.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0186 Encounter: the bearer is the working relationship realized across encounters.
- contributes to (BCSOR:025) BCSO:0400 Adherence: a stronger alliance is associated with better adherence to an agreed plan, asserted as association under the evidence in field 13.
- coupled to (BCSOR:097) BCSO:0496 Shared decision process: agreement on goals and tasks is constitutive of both, so they move together.
- indicator of (BCSOR:102) BCSO:0269 Benefit: early alliance predicts later benefit, modestly and without an established causal direction.
- constrained by (BCSOR:018) BCSO:0458 Continuity of care: an alliance requires repeated contact with the same clinician, so fragmentation caps it.
- Incoming: Duty of care BCSO:0454 is the requirement that sits alongside it; Treatment burden BCSO:0498 and Behavioral intervention BCSO:0412 are where its practical effect shows.

## 7. Domain profile bindings
Not warranted: the construct is measured with named instruments rather than coded in a terminology; a profile binds the instrument and version as a measurement procedure and stores the component scores as measurement records.

## 8. Physiological exemplar
Not warranted: the alliance is a quality of a relationship between agents rather than a physiological entity, and the clinical content of the class sits in fields 9, 10 and 12.

## 9. Failure and pathophysiology
Three failures. Rupture: a breach in the bond or a disagreement about goals or tasks that, left unaddressed, predicts disengagement; repair of ruptures is a recognized focus of work rather than an incidental matter [S3, moderate]. Measurement failure: client-rated and therapist-rated alliance diverge, and the therapist's rating is the weaker predictor, so a clinician's confidence in the alliance is not evidence about it [S3, moderate]. Causal over-reading: the alliance-outcome association is consistently found but modest, and it is at least partly a consequence of early symptom improvement rather than only a cause of later improvement; studies that control for early change reduce the estimated effect [S3, moderate] [S4, moderate]. Over-application is the fourth, and matters for this project: in an emergency the relationship is minutes old and no alliance in Bordin's sense exists, so a workflow that requires one would simply be ignored [authoring judgment].

## 10. Observables and measurement
Measured with self-report instruments, most often the Working Alliance Inventory and its short forms, which score goals, tasks and bond separately, and the California Psychotherapy Alliance Scales; ratings are taken by session, conventionally early (sessions three to five) when used as a predictor, and client-rated versions predict outcome better than therapist-rated ones [S3, moderate] [S5, moderate]. Any use of a score requires the instrument, the version, the rater and the session number, since all four change the value (A45).

## 11. Temporal behaviour
The alliance forms over the first few sessions, fluctuates within an episode with ruptures and repairs, and is usually measured early because that is when it has predictive value; a single measurement at one time point is a snapshot of a quantity known to move, so a trajectory is more informative than a value [S3, moderate] [S4, moderate]. In single-encounter or emergency care there is no time course to speak of, which bounds the class's applicability.

## 12. Clinical reasoning use
Question: are this clinician and this patient actually working on the same goals with agreed tasks, and does the patient think so? The error from ignoring the class is attributing non-adherence to the patient when the pair never agreed on the goal; the error from over-crediting it is treating a good relationship as evidence that the treatment is working, which it is not. The release row's why_needed, that alliance is a robust predictor of psychotherapy and adherence outcomes, holds with the qualification in field 9 that the association is modest and its direction is not settled [S1, high] [S3, moderate].

## 13. Intervention and pharmacological evidence
Meta-analytic syntheses across hundreds of studies find a consistent positive association between alliance and outcome in adult psychotherapy, of modest magnitude, with a correlation of about 0.28 in the most widely cited synthesis [Evidence: observational] [S3, moderate]. The association holds across treatment modalities and is not specific to one theoretical school, which is what Bordin's pan-theoretical formulation predicted [Evidence: observational] [S2, moderate] [S3, moderate]. Attempts to establish the direction of effect, by controlling for early symptom change, reduce but do not eliminate the association, so a causal reading remains contested [Evidence: observational] [S4, moderate]. Alliance is also associated with adherence to agreed plans in medical as well as psychological treatment, with weaker and more heterogeneous evidence [Evidence: observational] [S6, low].

## 14. Non-biological realization
Calibrated trust and collaboration quality between a human and an automated agent, as the release row's translation note has it. Two of the three components transfer with meaning, agreement on goals and agreement on tasks, and both are measurable in an interaction. The bond component does not transfer as evidence: nothing in the psychotherapy literature licenses a claim about an affective bond with a software agent, and borrowing the alliance-outcome correlation for such a pairing would be unfounded. Mapping kind: analogy; TM0, with the explicit warning that the quantitative findings do not transport (A28, A50) [S1, high] [authoring judgment].

## 15. Mathematical representation
A three-component vector A = (a_goal, a_task, a_bond) at time t with a declared rater, usually summarized as a total score; its use as a predictor is a regression of outcome on early alliance, Y = β_0 + β_1·A_early + β_2·ΔY_early + ε, where the second term is the control for early symptom change that the direction-of-effect studies add and whose inclusion shrinks β_1 [S4, moderate]. The reported association is a correlation rather than a structural parameter, so the honest formal object is r(A_early, Y) with its confidence interval and its known heterogeneity across studies, not a coefficient in a causal model [S3, moderate] [authoring judgment].

## 16. Parameters and ranges
- alliance-outcome correlation in the referenced meta-analytic synthesis | r_alliance | about 0.28 | dimensionless | [S3, moderate]
- components of the construct scored separately | n_components | 3 (goals, tasks, bond) | count | [S2, moderate]
- session at which alliance is conventionally measured for prediction | t_measure | 3 to 5 | session number | [S3, moderate]
- items in the Working Alliance Inventory short form | n_items_WAI_SR | 12 | count | [S5, moderate]

## 17. Computational realization
An `AllianceAssessment` measurement record: instrument, version, rater, session, three component scores, total. RT04 (type and unit checker) refuses comparison of scores from different instruments or raters without a declared conversion (A43, A45); RT05 (semantic validator) refuses an alliance score used as evidence of treatment effect, since it is a relationship measure and not an outcome; RT07 raises a review when a trajectory falls between measurements, which is the rupture signal; RT08 (planner) may use a low goal-agreement component to propose revisiting the care goal rather than escalating the intervention. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, and alliance bears on adherence and on consent quality rather than entering a predicate directly.

## 19. Executable check
`alliance_record_valid(record)` refuses a score with no instrument, version, rater or session number, refuses to compare therapist-rated with client-rated scores as though they were the same quantity, refuses to use an alliance score as an outcome measure in a treatment-effect claim, and refuses to apply the alliance-outcome correlation from psychotherapy to a human-agent interaction.

## 20. Falsifier
If client-rated alliance measured early in treatment showed no association with outcome once early symptom change and clinician identity were accounted for, across adequately powered studies, the predictive claim this record makes would be refuted and the class would retain only its descriptive role. If the three components were found to be statistically indistinguishable in every population studied, Bordin's tripartite structure, which field 15 formalizes, would be unnecessary.

## 21. Competency questions
- Do this clinician and this patient agree on the goal and on the tasks, as rated by the patient?
- Has the alliance changed over the episode, and was a rupture addressed?
- Is a low alliance explaining an apparent non-adherence or non-response?

## 22. Axiom bindings
- A02 State-time binding: an alliance score is indexed to a session and an episode, since the quantity moves.
- A45 Reference contextuality: instrument, version, rater and population are part of any reported score.
- A51 Decision objective explicitness: the goals the pair agrees on are the decision's objectives, stated rather than assumed.
- A52 Value plurality: where the patient's goals and the clinician's differ, the disagreement is represented rather than resolved into one score.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0455.
- S2: Bordin ES, 1979, The generalizability of the psychoanalytic concept of the working alliance, Psychotherapy: Theory, Research and Practice 16(3):252 to 260.
- S3: Flückiger C, Del Re AC, Wampold BE and Horvath AO, 2018, The alliance in adult psychotherapy: a meta-analytic synthesis, Psychotherapy 55(4):316 to 340.
- S4: DeRubeis RJ, Brotman MA and Gibbons CJ, 2005, A conceptual and methodological analysis of the nonspecifics argument, Clinical Psychology: Science and Practice 12(2):174 to 183; page for the early-change argument to confirm.
- S5: Hatcher RL and Gillaspy JA, 2006, Development and validation of a revised short version of the Working Alliance Inventory, Psychotherapy Research 16(1):12 to 25.
- S6: Thompson L and McCabe R, 2012, The effect of clinician-patient alliance and communication on treatment adherence in mental health care: a systematic review, BMC Psychiatry 12:87.

## 24. Known gaps and limitations
Release finding: the release parent is Quality, but like Host compatibility BCSO:0431 an instance inheres in a dyad rather than in a single bearer; a reasoner that attaches the score to the clinician alone will transfer it wrongly between patients, and nothing in the release prevents that. Release finding: the definition names goals, tasks and bond without recording that the construct is rater-dependent, which is its single most important measurement property, since client and therapist ratings differ in both value and predictive power; field 5 makes the rater a required attribute. Release finding: the why_needed calls alliance a robust predictor, which is true of the association's consistency but can be read as a causal claim the literature does not support; the record states the association and the direction-of-effect dispute. Release finding: the class sits in M11 Governance & Workflow beside Duty of care, which groups it with normative requirements although it is an empirically measured quality; M12 or M17 would arguably fit better. The DeRubeis citation is given for the early-change argument at the level of its thesis, and the author did not open it in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
