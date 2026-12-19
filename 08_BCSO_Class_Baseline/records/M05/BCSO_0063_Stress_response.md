---
id: BCSO:0063
label: Stress response
module: M05
parent: Process
constraints: A05, A37
predicates: none
links:
  - BCSOR:020 BCSO:0062 | responds to: the response is triggered by a stressor
  - BCSOR:009 BCSO:0031 | regulated by: brainstem and hypothalamic controllers coordinate it
  - BCSOR:013 BCSO:0032 | acts through: heart, vessels, adrenal medulla and kidney carry it out
  - BCSOR:022 BCSO:0070 | increases burden on: repeated or sustained activation adds to allostatic load
---
# BCSO:0063 Stress response

## 1. Identity
ID BCSO:0063, label Stress response, module M05 Stress, Adaptation & Compensation, RC-3.0 parent Process.
RC-3.0 definition: "Coordinated system response triggered by a stressor or perceived threat to function or viability."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process, multi-effector and coordinated. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
- Compensation BCSO:0065: preserves an observable function despite a deficit. The stress response is broader (it includes responses that do not compensate, such as fever or behavioural arousal) and can occur without any deficit (perceived threat).
- Homeostatic regulation BCSO:0039: continuous, single-variable regulation; the stress response is a coordinated mode switch across many loops.
- Adaptation BCSO:0064: a lasting change in future response; the stress response is the immediate reaction.
- Control action BCSO:0033: one loop's output; the stress response is coordinated across loops.

## 4. Necessary conditions
- A triggering stressor or perceived threat.
- Coordination across more than one effector or loop.

## 5. Required attributes
- `trigger_ref`, `onset_time`, `components[]` (sympathetic, adrenomedullary, HPA, RAAS, vasopressin), `intensity` per component, `duration`.

## 6. Connections
- is_a Process (release parent, upper level).
- responds to (BCSOR:020) BCSO:0062 Stressor: haemorrhage triggers it.
- regulated by (BCSOR:009) BCSO:0031 Controller: the medullary cardiovascular centres and hypothalamus coordinate the response.
- acts through (BCSOR:013) BCSO:0032 Effector: sinus node and myocardium, arterioles, veins, adrenal medulla, kidney.
- increases burden on (BCSOR:022) BCSO:0070 Allostatic load: only when activation is repeated or sustained over months, the sense the source construct intends.

## 7. Domain profile bindings
Not warranted: stress response is a coordinated multi-system pattern with no single clean external code.

## 8. Physiological exemplar
In acute haemorrhage: baroreceptor unloading raises sympathetic outflow (tachycardia, arteriolar and venous constriction), augmented by renin release; in conscious mammals adrenal catecholamine and vasopressin release contribute little to this first phase and rise mainly in the second phase, after about 30 percent loss [S1, moderate]. ACTH and cortisol rise as part of hypothalamic-pituitary-adrenal activation [S2, moderate]. The general pattern of sympathetic and HPA activation is the core of the stress system [S2, moderate].

## 9. Failure and pathophysiology
Failure modes: insufficient response (autonomic failure, beta blockade, elderly patients), excessive or prolonged response (organ ischaemia from vasoconstriction, hyperglycaemia, immune suppression), and inappropriate switching (the phase II sympathoinhibitory response at about 30 percent loss) [S1, moderate] [S2, moderate].

## 10. Observables and measurement
Heart rate (beats/min), blood pressure (mmHg), plasma catecholamines (pg/mL), cortisol (nmol/L), glucose (mmol/L), and in trauma the shock index (dimensionless) [S1, moderate] [S3, moderate].

## 11. Temporal behaviour
Layered: baroreflex autonomic response within seconds, augmented by renin release [S1, moderate]; in conscious mammals adrenal catecholamine and vasopressin release become prominent only at the phase II switch near 30 percent loss [S1, moderate]; cortisol over tens of minutes and gene-level changes over hours [authoring judgment].

## 12. Clinical reasoning use
Question: how hard is the organism working, and in which systems? A brisk stress response with normal pressure means compensation, not safety (A05). [authoring judgment]

## 13. Intervention and pharmacological evidence
Beta blockers and older age blunt the tachycardic component, so a normal heart rate does not exclude significant haemorrhage [Evidence: expert consensus] [S4, high].

## 14. Non-biological realization
A data centre's coordinated incident mode: autoscaling, load shedding and alerting triggered together. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A vector of effector outputs u(t) = (u_1, ..., u_k) switched or scaled by a common activation signal s(t) driven by the stressor: u_i = g_i(s(t)). [authoring judgment]

## 16. Parameters and ranges
- shock index in healthy adults at rest | SI | about 0.5 to 0.7 | dimensionless | [S3, moderate]

## 17. Computational realization
A `StressResponse` process aggregating component signals, each with intensity and onset. RT05 reads it as evidence that compensation is active and as an input to control effort; it never reads it as evidence of success (A05). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names stress response; its components feed control effort and compensation terms used by P002 and P003.

## 19. Executable check
`stress_response(r)` requires a trigger and at least two component signals with time stamps. It refuses a single-loop signal labelled as a coordinated stress response.

## 20. Falsifier
If haemorrhage of a stated size did not raise sympathetic and hormonal markers in subjects with intact autonomic function, the exemplar would be wrong.

## 21. Competency questions
- Which components of the stress response are active, and how strongly?
- Is the response blunted by drugs, age or autonomic disease?

## 22. Axiom bindings
- A05 Action is not success: an active stress response does not mean regulation is succeeding.
- A37 Multi-scale consistency: whole-body markers do not establish what is happening in each organ bed.

## 23. Source register
- S1: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S2: Chrousos GP, 2009, Stress and disorders of the stress system, Nature Reviews Endocrinology 5(7).
- S3: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
Source check 2026-12-18: S1 (Schadt and Ludbrook 1991) places adrenal catecholamine and vasopressin release mainly in phase II near 30 percent loss; fields 8 and 11 corrected, ACTH-cortisol re-cited to S2, and the cortisol and gene-level timings marked authoring judgment.
"Perceived threat" brings in cognition and appraisal, which the cardiovascular exemplar does not exercise. No validated composite stress-response intensity scale exists.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
