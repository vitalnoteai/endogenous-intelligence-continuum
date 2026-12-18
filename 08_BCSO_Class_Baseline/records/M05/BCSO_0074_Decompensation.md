---
id: BCSO:0074
label: Decompensation
module: M05
parent: Transition
constraints: A02, A07, A56
predicates: P004
links:
  - BCSOR:044 BCSO:0065 | follows: decompensation follows a period of compensation
  - BCSOR:069 BCSO:0220 | starts at: the transition has a datable onset
  - BCSOR:028 BCSO:0189 | manifests as: hypotension, altered mentation and falling urine output
  - BCSOR:064 BCSO:0287 | maps to: when the cause is a reflex switch, decompensation is a regime shift
  - BCSOR:057 BCSO:0177 | escalates to: decompensation triggers escalation to higher capability
---
# BCSO:0074 Decompensation

## 1. Identity
ID BCSO:0074, label Decompensation, module M05 Stress, Adaptation & Compensation, RC-3.0 parent Transition.
RC-3.0 definition: "Transition in which compensatory mechanisms can no longer maintain required function or viable state. A decompensation is also a regime shift when the post-transition regime is dynamically distinct from the pre-transition regime, and the record must declare whether it is."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A transition between states: from compensated to uncompensated. Parent Transition fits. [authoring judgment]

## 3. Scope and distinctions
An instance has a before state where P002 Compensated held, an after state where required function or viability is lost, and a cause in the compensatory mechanisms (saturated, exhausted, switched off or overwhelmed).
- Deterioration BCSO:0155: any worsening. Decompensation is the specific worsening caused by failure of compensation.
- Regime shift BCSO:0287: a qualitative change in dynamics. Since RC-3.0 the test is stated in the definition: a decompensation is also a regime shift when the post-transition regime is dynamically distinct from the one before it, and every record must declare whether it is. A reflex switch (phase II) or positive feedback meets the test; a decompensation that only moves the operating point within the same dynamics does not.
- Saturation BCSO:0072 and Exhaustion BCSO:0073: states that cause decompensation.
- Functional loss BCSO:0026: the result, not the transition.

## 4. Necessary conditions
- A prior compensated state (deficit present, function held by compensation).
- A later state with required function or viability lost.
- Compensation insufficient, saturated, exhausted or failed as the reason (P004).
- A declaration of whether the post-transition regime is dynamically distinct from the prior one, that is whether this decompensation is also a regime shift (BCSO:0287). Unknown is an admissible answer; silence is not.

## 5. Required attributes
- `prior_state_ref`, `posterior_state_ref`, `onset_time` (A02), `cause` (saturated, exhausted, reflex switch, overwhelmed, blocked), `function_lost`, `regime_shift` (yes, no, unknown) with the dynamic distinctness it rests on.

## 6. Connections
- is_a Transition (RC-3.0 parent, in M02 as BCSO:0023).
- follows (BCSOR:044) BCSO:0065 Compensation: there is no decompensation without prior compensation.
- starts at (BCSOR:069) BCSO:0220 Onset: the time the function left its target.
- manifests as (BCSOR:028) BCSO:0189 Sign: systolic hypotension, confusion, oliguria.
- maps to (BCSOR:064) BCSO:0287 Regime shift: mapping kind structural; for the phase II switch and the positive feedback of progressive shock the post-transition regime is dynamically distinct, so those instances are declared regime shifts under the RC-3.0 test; instances that are not must say so.
- escalates to (BCSOR:057) BCSO:0177 Escalation: massive transfusion, surgery, senior team.
- Incoming: Viability envelope BCSO:0020 causes it; Positive feedback BCSO:0036, Adaptive burden BCSO:0069, Saturation BCSO:0072 and Exhaustion BCSO:0073 contribute to it.

## 7. Domain profile bindings
Not warranted: "decompensated shock" is a clinical phrase without a single agreed code matching this transition class.

## 8. Physiological exemplar
In haemorrhage beyond about 30 percent of blood volume (ATLS class III to IV), systolic pressure falls [S1, high]. In conscious mammals the fall is often abrupt: a sympathoinhibitory phase II begins near 30 percent loss, with relative or absolute bradycardia, withdrawal of sympathetic vasoconstrictor drive and a profound fall in arterial pressure [S2, moderate]. Barcroft and colleagues showed the same pattern in human volunteers after venesection: fainting with slowing of the heart and forearm vasodilation [S3, moderate].

## 9. Failure and pathophysiology
Causes: saturation of effectors, exhaustion of mediators, reflex switching (phase II), blockade (anaesthetic induction, beta blockade), and positive feedback (coronary hypoperfusion weakening the heart, acidosis reducing vascular tone) [S2, moderate] [S4, high]. The reasoning failure found in the case test: at phase II heart rate falls (in the synthetic case from 128 to 88 beats/min) while pressure collapses, so a heart-rate-only effort measure reads "effort down" at the onset of decompensation. Detection must key on the regulated function and multi-channel effort, not on heart rate. [authoring judgment]

## 10. Observables and measurement
Fall of MAP below target (mmHg), systolic below about 90 mmHg, falling or paradoxically slowing heart rate with hypotension, rising lactate and base deficit (mmol/L), falling urine output (mL/kg/h), reduced consciousness [S1, high] [S5, moderate].

## 11. Temporal behaviour
Can be abrupt (minutes, reflex switch) or gradual (hours, exhaustion). Below the regime boundary it may become irreversible, so recovery does not simply retrace the path (A56) [S4, high].

## 12. Clinical reasoning use
Question: has compensation failed, and why? The error from ignoring the class is reading a falling heart rate in a bleeding patient as improvement. In conscious mammals a relative bradycardia with hypotension marks severe hypovolaemia (about 30 percent loss), not resolution [S2, moderate]; carrying this to the trauma bay is an extrapolation [authoring judgment].

## 13. Intervention and pharmacological evidence
Haemorrhage control and balanced blood-product resuscitation, with activation of a massive transfusion protocol [Evidence: guideline] [S1, high]. In PROPPR, 1:1:1 versus 1:1:2 plasma:platelet:red cell ratios did not differ in 24-hour or 30-day mortality, but 1:1:1 achieved haemostasis more often and reduced deaths from exsanguination at 24 hours [Evidence: RCT] [S6, high].

## 14. Non-biological realization
A cascading blackout after reserves are used up and protective relays trip. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A transition event at t* where Compensated(Z_{t*−}) = TRUE and [y(t*) ∉ Y_target or x(t*) ∉ viability kernel] with cause ∈ {saturated, exhausted, switched, failed}. [S7, high]

## 16. Parameters and ranges
- loss at which hypotension usually appears (ATLS class III) | L_hypo | above 30 | percent of blood volume | [S1, high]
- loss at phase II onset in conscious mammals | L_phaseII | about 30 | percent of blood volume | [S2, moderate]
- systolic pressure commonly used as hypotension threshold | SBP_hypo | 90 | mmHg | [S1, high]
- base deficit, severe shock category | BD | above 10 | mmol/L | [S5, moderate]

## 17. Computational realization
A transition event produced by comparing consecutive states. It is what P004 Decompensated detects [S7, high]. RT05 evaluates P004 from the regulated function and the compensated status of the prior state, not from a single effort channel; a fall in effort coinciding with a fall in function is a P004 candidate, never a relief signal. RT11 opens an escalation obligation on detection. [authoring judgment]

## 18. Predicate roles
- P004 Decompensated(Z_t-1, Z_t, Profile): this class is the output; P004 names BCSO:0074 in its RC-3.0 source basis [S7, high]. Inputs are P002 Compensated at t−1 and the function and viability at t.

## 19. Executable check
`decompensated(z_prev, z_now)` returns TRUE, FALSE or UNKNOWN. It refuses to evaluate without a prior state (no transition without a before), refuses to call a fall in heart rate with falling pressure "improvement", refuses a decompensation record that does not declare whether the post-transition regime is dynamically distinct, and returns UNKNOWN if the prior compensated status is UNKNOWN.

## 20. Falsifier
If, in monitored haemorrhage, function loss occurred without any prior period in which function was held by measurable compensation, then those events are not decompensation in this sense.

## 21. Competency questions
- Has compensation failed, when, and by which route?
- Does a falling heart rate here mean recovery or failure?
- Is the change reversible with volume?

## 22. Axiom bindings
- A02 State-time binding: the transition has an onset between two time-indexed states.
- A07 Compensation distinction: decompensation exposes the deficit that compensation masked.
- A56 Regime awareness: across this transition, dynamics are not assumed reversible.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, classes of haemorrhage (chapter/page not verified); verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S3: Barcroft H, Edholm OG, McMichael J and Sharpey-Schafer EP, 1944, Posthaemorrhagic fainting: study by cardiac output and forearm flow, Lancet 243(6294):489 to 491, doi:10.1016/S0140-6736(00)74173-0; verified 2026-12-18.
- S4: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; circulatory shock, progressive and irreversible shock (chapter/page not verified); verified 2026-12-18.
- S5: Mutschler M et al., 2013, Renaissance of base deficit for the initial assessment of trauma patients: a base deficit-based classification for hypovolemic shock developed on data from 16,305 patients derived from the TraumaRegister DGU, Critical Care 17(2):R42.
- S6: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5).
- S7: BCSO-UBSRL RC-3.0 release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P002, P003, P004.

## 24. Known gaps and limitations
Source check 2026-12-18: S2 (Schadt and Ludbrook 1991) does not state vagal mediation of phase II; fields 8 and 12 reworded to its terms, and the trauma-bay extrapolation in field 12 marked authoring judgment. S3 (Barcroft et al. 1944) was matched by title, journal metadata and the companion 1945 J Physiol paper; its full text was not read.
Finding from the case test: P004 detection in the gate run keyed on function leaving target, which works; but the effort proxy (heart rate) inverts at the same moment, so P003 flips to FALSE at decompensation. RC-3.0 answers this in the predicate table: P003 now states that control effort is assessed on profile-named channels, not a single proxy, and that a fall in an effort proxy at a step where P004 is TRUE shall not be read as strain resolving [S7, high]. "Can no longer" implies a capacity judgment the transition record alone cannot verify.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
