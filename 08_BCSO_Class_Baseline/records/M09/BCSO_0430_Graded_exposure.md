---
id: BCSO:0430
label: Graded exposure
module: M09
parent: BCSO:0133
constraints: A16, A19, A21, A30
predicates: none
links:
  - BCSOR:046 BCSO:0064 | expected to produce: adaptation to the applied stressor at each step before the next increase
  - BCSOR:024 BCSO:0690 | causes: in exposure therapy, extinction of the conditioned response under the inhibitory-learning model named in field 8
  - BCSOR:126 BCSO:0086 | counteracts: the avoidance that maintains a fear response, or the disuse that maintains deconditioning
  - BCSOR:039 BCSO:0067 | targets: compensatory capacity, which repeated sub-injurious loading is intended to raise
  - BCSOR:040 BCSO:0140 | justified by: the rationale that a controlled stressor below the injury threshold induces adaptation rather than damage
  - BCSOR:019 BCSO:0062 | perturbed by: the graded stressor is the perturbation the intervention deliberately applies
---
# BCSO:0430 Graded exposure

## 1. Identity
ID BCSO:0430, label Graded exposure, module M09 Intervention & Treatment Logic, release parent BCSO:0133 Intervention, tier 3.
Release definition (RC-3.0 draft): "An intervention applying a controlled stressor at progressively increasing intensity to induce adaptation or extinguish a maladaptive response."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: a planned intervention realized as a series of exposures with a progression rule. Parent Intervention BCSO:0133 fits. The progression rule itself is an information artifact and is closer to a Titration rule BCSO:0409 than to this class, which is the intervention that follows it. [authoring judgment]

## 3. Scope and distinctions
An instance names the stressor, the starting intensity, the progression rule, the criterion for advancing, the stopping rule and the target adaptation. Instances: progressive exercise training in cardiac and pulmonary rehabilitation; graded activity for chronic low back pain; in vivo exposure hierarchies in anxiety disorders; oral immunotherapy, in which food allergen doses are escalated under supervision; and chaos engineering in software, which is the translation case [S2, moderate] [S3, high] [S4, moderate].
- Intervention BCSO:0133: the parent. What makes this a subclass is the progression: a single fixed-intensity exposure is not graded exposure.
- Preconditioning BCSO:0336: a brief sub-lethal stress conferring protection against a later larger one. Graded exposure repeats and escalates; preconditioning is typically one or a few episodes aimed at a later event.
- Hormesis BCSO:0334: the dose-response shape in which low exposure helps and high exposure harms. It is the reason graded exposure can work; it is not the intervention.
- Desensitization BCSO:0328 and Tachyphylaxis BCSO:0341: loss of responsiveness at the target, which graded exposure sometimes exploits and sometimes must avoid.
- Graded exposure in behaviour therapy is often called desensitization, but the mechanism, extinction learning BCSO:0690, is not receptor desensitization, and the shared word is a translation hazard [S3, high].
- Dose adjustment BCSO:0401 and Titration rule BCSO:0409: the machinery of changing an intensity. Graded exposure is one planned shape of that change, always upward and against a tolerance criterion.

## 4. Necessary conditions
- A stressor whose intensity can be set and measured.
- At least two intensities applied in increasing order, with the increase conditional on the response to the previous step (remove the conditionality and it is a ramp, not graded exposure).
- A tolerance or advancement criterion, and a stopping rule for an adverse response (A21).
- An intended adaptation or extinction, declared in advance, with a monitoring criterion (A16).

## 5. Required attributes
- `stressor_ref` with intensity unit, `start_intensity`, `progression_rule`, `advance_criterion`, `stop_criterion`, `session_schedule`, `target_adaptation`, `adverse_response_watch[]`, `supervision_level`, `time` (A02).

## 6. Connections
- is_a BCSO:0133 Intervention (release parent, M09).
- expected to produce (BCSOR:046) BCSO:0064 Adaptation: each step aims at adaptation before the next increase; an unadapted step is the signal to hold, not to advance.
- causes (BCSOR:024) BCSO:0690 Extinction: in exposure therapy the asserted mechanism is extinction learning, under the model named in field 8 (A14).
- counteracts (BCSOR:126) BCSO:0086 Maintaining factor: the intervention is placed directly against the factor that maintains the problem, avoidance in anxiety and disuse in deconditioning.
- targets (BCSOR:039) BCSO:0067 Compensatory capacity: in training and rehabilitation the intended gain is capacity, not immediate output.
- justified by (BCSOR:040) BCSO:0140 Intervention rationale: the rationale is sub-injurious load plus recovery.
- perturbed by (BCSOR:019) BCSO:0062 Stressor: the stressor is applied deliberately, which is what distinguishes this from an environmental perturbation.
- Incoming: Hormesis BCSO:0334 supplies the dose-response shape; Rehabilitation BCSO:0159 and Reconditioning BCSO:0160 in M10 are the processes it serves; Graded exposure is one shape of the progression governed by a Titration rule BCSO:0409.

## 7. Domain profile bindings
A profile may bind the specific procedures (cardiac rehabilitation, pulmonary rehabilitation, oral immunotherapy, systematic desensitization) to procedure codes, but the class itself spans behavioural, physical and immunological domains and has no single clean match; binding is left to each profile [authoring judgment].

## 8. Physiological exemplar
Exercise progression in rehabilitation. Repeated bouts of endurance exercise at an intensity above habitual but below the injury threshold, with recovery between bouts, produce mitochondrial, cardiovascular and musculoskeletal adaptation; progression requires that the stimulus rise as capacity rises, and the ACSM position stand sets out frequency, intensity, time and type with gradual progression as its explicit principle [S2, moderate]. In anxiety disorders, repeated approach to the feared stimulus without the feared outcome produces new inhibitory learning that competes with the original fear association rather than erasing it, which is why context and variability of exposure matter and why return of fear occurs [S3, high]. Oral immunotherapy escalates a food allergen through supervised dose steps and raises the reaction threshold, at the cost of a higher rate of allergic reactions during treatment [S4, moderate]. In the haemorrhage case the class applies after resuscitation, not during it: progressive mobilization and reconditioning follow stabilization, and applying a stressor to an uncompensated patient is contraindicated [authoring judgment].

## 9. Failure and pathophysiology
Three failure modes. Progression faster than adaptation, which produces overload BCSO:0071 and injury rather than adaptation: the stressor exceeds the capacity it was meant to build. Progression so slow or so avoidant that no learning occurs, which in exposure therapy is maintained by within-session escape and in training by sub-threshold loading [S3, high]. Mistaking tachyphylaxis for adaptation: a falling response at an unchanged intensity can mean a desensitized target rather than a trained system, and the test is whether capacity at a matched challenge has risen [authoring judgment]. Oral immunotherapy shows the cost clearly: it raises the threshold while increasing the rate of allergic reactions during the escalation itself [S4, moderate].

## 10. Observables and measurement
Intensity in the stressor's own unit (watts, metabolic equivalents, metres walked, milligrams of allergen protein, units of subjective distress), the response at each step, the advancement decision, and a matched challenge before and after to show capacity change rather than habituation to one protocol [S2, moderate] [S3, high] [S4, moderate].

## 11. Temporal behaviour
Two time scales: the within-session time course of the response, which in exposure therapy may or may not fall within the session, and the across-session trajectory, which is where the adaptation or the new learning accumulates. Inhibitory-learning accounts hold that between-session change rather than within-session habituation predicts outcome, which changes what the clinician should watch [S3, high]. Training adaptations appear over weeks, detraining over a similar or shorter period [S2, moderate].

## 12. Clinical reasoning use
Question: can this patient's problem be treated by applying the very stressor that is currently avoided or poorly tolerated, at an intensity they can adapt to, and what is the rule for advancing? The errors from ignoring the class are symmetrical: protective rest that entrenches deconditioning and avoidance, and escalation faster than adaptation that causes injury; the release row's why_needed, which names exercise progression, exposure therapy and desensitization together, holds [S1, high].

## 13. Intervention and pharmacological evidence
Gradual progression of exercise intensity is a standing recommendation of the ACSM position stand on exercise prescription [Evidence: guideline] [S2, moderate]. Exposure therapy is the first-line behavioural treatment for anxiety disorders, with the inhibitory-learning account informing how exposures should be designed [Evidence: expert consensus] [S3, high]. Peanut oral immunotherapy raised reaction thresholds in a randomized trial while increasing adverse reactions during treatment [Evidence: RCT] [S4, moderate]. Where the stressor is a pharmacological agonist, graded escalation also induces desensitization at the target, so escalation of a drug dose is not itself graded exposure in this class's sense unless adaptation, not tolerance, is the aim [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
Curriculum learning, adversarial training and chaos engineering, named in the release row's translation note: a system is exposed to progressively harder cases or progressively larger injected faults, with a criterion for advancing and a rule for stopping, so that robustness is built rather than discovered in production [S1, high]. The same two failure modes appear: faults larger than the system's current recovery capacity cause the outage they were meant to prevent, and faults too small teach nothing. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A step sequence: I_{k+1} = I_k·(1 + g) if the advancement criterion c(r_k) holds at step k, and I_{k+1} = I_k otherwise, with g the progression increment and r_k the response at step k. Adaptation is the slow state A_t rising with accumulated supra-threshold load and decaying with disuse, dA/dt = α·max(0, I − I_thr) − β·A, while injury risk rises with max(0, I − I_inj); the admissible band is I_thr < I < I_inj, and the band moves upward as A rises, which is why the intensity must rise too [authoring judgment]. In the extinction reading, the quantity accumulating is an inhibitory association strength competing with the excitatory one at retrieval, not a reduction of the original association [S3, high].

## 16. Parameters and ranges
- progression increment per step, commonly cited rule of thumb for exercise volume | g_progress | about 10 | percent per week | [authoring judgment]
- subjective units of distress scale used to set exposure steps | SUDS | 0 to 100 | dimensionless | [S3, high]
- number of graded steps before a matched re-challenge | n_steps | protocol-specific | count | [authoring judgment]
- admissible intensity band between the adaptation threshold and the injury threshold | I_band | I_thr to I_inj | stressor intensity unit | [authoring judgment]
- peanut oral immunotherapy maintenance dose in the referenced trial | D_OIT | 300 | mg peanut protein per day | [S4, moderate]

## 17. Computational realization
A `GradedExposureProtocol`: ordered steps with intensity, advancement criterion, stop criterion and recorded responses, driving a controller that proposes the next intensity. RT08 (planner) proposes an increase only when the advancement criterion for the previous step is satisfied and the stop criterion is not; RT09 (assurance kernel) refuses to start a protocol while the patient record shows an uncompensated state, since applying a stressor then is contraindicated (A17, A18); RT07 raises the A21 obligation to monitor for adverse response at each step; RT12 records each step and decision for later audit. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, and a graded protocol reaches the predicates as an ordinary intervention through P007 ActionAdmissible and P018 MechanismMatched.

## 19. Executable check
`next_step(protocol, responses)` refuses to advance when the previous step's advancement criterion is unmet, refuses to advance when an adverse response meeting the stop criterion is recorded, refuses a protocol with no stop criterion or no declared target adaptation, and refuses to start when the system state is recorded as uncompensated or acutely unstable.

## 20. Falsifier
If, in a protocol run with adequate progression and adherence, a matched challenge after the course showed no change in capacity or in the response to the stressor, while a comparison condition without the graded stressor changed equally, the intervention would have done nothing in that setting. For the extinction account specifically, if return of fear were abolished by exposure rather than merely reduced, the inhibitory-learning model cited in field 8 would be wrong.

## 21. Competency questions
- What is the next intensity, and does the previous step's response allow advancing?
- Is the intended effect adaptation, extinction, or threshold raising, and what measurement would show it?
- At what intensity does the stressor stop building capacity and start causing damage?

## 22. Axiom bindings
- A16 Intervention rationale: the target, rationale, expected response and monitoring criterion are declared before the first step.
- A19 Sequence semantics: the steps are dependencies conditional on the previous response, not a narrative order.
- A21 Adverse response monitoring: benefit and harm are watched together at every step, which is the stop rule.
- A30 Counterexample obligation: the record states what would show the progression to be doing nothing.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0430.
- S2: Garber CE, Blissmer B, Deschenes MR, Franklin BA, Lamonte MJ, Lee IM, Nieman DC and Swain DP, 2011, American College of Sports Medicine position stand: quantity and quality of exercise for developing and maintaining cardiorespiratory, musculoskeletal, and neuromotor fitness in apparently healthy adults, Medicine and Science in Sports and Exercise 43(7):1334 to 1359; page for the progression principle to confirm.
- S3: Craske MG, Kircanski K, Zelikowsky M, Mystkowski J, Chowdhury N and Baker A, 2008, Optimizing inhibitory learning during exposure therapy, Behaviour Research and Therapy 46(1):5 to 27.
- S4: PALISADE Group of Clinical Investigators (Vickery BP, Vereda A, Casale TB et al.), 2018, AR101 oral immunotherapy for peanut allergy, New England Journal of Medicine 379(21):1991 to 2001.
- S5: Brunton LL and Knollmann BC (editors), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapter on pharmacodynamics, tolerance and desensitization; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the definition packs two different mechanisms into one class, inducing adaptation (training, immunotherapy) and extinguishing a maladaptive response (exposure therapy); they share a protocol shape and a progression rule but not a mechanism, and a profile that computes with this class must declare which one it means. Release finding: the definition does not require that each increase be conditional on the previous response, which is what separates graded exposure from a fixed ramp; field 4 adds that condition as authoring judgment. The 10 percent per week progression rule in field 16 is widely repeated in practice but the author could not confirm a specific sourced statement of it, so it is marked as authoring judgment rather than cited. Wanted relation: "applies stressor to", since BCSOR:019 perturbed by reads the wrong way round for an intervention that deliberately delivers the perturbation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
