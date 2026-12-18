---
id: BCSO:0654
label: Signal termination
module: M22
parent: BCSO:0014
constraints: A02, A14, A42
predicates: none
links:
  - BCSOR:111 BCSO:0638 | inhibits: termination ends the signalling process it acts on
  - BCSOR:102 BCSO:0222 | indicator of: the termination rate determines the duration of the signal
  - BCSOR:121 BCSO:0649 | modulates: how fast a signal terminates sets whether brief events can be encoded
  - BCSOR:026 BCSO:0577 | mediated by: for circulating messengers, termination is mediated by clearance
  - BCSOR:019 BCSO:0637 | perturbed by: reuptake and degradation act on the messenger whose action they end
---
# BCSO:0654 Signal termination

## 1. Identity
ID BCSO:0654, label Signal termination, module M22 Signalling & Neuromodulation, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 2).
Definition: "Process ending a messenger's action by degradation, reuptake, sequestration, receptor internalisation or clearance, thereby setting signal duration and temporal resolution."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process that ends another process. Parent Process BCSO:0014 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the messenger, the mechanism and the resulting duration: noradrenaline reuptake by the noradrenaline transporter at the synapse; acetylcholine hydrolysis by acetylcholinesterase; hepatic and renal clearance of a circulating hormone.
- Clearance BCSO:0577: the kinetic constant for removal from a reference fluid; it is how termination is quantified for circulating messengers, which the record links.
- Desensitization BCSO:0328: loss of responsiveness with the messenger still present; termination removes the messenger or its receptor.
- Elimination BCSO:0597: removal of an agent from the body; termination includes local mechanisms such as reuptake that do not eliminate.

## 4. Necessary conditions
- A mechanism that ends the messenger's action at the receiver.
- A resulting finite signal duration; a signal that does not terminate cannot encode discrete events.

## 5. Required attributes
- `messenger_ref`, `mechanism` (degradation, reuptake, sequestration, internalisation, clearance), `rate constant or half-life` with unit (A42), `site`, `time` (A02).

## 6. Connections
- inhibits (BCSOR:111) BCSO:0638 Signalling process: termination is what ends the process.
- indicator of (BCSOR:102) BCSO:0222 Duration: the termination rate determines how long the signal lasts.
- modulates (BCSOR:121) BCSO:0649 Phasic signalling: fast termination is a precondition for event-locked transients.
- mediated by (BCSOR:026) BCSO:0577 Clearance: for circulating messengers, termination is realised as clearance.
- perturbed by (BCSOR:019) BCSO:0637 Signalling messenger: read as acting on the messenger whose action it ends.

## 7. Domain profile bindings
Not warranted: termination mechanisms are enzyme and transporter activities coded in molecular resources, not as clinical concepts in a domain profile.

## 8. Physiological exemplar
Released noradrenaline is removed from the synaptic cleft mainly by reuptake through the noradrenaline transporter, with metabolism by monoamine oxidase and catechol-O-methyltransferase; this is why synaptic noradrenergic signalling can follow fast events [S1, high]. Infused noradrenaline has a plasma half-life of a few minutes, so an infusion can be titrated and stops acting quickly when paused, which is why it is given by continuous infusion through a dedicated line [S2, high].

## 9. Failure and pathophysiology
Impaired termination prolongs signalling: acetylcholinesterase inhibition by organophosphates causes a cholinergic crisis; reduced hepatic or renal clearance in shock prolongs agent action [S1, high] [S2, moderate]. Reasoning fails when an unchanged effect after stopping an agent is attributed to irreversible harm rather than to slow termination, or the reverse [authoring judgment].

## 10. Observables and measurement
Measured as decay of messenger concentration after release stops (half-life in seconds to hours), as clearance in volume per time, or as enzyme activity (for example plasma cholinesterase activity) [S2, high].

## 11. Temporal behaviour
Milliseconds for enzymatic hydrolysis at the synapse, seconds for reuptake, minutes for plasma catecholamine clearance, hours for hormones with carrier binding; the termination time scale bounds the signal's temporal resolution [S1, high] [S2, high].

## 12. Clinical reasoning use
Question: how fast does this signal stop when its source stops? The answer sets the titration interval and the washout wait, and explains why a short-acting agent is preferred where control must be reversible [S2, high].

## 13. Intervention and pharmacological evidence
Esmolol has an elimination half-life of about 9 minutes because of rapid hydrolysis by red cell esterases, which is why it is used where beta-blockade must be quickly reversible [Evidence: mechanistic] [S3, high]. Reuptake and degradation inhibitors (noradrenaline reuptake inhibitors, monoamine oxidase inhibitors, acetylcholinesterase inhibitors) act by slowing termination rather than by adding messenger [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
A message time-to-live, the decay of a modulatory variable, or the reset of an accumulator; together these set the bandwidth of a control channel [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
First-order case: dc/dt = −k_off·c with half-life t_half = ln2/k_off; for circulating messengers k_off = CL/V. Saturable case: dc/dt = −V_max·c/(K_m + c), which gives concentration-dependent half-life. [authoring judgment]

## 16. Parameters and ranges
- plasma half-life of infused noradrenaline | t_half_NE | about 2 to 3 | min | [S2, high]
- elimination half-life of esmolol | t_half_esmolol | about 9 | min | [S3, high]
- first-order termination rate constant | k_off | ln2 divided by the messenger's half-life | 1/min | [authoring judgment]

## 17. Computational realization
A termination descriptor `{messenger, mechanism, k_off or CL and V, site}` attached to each signalling channel. RT04 refuses a half-life without a unit; RT05 refuses a signalling claim with no termination mechanism; RT07 uses t_half to set titration and washout intervals and to decide whether a channel can carry fast events. [authoring judgment]

## 18. Predicate roles
No predicate names Signal termination in its source basis. Termination time underlies the washout reasoning behind P017 ReassessmentRequired and the reversibility judgment in P007 ActionAdmissible [S4, high]. [authoring judgment]

## 19. Executable check
`validate_termination(t)` refuses a mechanism with no rate constant or half-life, refuses a half-life without a unit, and refuses the claim that a channel encodes sub-second events when its termination half-life is minutes.

## 20. Falsifier
If the messenger's action at the receiver persisted unchanged after the declared termination mechanism was blocked and the messenger source stopped, that mechanism does not terminate this signal.

## 21. Competency questions
- How quickly does this signal end once release stops?
- Is the channel fast enough for the control task, and how long must washout be?

## 22. Axiom bindings
- A02 State-time binding: termination is defined over a time course.
- A14 Causal-claim burden: attributing termination to a mechanism needs the blockade evidence.
- A42 Measurement determinacy: rate constants and half-lives carry quantity kind and unit.

## 23. Source register
- S1: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; neurotransmission, adrenergic and cholinergic pharmacology chapters; edition and page to confirm.
- S2: DailyMed, United States National Library of Medicine, norepinephrine bitartrate injection prescribing information, https://dailymed.nlm.nih.gov; label section on clinical pharmacology; accessed version to confirm.
- S3: DailyMed, United States National Library of Medicine, esmolol hydrochloride injection prescribing information, https://dailymed.nlm.nih.gov; clinical pharmacology section; accessed version to confirm.
- S4: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P007 and P017.

## 24. Known gaps and limitations
The definition mixes mechanisms that remove the messenger (degradation, reuptake, clearance) with one that removes the receptor (internalisation); the latter is closer to desensitization and the record keeps both only because the definition does. The two label-sourced half-lives were not opened in this session and are cited from knowledge of the labels, so they are marked for confirmation in the register rather than as verified.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
