---
id: BCSO:0066
label: Compensatory mechanism
module: M05
parent: Mechanism
constraints: A05, A10, A14
predicates: P002
links:
  - BCSOR:024 BCSO:0065 | causes: the mechanism produces the compensation, under a declared physiological model
  - BCSOR:001 BCSO:0029 | has part: the baroreflex mechanism includes its sensors
  - BCSOR:013 BCSO:0032 | acts through: the mechanism acts through effectors
  - BCSOR:018 BCSO:0072 | constrained by: each mechanism saturates at its limit
---
# BCSO:0066 Compensatory mechanism

## 1. Identity
ID BCSO:0066, label Compensatory mechanism, module M05 Stress, Adaptation & Compensation, RC-3.0 parent Mechanism.
RC-3.0 definition: "A causal process by which compensation is produced."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A mechanism: a causal structure of parts and operations (sensor, controller, effector) that produces compensation. Parent Mechanism fits. [authoring judgment]

## 3. Scope and distinctions
- Compensation BCSO:0065: the process-level outcome (function preserved despite deficit). The mechanism is how it is produced. One compensation can have several mechanisms acting together.
- Mechanism hypothesis BCSO:0114: a claim that a mechanism is operating in a case. The mechanism is the thing; the hypothesis is the information about it (A10).
- Failure mechanism BCSO:0082: produces failure; the same structure (the baroreflex) can be compensatory early and contribute to failure late (phase II sympathoinhibition).
- Defense mechanism BCSO:0295: a safety-engineering mechanism against hazards.

## 4. Necessary conditions
- A causal path from deficit to response to preserved function.
- Identifiable parts and operations (at minimum an effector).

## 5. Required attributes
- `name`, `parts[]` (sensors, controller, effectors), `latency`, `gain`, `maximum`, `model_ref` (A14), `evidence_refs[]` (A10).

## 6. Connections
- is_a Mechanism (release parent, upper level).
- causes (BCSOR:024) BCSO:0065 Compensation: under the closed-loop baroreflex model, unloading raises sympathetic outflow and holds MAP.
- has part (BCSOR:001) BCSO:0029 Sensor: carotid sinus and aortic arch baroreceptors, cardiopulmonary receptors.
- acts through (BCSOR:013) BCSO:0032 Effector: sinus node, myocardium, arterioles, capacitance veins, kidney.
- constrained by (BCSOR:018) BCSO:0072 Saturation: maximal heart rate, maximal vasoconstriction.

## 7. Domain profile bindings
Not warranted: compensatory mechanisms are named physiological pathways, not coded clinical concepts in standard terminologies.

## 8. Physiological exemplar
In haemorrhage, compensatory mechanisms in order of speed: arterial baroreflex (seconds) raising heart rate, contractility and arteriolar and venous tone; chemoreceptor and CNS ischaemic responses at low pressure; adrenomedullary catecholamines; renin-angiotensin-aldosterone and vasopressin (minutes); transcapillary refill of plasma from interstitium (hours); renal salt and water retention and thirst (hours to days) [S1, high]. Venous constriction mobilizes blood from capacitance veins, which hold most of the circulating volume [S2, moderate].

## 9. Failure and pathophysiology
Each mechanism has a ceiling and a cost. The baroreflex saturates; at around 30 percent loss in conscious mammals a sympathoinhibitory phase can override it, with withdrawal of sympathetic vasoconstrictor drive, relative or absolute bradycardia and a profound fall in arterial pressure [S3, moderate]. Intense vasoconstriction protects pressure while starving the gut and kidney [S1, high].

## 10. Observables and measurement
Mechanism activity is inferred: heart rate and heart-rate variability (baroreflex), muscle sympathetic nerve activity in research (bursts/min), plasma renin activity, vasopressin, catecholamines [S3, moderate].

## 11. Temporal behaviour
Mechanisms are staged by latency: neural in seconds, hormonal in minutes, fluid shifts in hours, renal and erythropoietic in days to weeks [S1, high].

## 12. Clinical reasoning use
Question: which mechanism is holding the function, and which will fail first? Knowing that beta blockade removes the chronotropic mechanism, or that elderly patients have weaker baroreflexes, changes how vital signs are read. [authoring judgment]

## 13. Intervention and pharmacological evidence
Drugs that block a compensatory mechanism (beta blockers, ACE inhibitors, vasodilators, sedatives that reduce sympathetic tone) can unmask a deficit; induction of anaesthesia in a compensating hypovolaemic patient can cause collapse [Evidence: expert consensus] [S4, high].

## 14. Non-biological realization
Automatic generation control and spinning reserve in a power grid. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A causal subgraph from deficit D through sensor s, controller C and effector e to function y: D → s → C → u → y, with transfer functions, delays and saturations at each stage [S5, high].

## 16. Parameters and ranges
- baroreflex onset latency | τ_baro | about 1 to several | s | [S1, high]
- share of blood volume in systemic veins | V_venous | about 64 | percent of blood volume | [S1, high]

## 17. Computational realization
A `Mechanism` node with parts, operations, latency, gain and ceiling, referenced by a `Compensation` assertion. RT05 uses the set of active mechanisms to estimate remaining compensatory capacity; RT08 uses it to check whether an intervention will block a mechanism the patient depends on. [authoring judgment]

## 18. Predicate roles
P002 Compensated reads this class as a source of its CompensationActive term [S6, high]. RC-3.0 put it there: RC-2.2 listed BCSO:0092 Common-cause failure beside BCSO:0065, which was a transcription error, and the owner chose this class as the input it stood in for (change C001). The role is the mechanism itself, not the capacity: P002 asks whether compensation is active, so an instance satisfies the term when a causal process producing compensation is running, and BCSO:0067 Compensatory capacity answers the different question of how much is left. A profile names which process counts for the declared deficit; where only external support is running, P002's own definition excludes it unless the profile says otherwise.

## 19. Executable check
`mechanism(m)` requires parts, a causal model reference and at least one effector. It refuses a mechanism asserted with no model reference (A14), and refuses to use a mechanism record as evidence for itself (A10).

## 20. Falsifier
If blocking the named mechanism (for example baroreceptor denervation in an experimental model) did not reduce tolerance to a standard haemorrhage, it was not compensating in that setting.

## 21. Competency questions
- Which mechanisms are producing the compensation, and in what order will they fail?
- Will this drug or procedure block a mechanism the patient is relying on?

## 22. Axiom bindings
- A05 Action is not success: a mechanism being active does not mean the function is held.
- A10 Mechanism/evidence distinction: the mechanism is kept separate from evidence that it is operating.
- A14 Causal-claim burden: "causes compensation" holds under a declared physiological model.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; nervous regulation of the circulation and circulatory shock (chapter/page not verified); verified 2026-12-18.
- S2: Rothe CF, 1983, Reflex control of veins and vascular capacitance, Physiological Reviews 63(4).
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S5: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.
- S6: BCSO-UBSRL RC-3.0 release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P002 Compensated, and release/RC-3.0/CHANGES_FROM_RC2.2.csv, change C001.

## 24. Known gaps and limitations
Source check 2026-12-18: S3 (Schadt and Ludbrook 1991) describes phase II as sympathetic withdrawal with relative or absolute bradycardia; the unverified "vagally mediated" wording was removed from field 9.
RC-3.0 C001 bound this class to P002 in place of the mis-transcribed BCSO:0092, so the role field 18 used to reach only through BCSO:0065 is now stated in the release.
The definition does not separate the mechanism from its realization in a case. The same structure switches role across the bleed (compensatory, then failure-contributing in phase II), which a static class assignment cannot capture.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
