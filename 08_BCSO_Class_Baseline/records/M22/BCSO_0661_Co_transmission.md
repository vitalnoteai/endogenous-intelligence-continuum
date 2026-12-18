---
id: BCSO:0661
label: Co-transmission
module: M22
parent: BCSO:0638
constraints: A01, A02, A09, A34
predicates: none
links:
  - BCSOR:001 BCSO:0637 | has part: a co-transmission event has two or more signalling messengers as its released parts
  - BCSOR:003 BCSO:0656 | co-transmission participates in synaptic transmission where the emitter is a neuron and the receivers are postjunctional
  - BCSOR:121 BCSO:0653 | modulates: the minor co-transmitter typically changes the receiver's sensitivity to the principal one rather than driving the response alone
  - BCSOR:027 BCSO:0649 | moderated by: the proportion released depends on the firing pattern, so phasic burst activity changes the messenger mix
  - BCSOR:024 BCSO:0329 | sustained high-frequency co-release contributes to a vasoconstrictor response that does not resolve when the principal transmitter is blocked, an intervention-resistant state
  - BCSOR:064 BCSO:0858 | maps to: one output channel carrying several separable payloads corresponds to a multiplexed communication channel (heuristic)
---
# BCSO:0661 Co-transmission

## 1. Identity
ID BCSO:0661, label Co-transmission, module M22 Signalling & Neuromodulation, parent BCSO:0638 Signalling process (RC-3.0 draft addition, Tier 3).
Definition: "Release of two or more messengers by one emitter, often with activity-dependent proportions, so one output channel carries several separable signals."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, a subclass of Signalling process, individuated by the emitter and the set of messengers released together. Parent fits; what is added is multiplicity of messengers from one emitter. [authoring judgment]

## 3. Scope and distinctions
An instance requires one emitter releasing two or more messengers that act on separable receptors at the same junction: sympathetic postganglionic nerves releasing noradrenaline with ATP and neuropeptide Y; hypothalamic parvocellular neurons releasing corticotropin-releasing hormone with vasopressin; motor neurons releasing acetylcholine with calcitonin gene-related peptide.
- Signalling process BCSO:0638 (parent): any emitter-messenger-receiver process, including single-messenger ones.
- Signalling axis BCSO:0655: a chain of emitters and receivers across levels; co-transmission is one emitter's output, not a chain.
- Co-administration and pharmacodynamic interaction BCSO:0407: two agents given by an external agent; co-transmission is endogenous release from one emitter.
- Second messenger BCSO:0650: inside the receiver; co-transmitters are released into the junction.
- Volume transmission BCSO:0659: concerns the spatial spread of a messenger, which a co-transmitter pair may differ in (the peptide often spreads further than the small-molecule transmitter).

## 4. Necessary conditions
- One emitter. Two adjacent emitters releasing different messengers is convergence, not co-transmission.
- Two or more messengers released by that emitter in the same events.
- Separable receiver-side actions: the messengers act at different receptors, so their contributions can in principle be dissociated pharmacologically. Remove separability and the pair is indistinguishable from a single signal.
- A declared junction or receiver population (A01) and time index (A02).

## 5. Required attributes
- `emitter_ref`, `messenger_refs[]` with the receptor each acts at, `junction_ref`.
- `release_pattern` (firing frequency, burst structure) and `proportion` per messenger at that pattern, with time index (A02).
- `vesicle_class` where known (small clear versus large dense-core), `declared_units` for each proportion (A34).

## 6. Connections
- is_a BCSO:0638 Signalling process (parent).
- has part (BCSOR:001) BCSO:0637 Signalling messenger: the released messengers are the parts of the event.
- participates in (BCSOR:003) BCSO:0656 Synaptic transmission: neuronal co-transmission occurs within synaptic and neuroeffector transmission.
- modulates (BCSOR:121) BCSO:0653 Signal sensitivity: the minor co-transmitter typically shifts the receiver's sensitivity to the principal messenger.
- moderated by (BCSOR:027) BCSO:0649 Phasic signalling: burst firing changes the released proportions.
- causes (BCSOR:024) BCSO:0329 Intervention resistance: a component carried by a co-transmitter is not abolished by blocking the principal transmitter's receptor.
- maps to (BCSOR:064) BCSO:0858 Communication channel: one channel carrying several payloads.

## 7. Domain profile bindings
Not warranted: co-transmission is a mechanistic description of an emitter, and no clinical terminology, laboratory code or anatomical ontology has a term for a multi-messenger release event.

## 8. Physiological exemplar
Sympathetic postganglionic nerves supplying blood vessels release noradrenaline together with ATP and neuropeptide Y; ATP mediates the rapid purinergic component of the vasoconstrictor response through P2X receptors, noradrenaline the slower alpha-1 component, and neuropeptide Y a long-lasting component and a potentiation of the noradrenergic response [S1, high] [S2, high]. Release of the peptide is relatively favoured at high firing frequencies and in bursts, because large dense-core vesicles need more sustained calcium entry than small clear vesicles [S1, moderate] [S2, moderate]. In the haemorrhage exemplar, intense sympathetic drive is exactly the condition in which the peptide component becomes substantial [authoring judgment].

## 9. Failure and pathophysiology
Reasoning fails when a junction is modelled as single-channel: blocking the principal transmitter's receptor leaves the co-transmitted components intact, which presents as partial or absent response to an apparently correct antagonist [S2, moderate]. Chronic high sympathetic activity, as in heart failure, is associated with raised circulating neuropeptide Y, consistent with a shift toward the peptide component under sustained drive [S3, moderate]. A second failure is depletion: the peptide pool refills more slowly than the small-molecule pool, so prolonged drive changes the mix over hours (A09, one manifestation from several mechanisms).

## 10. Observables and measurement
Separable components are demonstrated pharmacologically, by removing one receptor at a time and measuring the residual response (for example the alpha-blockade-resistant component of nerve-evoked vasoconstriction) [S2, high]. Plasma neuropeptide Y immunoreactivity is measurable and rises with intense sympathetic activation, but circulating levels are an indirect spill-over observable, not a junctional concentration (A03) [S3, moderate]. Vesicle class is assessed by electron microscopy in research settings only [S1, moderate].

## 11. Temporal behaviour
The three components of sympathetic vasoconstriction have distinct time courses: the purinergic component is fastest (hundreds of milliseconds to seconds), the noradrenergic component develops over seconds, and the neuropeptide Y component lasts minutes and outlasts the stimulus [S1, high] [S2, moderate]. Mix shifts with firing pattern within seconds; peptide store depletion and resynthesis act over hours [S1, moderate].

## 12. Clinical reasoning use
Question: if I block the receptor for the principal transmitter, how much of this response remains? The error from ignoring co-transmission is concluding that a response is not sympathetically mediated because an alpha-blocker did not abolish it, or expecting complete reversal from a single-receptor antagonist [S2, high]. It is also why the intensity of drive matters, not just its presence: the same nerve carries a different message mix at 2 Hz and at 10 Hz bursts [S1, moderate].

## 13. Intervention and pharmacological evidence
- A component of nerve-evoked vasoconstriction persists during alpha-adrenoceptor blockade and is attributable to co-released ATP and neuropeptide Y, which is direct mechanistic evidence that one junction carries several pharmacologically separable signals [Evidence: mechanistic] [S2, high].
- No licensed intervention targets the co-transmitted peptide components in shock; vasopressor practice acts on the adrenergic and vasopressin pathways, and the Surviving Sepsis Campaign recommends adding vasopressin to noradrenaline rather than targeting a co-transmitter [Evidence: guideline] [S4, high].
- Clinically, a partial response to a receptor-selective antagonist should prompt reconsideration of the mechanism rather than dose escalation alone (A20) [Evidence: expert consensus] [S5, moderate].

## 14. Non-biological realization
A single message channel whose payload composition depends on load: a logging or telemetry link that emits a terse record at low rates and attaches a verbose diagnostic payload when the event rate crosses a threshold, so the receiver gets a different mix at different intensities [authoring judgment]. Mapping kind: functional; TM0. The mapping holds for multiplexing and for intensity-dependent payload; it does not carry the different diffusion ranges of the messengers, which has no counterpart unless the channel has differently scoped subscribers.

## 15. Mathematical representation
The receiver response is a sum over co-transmitters: R(f) = Σ_i w_i(f)·E_i(c_i), where f is firing frequency, c_i the junctional concentration of messenger i and w_i(f) its activity-dependent release weight; w_peptide(f) is sigmoid in f with a higher threshold than w_small(f), so the peptide share p(f) = w_pep(f)/Σ_i w_i(f) increases with f. Blockade of receptor j sets E_j to zero and leaves R_res(f) = Σ_{i≠j} w_i(f)·E_i(c_i), the residual response.

## 16. Parameters and ranges
- number of messengers released by one emitter in an instance | n_cotx | 2 or more | count | [authoring judgment]
- firing frequency above which large dense-core vesicle (peptide) release is favoured | f_pep | above about 5 | Hz | [S1, moderate]
- duration of the neuropeptide Y component of nerve-evoked vasoconstriction | t_NPY | minutes | min | [S1, moderate]
- peptide share of the junctional signal at low tonic firing | p_pep_low | low, agent-specific and preparation-specific | dimensionless | [authoring judgment]

## 17. Computational realization
A `CoTransmissionEvent` record `{emitter, junction, messengers[{ref, receptor, weight_at_frequency}], firing_pattern, time}` and a response composer that sums per-messenger effects. RT03 resolves each messenger and its receptor; RT05 refuses a claim that blocking one receptor abolishes the junction's output when more than one messenger is declared; RT07 (planner) carries the residual-response expectation into the intervention rationale; RT11 monitors for a residual response after blockade rather than scoring it as nonresponse to the antagonist. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Co-transmission constrains P018 MechanismMatched: an intervention matched to one messenger's receptor is matched to only part of the junction's mechanism, which must be stated in the rationale. It also feeds P017 ReassessmentRequired, since a partial response at an adequate antagonist exposure is the expected signature of a co-transmitted component rather than of underdosing.

## 19. Executable check
`validate_cotransmission(e)` requires at least two messengers each with a declared receptor, a declared emitter and junction, and release weights tied to a firing pattern. It refuses an instance with one messenger, refuses two messengers declared without distinct receptors (not separable, so not an instance), refuses a complete-blockade claim when an unblocked co-transmitter is declared, and returns UNKNOWN when release proportions are not tied to a firing pattern.

## 20. Falsifier
If nerve-evoked vasoconstriction in a preparation were completely abolished by selective alpha-adrenoceptor blockade at a concentration verified to produce full occupancy, with no residual purinergic or peptidergic component at any firing frequency, the class would not apply to that junction and the sympathetic exemplar would be wrong.

## 21. Competency questions
- Which messengers does this emitter release, and at which receptors?
- How much of the response survives blockade of the principal transmitter's receptor?
- Does the messenger mix change at the firing rate this patient's state produces?

## 22. Axiom bindings
- A01 Contextualized identity: the event is declared with its emitter, junction and receiver population.
- A02 State-time binding: release proportions are state values indexed to a firing pattern and time.
- A09 Many-to-many manifestation: one junctional response arises from several messengers, and one messenger contributes to several responses.
- A34 Semantic determinacy: each messenger, its receptor and the unit of its release weight are declared for validation.

## 23. Source register
- S1: Burnstock G, 2004, Cotransmission, Current Opinion in Pharmacology 4(1):47 to 52.
- S2: Lundberg JM, 1996, Pharmacology of cotransmission in the autonomic nervous system: integrative aspects on amines, neuropeptides, adenosine triphosphate, amino acids and nitric oxide, Pharmacological Reviews 48(1):113 to 178.
- S3: Herring N, 2015, Autonomic control of the heart: going beyond the classical neurotransmitters, Experimental Physiology 100(4):354 to 358.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: BCSO-UBSRL RC-2.2 RC-2.2 core, carried into RC-3.0, A_constraints_v3.0.csv, A20 Nonresponse reassessment.

## 24. Known gaps and limitations
The definition's "separable signals" is the load-bearing clause but is not stated as a necessary condition in the row; without it, any emitter that leaks two substances qualifies, so this record treats receptor-level separability as necessary and says so. "Output channel" is an engineering term inside a biological definition, which is unusual for this release and blurs the line the translation note is meant to carry. Release finding: BCSOR:024 causes was used to reach Intervention resistance BCSO:0329 because no relation expresses "accounts for the residual effect after blockade"; a relation "residual to / leaves residual" or an explicit "partially blocked by" would fit better. The activity-dependence threshold f_pep is a qualitative generalization across preparations and is graded moderate; no single sourced number applies across junctions.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
