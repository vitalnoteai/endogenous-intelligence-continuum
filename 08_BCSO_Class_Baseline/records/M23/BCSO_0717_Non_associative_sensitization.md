---
id: BCSO:0717
label: Non-associative sensitization
module: M23
parent: BCSO:0672
constraints: A02, A03, A53
predicates: none
links:
  - BCSOR:020 BCSO:0062 | sensitization is a learned response to a strong or noxious stressor
  - BCSOR:097 BCSO:0693 | habituation and sensitization are the two coupled processes of dual-process theory, summating to the observed response
  - BCSOR:121 BCSO:0653 | modulates: sensitization raises the receiver's responsiveness to stimuli that were not themselves the sensitizing event
  - BCSOR:026 BCSO:0656 | mediated by: in the Aplysia gill-withdrawal reflex, sensitization is mediated by heterosynaptic facilitation of sensory-to-motor transmission
  - BCSOR:025 BCSO:0080 | contributes to: central sensitization contributes to a pathological state in which pain persists without ongoing tissue injury
  - BCSOR:064 BCSO:0330 | maps to: sensitization in the pharmacological sense (increased response to a repeated stimulus) is the within-release counterpart at the receiver level
---
# BCSO:0717 Non-associative sensitization

## 1. Identity
ID BCSO:0717, label Non-associative sensitization, module M23 Cognition & Learning, parent BCSO:0672 Learning (RC-3.0 draft addition, Tier 3).
Definition: "Non-associative learning in which a strong or noxious stimulus increases subsequent responsiveness to a broad range of stimuli."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, a subclass of Learning; non-associative because no contingency between two stimuli is learned. Parent Learning BCSO:0672 fits. [authoring judgment]

## 3. Scope and distinctions
An instance requires a strong or noxious event, a subsequent increase in responsiveness, and generalization beyond the sensitizing stimulus: tail shock in Aplysia enhancing the gill-withdrawal response to a light siphon touch; an injured patient who flinches from light touch on uninjured skin (secondary allodynia); exaggerated startle after a threatening event.
- Habituation BCSO:0693: the decrement counterpart; the two can act at once on the same response.
- Sensitization BCSO:0330 (M06): the release's general class for increased response to a repeated stimulus, which covers receptor and tissue-level sensitization; this class is its non-associative learning form.
- Associative learning BCSO:0680: requires a learned relation between stimuli or between action and outcome; sensitization does not, and generalizes where conditioning is specific.
- Fear conditioning (an instance of BCSO:0680): cue-specific; sensitization is cue-general. Test: is the enhancement specific to a paired cue?
- Tolerance BCSO:0076 and Desensitization BCSO:0328: the opposite direction at the agent and receptor level.
- Hyperalgesia and allodynia are clinical manifestations of central sensitization, not the class itself.

## 4. Necessary conditions
- A strong, noxious or threatening event (not merely a repeated neutral one).
- A subsequent increase in response magnitude or a fall in response threshold.
- Generalization: the increase applies to stimuli other than the sensitizing one. Remove generalization and the phenomenon is associative, or is local tissue sensitization.
- Not explained by ongoing peripheral drive alone, where the central form is claimed; this is the hard discrimination (A03).
- A declared time index and scale (A02, A53).

## 5. Required attributes
- `sensitizing_event` with intensity and time, `test_stimuli[]` with modality and site.
- `response_measure` before and after, `threshold` before and after (A02).
- `generalization_extent` (which stimuli and sites show the change), `peripheral_drive_state` where central sensitization is asserted, `scale` (A53).

## 6. Connections
- is_a BCSO:0672 Learning (parent).
- responds to (BCSOR:020) BCSO:0062 Stressor: the sensitizing event is a stressor.
- coupled to (BCSOR:097) BCSO:0693 Habituation: in dual-process theory the two summate to produce the observed response.
- modulates (BCSOR:121) BCSO:0653 Signal sensitivity: responsiveness to other stimuli rises.
- mediated by (BCSOR:026) BCSO:0656 Synaptic transmission: heterosynaptic facilitation in the Aplysia exemplar.
- contributes to (BCSOR:025) BCSO:0080 Pathological state: central sensitization sustains pain without ongoing injury.
- maps to (BCSOR:064) BCSO:0330 Sensitization: the within-release counterpart at the receiver level.

## 7. Domain profile bindings
Clinical terminologies code the manifestations rather than the process: allodynia and hyperalgesia have SNOMED CT concepts, and chronic primary pain has an ICD-11 category informed by this mechanism; a profile binds those and keeps the mechanism as the BCSO class (A27) [S5, moderate].

## 8. Physiological exemplar
In Aplysia, a strong tail or neck shock enhances the gill-withdrawal response to a weak siphon touch, and the cellular basis is heterosynaptic facilitation of the sensory-to-motor synapse through serotonergic modulation, cyclic AMP and protein kinase A; with repeated training the same pathway produces a long-lasting form requiring protein synthesis and structural change [S1, high] [S2, high]. In humans, intense or sustained nociceptor input induces central sensitization: an increase in the responsiveness of nociceptive neurons in the central nervous system to normal or subthreshold input, which produces pain outside the injured area and to stimuli that do not normally hurt [S3, high]. In the haemorrhage and trauma exemplar, this is why a patient's pain can extend well beyond the injured tissue and why pain scores do not map onto injury extent [authoring judgment].

## 9. Failure and pathophysiology
This class is itself a protective adaptation that becomes pathological when it persists: central sensitization that outlasts healing underlies a group of chronic pain conditions in which pain is maintained without continuing nociceptive input, so investigation directed at the periphery is negative and treatment aimed there fails [S3, high]. Opioid-induced hyperalgesia is a pharmacologically produced sensitization in which opioid exposure itself raises pain sensitivity, so increasing the dose worsens the state it is meant to treat [S4, moderate]. Kindling in epilepsy is a different sensitization: repeated subthreshold stimulation progressively lowers seizure threshold [S2, moderate]. The reasoning failure is reading escalating pain as escalating injury without testing for generalization.

## 10. Observables and measurement
Response magnitude and threshold before and after the sensitizing event, measured at sites and modalities other than the sensitized one: quantitative sensory testing (mechanical and thermal thresholds), the area of secondary hyperalgesia around an injury, temporal summation of repeated stimuli, and the acoustic startle response [S3, high]. Generalization is the discriminating observable: a change confined to the injured site is peripheral, a change at remote sites is central [S3, high]. A raised pain score is an observation, not the state (A03) [authoring judgment].

## 11. Temporal behaviour
Short-term sensitization in Aplysia lasts minutes to hours after a single shock; repeated training produces long-term sensitization lasting days to weeks and requiring protein synthesis [S1, high] [S2, high]. Human central sensitization appears within minutes to tens of minutes of intense nociceptor input and resolves over hours in acute experimental settings, but persists for months in chronic pain states [S3, high]. Opioid-induced hyperalgesia develops over days to weeks of exposure [S4, moderate].

## 12. Clinical reasoning use
Question: is this increased responsiveness the result of more input or of a changed central gain? The error from ignoring the class is escalating an opioid dose or repeating imaging in a patient whose pain is centrally maintained, and the mirror error is dismissing pain as functional when a specific, testable mechanism is present [S3, high] [S4, moderate]. The class also sets the right expectation for signs of compensation: in the trauma exemplar, enhanced startle and pain responsiveness after a threatening event is a learned change of gain, not evidence of new injury [authoring judgment].

## 13. Intervention and pharmacological evidence
- Perioperative intravenous ketamine, an NMDA receptor antagonist acting on the mechanism of central sensitization, reduces postoperative pain and opioid consumption; a Cochrane review of randomized trials found reduced opioid requirement and pain intensity with low-dose ketamine [Evidence: RCT] [S6, high].
- Opioid-induced hyperalgesia is managed by dose reduction, rotation, or addition of an NMDA antagonist rather than by escalation, which is a direct behavioural consequence of recognizing the mechanism [Evidence: expert consensus] [S4, moderate].
- Gabapentinoids and other agents acting on central excitability are used for pain with features of central sensitization, with benefit that is modest and condition-dependent [Evidence: guideline] [S7, moderate].

## 14. Non-biological realization
Threat-level escalation across detectors: after one confirmed incident, a monitoring system lowers the alerting thresholds of all its detectors, not only the one that fired, so unrelated weak signals now raise alerts; the escalation decays over time or is reset manually [authoring judgment]. Mapping kind: functional; TM0. The mapping carries generalization, threshold change and decay; it does not carry the protein-synthesis-dependent long-term form unless the escalation is persisted to durable configuration.

## 15. Mathematical representation
Response to test stimulus s after a sensitizing event of intensity I at time t_0: R(s, t) = R_0(s)·(1 + σ(I)·exp(−(t − t_0)/tau_sens)·g(s)), where g(s) is the generalization kernel across stimuli and sites (broad for this class, near-delta for associative learning) and σ(I) saturates with intensity. Threshold change is the inverse: θ(t) = θ_0/(1 + σ(I)·exp(−(t − t_0)/tau_sens)). In dual-process form the observed response is the product or sum of a habituation term and this sensitization term, which is why the net direction depends on stimulus intensity: weak repeated stimuli habituate, strong ones sensitize.

## 16. Parameters and ranges
- duration of short-term sensitization in Aplysia after a single sensitizing shock | tau_sens_short | minutes to hours | min | [S1, high]
- duration of long-term sensitization after repeated training | tau_sens_long | days to weeks | day | [S2, high]
- time to onset of central sensitization after intense nociceptor input | t_onset_CS | minutes to tens of minutes | min | [S3, high]
- breadth of the generalization kernel for this class | g_breadth | broad, stimulus-general and site-general | dimensionless | [S3, high]
- intensity dependence of the net dual-process outcome | I_crossover | stimulus-specific and preparation-specific | dimensionless | [authoring judgment]

## 17. Computational realization
A `SensitizationState` record `{sensitizing_event, onset_time, gain_factor, generalization_set[], decay_constant, peripheral_drive_state}` carried alongside the response model, so that a measured response is interpreted against the current gain. RT05 refuses to attribute a rising response to a rising stimulus when a sensitization state is declared and the response has generalized to unexposed sites, and refuses a dose-escalation plan for an agent declared to cause hyperalgesia when that state is active; RT11 monitors thresholds at control sites, not only at the index site; RT07 writes the alternative mechanism into the reassessment plan (A20). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. The class is a trigger for P017 ReassessmentRequired: a paradoxical response, in which more of the intervention produces more of the symptom, is the defining signature of opioid-induced hyperalgesia and must force reassessment rather than escalation. It also bears on P018 MechanismMatched, since an analgesic matched to peripheral nociception is not matched to a centrally maintained mechanism.

## 19. Executable check
`validate_sensitization(s)` requires a declared sensitizing event, a before-and-after response or threshold measure, and at least one test stimulus that was not the sensitizing stimulus. It refuses a claim where the enhancement is confined to the sensitizing stimulus or site (that is local or associative), refuses a central-sensitization claim where ongoing peripheral drive has not been assessed, refuses a dose escalation of an agent flagged as hyperalgesia-inducing while the state is active, and returns UNKNOWN when only the index site was tested.

## 20. Falsifier
If a strong noxious event raised responsiveness only to the stimulus that was itself delivered, with no change at other modalities or sites under adequate testing, the generalization clause of the definition would be wrong and the instance would be associative or local. If Aplysia sensitization occurred with no facilitation of sensory-to-motor transmission, the mechanistic exemplar would be wrong.

## 21. Competency questions
- Has responsiveness increased only where the stimulus was, or elsewhere too?
- Is this escalating pain more input, or more gain?
- Will increasing the current agent's dose improve or worsen this state?

## 22. Axiom bindings
- A02 State-time binding: gain and threshold states are indexed to the time since the sensitizing event.
- A03 Observation-state separation: a higher reported or measured response is an observation that can arise from more input or more gain.
- A53 Scale binding: synaptic-level facilitation and organism-level responsiveness are distinct scales and the aggregation is declared.

## 23. Source register
- S1: Kandel ER, 2001, The molecular biology of memory storage: a dialogue between genes and synapses, Science 294(5544):1030 to 1038.
- S2: Kandel ER, Koester JD, Mack SH and Siegelbaum SA (eds), 2021, Principles of Neural Science, 6th edition, McGraw Hill; cellular mechanisms of implicit memory; edition and page to confirm.
- S3: Woolf CJ, 2011, Central sensitization: implications for the diagnosis and treatment of pain, Pain 152(3 Supplement):S2 to S15.
- S4: Angst MS and Clark JD, 2006, Opioid-induced hyperalgesia: a qualitative systematic review, Anesthesiology 104(3):570 to 587.
- S5: SNOMED International, SNOMED CT concepts for allodynia and hyperalgesia, and World Health Organization ICD-11 chronic primary pain category, https://www.snomed.org and https://icd.who.int.
- S6: Brinck EC et al., 2018, Perioperative intravenous ketamine for acute postoperative pain in adults, Cochrane Database of Systematic Reviews issue 12, CD012033.
- S7: National Institute for Health and Care Excellence, 2021, Chronic pain (primary and secondary) in over 16s: assessment of all chronic pain and management of chronic primary pain, NICE guideline NG193.

## 24. Known gaps and limitations
The label and the definition collide with BCSO:0330 Sensitization in M06, which covers increased response to a repeated stimulus at the receiver and tissue level; the two classes overlap for central sensitization, which is both a learning process and a change in receiver gain, and nothing in the release says which class a given instance belongs to. This record draws the line at learning: an instance is in this class when the change is produced by experience of a strong stimulus and generalizes, and in BCSO:0330 when it is a pharmacological or receptor-level change; the rows should state that. The definition's "broad range of stimuli" is the discriminating clause and should be a necessary condition in the row. Release finding on relations: BCSOR:097 coupled to is the closest available relation for the habituation pairing and is used here, but the dual-process claim is that the two processes summate to one observed response, which deserves a relation such as "summates with" or a general "contrasts with"; three M23 records now report the same gap for contrast classes. BCSOR:064 maps to is used within biology to reach BCSO:0330 because the release has no "narrower sense of / broader sense of" relation for homonym splits, and this is exactly a homonym split made during the expansion.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
