---
id: BCSO:0634
label: Modulatory state
module: M22
parent: BCSO:0016
constraints: A01, A02, A08, A53
predicates: none
links:
  - BCSOR:001 BCSO:0633 | has part: the tonic levels of modulatory signals are the components of the state
  - BCSOR:007 BCSO:0305 | has state variable: each modulatory channel's tonic level is a slow parameter of the rest of the system
  - BCSOR:027 BCSO:0520 | moderated by: the modulatory state changes the concentration-response relationship of agents acting in it
  - BCSOR:121 BCSO:0021 | modulates: the modulatory state sets the operating point around which behaviour is evaluated
  - BCSOR:001 BCSO:0630 | has part: arousal is one dimension of the modulatory state
---
# BCSO:0634 Modulatory state

## 1. Identity
ID BCSO:0634, label Modulatory state, module M22 Signalling & Neuromodulation, parent BCSO:0016 System state (RC-3.0 draft addition, Tier 1).
Definition: "System state defined by the joint tonic levels of modulatory signals, setting the operating mode of processing networks."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A time-indexed state: a vector of slowly varying levels. Parent System state BCSO:0016 fits exactly, since the class is a configuration of relevant variables sufficient for a declared analysis. [authoring judgment]

## 3. Scope and distinctions
An instance is the joint modulatory context at a time: for a bleeding patient, high sympathetic tone, raised circulating catecholamines, raised vasopressin and angiotensin II, raised cortisol; for a sedated ICU patient, reduced noradrenergic and cholinergic tone under dexmedetomidine and opioid.
- Modulatory signal BCSO:0633: one channel. The state is the joint levels.
- Arousal state BCSO:0630: one dimension of it (global activation), which the release makes a child of this class.
- Operating point BCSO:0021: the state around which behaviour is evaluated. The modulatory state is what fixes which operating point the system is at.
- System state BCSO:0016 (parent): the whole configuration; this is the modulatory slice.
- Baseline state BCSO:0462: a reference state of any kind, including a modulatory one.

## 4. Necessary conditions
- Two or more modulatory channels with declared tonic levels (one channel alone is a signal, not a state).
- A time index (A02).
- A set of receivers whose processing mode these levels jointly set.

## 5. Required attributes
- `channels[]`: each with identity, tonic level, unit and measurement basis.
- `receivers[]` or the network whose mode is set; `scale` (A53); `time` (A02); `reference` (the baseline against which levels are read).

## 6. Connections
- is_a BCSO:0016 System state (parent).
- has part (BCSOR:001) BCSO:0633 Modulatory signal: each channel's tonic level is a component.
- has state variable (BCSOR:007) BCSO:0305 Parameter: relative to fast processing, each tonic level is a slow parameter rather than a state of the fast dynamics.
- moderated by (BCSOR:027) BCSO:0520 Concentration-response relationship: the same agent concentration gives a different response in a different modulatory state.
- modulates (BCSOR:121) BCSO:0021 Operating point: the state fixes the operating point around which responses are evaluated.
- has part (BCSOR:001) BCSO:0630 Arousal state: the global activation dimension.

## 7. Domain profile bindings
Not warranted: no terminology encodes a joint modulatory vector; profiles encode the individual analytes and the clinical states (sedation score, delirium) that partially observe it.

## 8. Physiological exemplar
Class II to III haemorrhage: sympathetic outflow high, plasma catecholamines several-fold above baseline, vasopressin and angiotensin II raised, cortisol raised through the hypothalamic-pituitary-adrenal axis [S1, high]. This is the state in which a vasopressor is given, and it is why an exogenous catecholamine adds to an already near-maximal adrenergic drive rather than acting on a naive system [S2, high] [authoring judgment].

## 9. Failure and pathophysiology
States that are themselves pathological: sustained high sympathetic and cortisol tone (allostatic load BCSO:0070), the low-responsiveness state of prolonged shock, and iatrogenic states such as deep sedation with anticholinergic burden [S1, moderate] [S3, moderate]. The reasoning failure is reading a drug response, or a neurological examination, without the modulatory state it was measured in, so a blunted response is attributed to the disease (A08: adequacy is not read from output alone) [authoring judgment].

## 10. Observables and measurement
Partially observable. Clinically through composite scales (Richmond Agitation-Sedation Scale, Glasgow Coma Scale), autonomic proxies (heart rate variability, pupil diameter), and assays of individual channels (catecholamines nmol/L, cortisol nmol/L) [S1, moderate] [S4, moderate]. No validated instrument measures the joint vector, so the state is usually declared from a few channels plus medications given (A12 requires the unknown channels to stay explicit). [authoring judgment]

## 11. Temporal behaviour
Minutes to hours for catecholaminergic and vasopressin components; hours for cortisol and the circadian component; days for the shift in responsiveness seen in prolonged critical illness [S1, high] [S3, moderate]. The state is slow relative to the processing it sets, which is what makes it usable as a parameter (field 15). [authoring judgment]

## 12. Clinical reasoning use
Question: in what modulatory context is this observation or drug response being interpreted? Ignoring the class produces two common errors: comparing a response obtained under sedation with one obtained awake, and expecting a naive dose-response from a patient whose endogenous drive is already maximal [S2, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
The state changes the response to the drug: in septic shock, adding vasopressin to noradrenaline reduces noradrenaline requirement, which is consistent with a saturated adrenergic channel and an available non-adrenergic one [Evidence: RCT] [S5, high] [Evidence: guideline] [S6, high]. Sedation strategy shifts the state deliberately, and lighter sedation targets are recommended in ventilated adults [Evidence: guideline] [S4, high].

## 14. Non-biological realization
The current hyperparameter vector of a running agent: temperature, step size, discount factor and gating settings together, which fix its operating mode without being part of its data path [authoring judgment]. Mapping kind: control; TM0. The mapping is honest for "slow parameters set the mode of fast computation" and stops at biology's coupling between channels, which hyperparameters do not usually have.

## 15. Mathematical representation
A vector m(t) = (m_1, …, m_k) of tonic levels whose dynamics are slow relative to the modulated process: the system is ẋ = f(x, u; m), ṁ = εh(x, m) with ε ≪ 1, so m is a parameter on the fast time scale and a state on the slow one (A53). Response to an agent is E(c; m), which is why the dose-response relation is state-indexed.

## 16. Parameters and ranges
- number of channels declared in a profile's modulatory vector | k | 2 or more | count | [authoring judgment]
- time-scale separation between modulatory state and modulated process | epsilon | below about 0.1 | dimensionless | [authoring judgment]
- catecholamine elevation in haemorrhagic stress relative to baseline | r_cat | several-fold | dimensionless | [S1, moderate]
- cortisol time scale of change | tau_cortisol | hours | h | [S1, high]
- sedation depth target recommended in ventilated adults | RASS_target | −2 to 0 (light sedation) | RASS points | [S4, high]

## 17. Computational realization
A `ModulatoryState` vector in the runtime state Z_t, versioned with the rest of the state and attached to every response measurement made under it. RT06 stores it so that a later comparison of responses can check they were taken in comparable states; RT05 refuses a dose-response or examination comparison across materially different modulatory states without declaring the difference; RT11 flags a change in the vector as a context change that invalidates cached response expectations; RT03 resolves which channels the profile requires. [authoring judgment]

## 18. Predicate roles
No predicate names Modulatory state in its source basis. It is part of the Z_t that every predicate reads, and specifically the context in which P002 Compensated and P003 StrainedCompensation judge effort: a high modulatory state is itself evidence of control effort above baseline [S7, high]. [authoring judgment]

## 19. Executable check
`validate_modulatory_state(m)` refuses a state with fewer than two declared channels, refuses a channel without unit or reference baseline, refuses an undated state (A02), and refuses a comparison of two drug responses taken in states that differ on a profile-declared channel without an explicit adjustment.

## 20. Falsifier
If the same agent concentration produced the same response magnitude across states that differed widely on the declared channels, those channels do not set the operating mode for that response, and the state as declared is not doing the work this record attributes to it.

## 21. Competency questions
- What modulatory state was this observation or response measured in?
- Which channel is already saturated, and which is still available?
- Is the behavioural change a change of content or a change of mode?

## 22. Axiom bindings
- A01 Contextualized identity: the state is declared for a named network and context.
- A02 State-time binding: the vector is time indexed.
- A08 Health beyond output: an in-range output measured in a heavily modulated state is not evidence of health.
- A53 Scale binding: the state is a parameter on the fast scale and a state on the slow one, so the scale of each claim is declared.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; autonomic, adrenocortical hormone and circulatory shock chapters; edition and page to confirm.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenergic agonists and vasopressin chapters; edition and page to confirm.
- S3: Van den Berghe G, 2016, On the neuroendocrinopathy of critical illness: perspectives for feeding and novel treatments, American Journal of Respiratory and Critical Care Medicine 194(11):1337 to 1348.
- S4: Devlin JW et al., 2018, Clinical practice guidelines for the prevention and management of pain, agitation/sedation, delirium, immobility, and sleep disruption in adult patients in the ICU, Critical Care Medicine 46(9):e825 to e873.
- S5: Russell JA et al., 2008, Vasopressin versus norepinephrine infusion in patients with septic shock (VASST), New England Journal of Medicine 358(9):877 to 887.
- S6: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S7: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P002 and P003.

## 24. Known gaps and limitations
The release makes Arousal state BCSO:0630 a child of this class, but arousal is a dimension of the vector rather than a kind of vector, so the subclass reading is strained: a one-dimensional projection is being treated as a narrower state. "Joint tonic levels" also excludes the phasic structure, although loss of phasic contrast at high tonic level is one of the clinically important facts about modulatory context. Wanted links (Tier 2): BCSOR:001 has part BCSO:0658 Tonic signalling; BCSOR:117 has quality BCSO:0645 Mobilization-restoration balance.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
