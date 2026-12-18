---
id: BCSO:0116
label: Mechanism
module: M08
parent: Process or relational structure
constraints: A09, A14, A31, A37, A53
predicates: none
links:
  - BCSOR:001 BCSO:0003 | has part: the entities that take part in the mechanism
  - BCSOR:002 BCSO:0014 | has process: the activities through which the entities produce the phenomenon
  - BCSOR:028 BCSO:0095 | manifests as: the observable manifestations the mechanism produces
  - BCSOR:066 BCSO:0213 | has boundary condition: the stated conditions under which the mechanism operates
  - BCSOR:094 BCSO:0276 | valid at scale: the organizational scale at which the mechanism is described
  - BCSOR:027 BCSO:0257 | moderated by: context variables that change the magnitude or direction of its effect
---
# BCSO:0116 Mechanism

## 1. Identity
ID BCSO:0116, label Mechanism, module M08 Diagnostic Reasoning, RC-3.0 parent Process or relational structure.
RC-3.0 definition: "A causally organized set of entities and activities through which a phenomenon is produced under stated conditions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process together with its organized participants: entities, activities and their organization. The release parent "Process or relational structure" is a disjunction, which fits the dual reading (the running process, or the standing organization that produces it), but leaves the category underdetermined for a given instance. [authoring judgment]

## 3. Scope and distinctions
An instance is a real causal organization in a named system: the arterial baroreflex (baroreceptors, afferent nerves, brainstem nuclei, sympathetic and vagal efferents, heart and arterioles) producing tachycardia and vasoconstriction when pressure falls; bleeding from a splenic laceration producing loss of circulating volume.
- Mechanism hypothesis BCSO:0114: a proposition that a mechanism is operating. The hypothesis may be false; the mechanism is what makes it true.
- Causal model BCSO:0117: a representation of variables and causal relations. A model can describe a mechanism without being one.
- Process BCSO:0014: any occurrent. A mechanism is a process whose entities and activities are organized so as to produce a named phenomenon.
- Compensatory mechanism BCSO:0066, Failure mechanism BCSO:0082, Selection mechanism BCSO:0258, Defense mechanism BCSO:0295: subclasses defined by what they produce.
- Pathological process BCSO:0081: a process that is harmful; it may or may not be described as a mechanism.

## 4. Necessary conditions
- Named entities and activities. Remove either and there is no mechanism, only a correlation or a list of parts.
- Causal organization: the arrangement of entities and activities matters to the outcome.
- A produced phenomenon (the explanandum).
- Stated conditions under which it operates. A mechanism without conditions is an unbounded claim (A31).

## 5. Required attributes
- `entities[]`, `activities[]`, `organization` (graph or description), `phenomenon_ref`, `conditions[]`, `scale` (A53), `time_scale`, `evidence_refs[]`.

## 6. Connections
- is_a Process or relational structure (release parent, upper level).
- has part (BCSOR:001) BCSO:0003 Component: the participating entities.
- has process (BCSOR:002) BCSO:0014 Process: its activities.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: the observable effects, for example hypotension and tachycardia.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the stated conditions.
- valid at scale (BCSOR:094) BCSO:0276 Scale: organ or system level for the baroreflex.
- moderated by (BCSOR:027) BCSO:0257 Effect modifier: for example, beta-blockade blunting the chronotropic limb.
- Incoming: Compensatory mechanism BCSO:0066 and other mechanism subclasses specialize it; existing M05 and M06 records point to it.

## 7. Domain profile bindings
Not warranted: Mechanism is domain-neutral and no clinical terminology has a clean code for the general notion of a causal mechanism.

## 8. Physiological exemplar
The arterial baroreflex: a fall in arterial pressure reduces carotid sinus and aortic arch baroreceptor firing, which through brainstem nuclei increases sympathetic outflow and reduces vagal outflow, raising heart rate, contractility, arteriolar resistance and venous tone within seconds [S1, high]. Under severe hypovolaemia, near 30 percent blood loss in many conscious mammals, a second, sympathoinhibitory phase can appear in which heart rate and resistance fall while pressure collapses [S2, moderate]; the "stated conditions" of the baroreflex mechanism therefore include the volume range.

## 9. Failure and pathophysiology
Mechanisms fail by loss of a part (baroreceptor denervation, spinal cord injury removing sympathetic outflow), by saturation of an activity (maximal vasoconstriction) or by a condition change that switches the mechanism (phase II sympathoinhibition) [S2, moderate]. The reasoning failure is to assume a mechanism operates outside its stated conditions, for example expecting tachycardia as a sign of hypovolaemia in a beta-blocked or elderly patient [S3, high].

## 10. Observables and measurement
A mechanism is observed through its manifestations and through intervention: heart rate (beats/min), arterial pressure (mmHg), systemic vascular resistance (dyn·s/cm⁵), muscle sympathetic nerve activity in research settings, and responses to blockade or stimulation [S1, high].

## 11. Temporal behaviour
Each mechanism has its own time scale: baroreflex seconds, renin-angiotensin-aldosterone and vasopressin minutes, transcapillary refill and renal retention hours [S1, high]. Mechanisms can switch regime when conditions cross a boundary, as in phase II. [authoring judgment]

## 12. Clinical reasoning use
Question: what causal organization is producing these findings, and under what conditions does it hold? The error from ignoring the class is reading a manifestation without its mechanism, for example taking a falling heart rate in severe haemorrhage as recovery when it is the phase II switch [S2, moderate].

## 13. Intervention and pharmacological evidence
Interventions act on a part or activity of a mechanism: haemorrhage control removes the bleeding mechanism at its source [Evidence: guideline] [S3, high]; tranexamic acid inhibits fibrinolysis, one mechanism of continued bleeding, and reduced mortality when given early in bleeding trauma patients [Evidence: RCT] [S4, high].

## 14. Non-biological realization
A TCP congestion-control loop: senders, routers, queues and acknowledgements organized so that packet loss reduces the sending window, producing throughput regulation under stated network conditions. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A mechanism is a structured tuple M = (E, A, O, C), with entities E, activities A, organization O as a directed graph from entities through activities to the phenomenon, and conditions C [S5, high]. Formally realized as a structural causal model restricted to C: V_j := f_j(pa(V_j), U_j) for each variable inside the mechanism [S6, high].

## 16. Parameters and ranges
- baroreflex onset latency | τ_baro | within a few seconds | s | [S1, moderate]
- blood loss at which phase II sympathoinhibition typically appears | L_phaseII | about 30 | percent of blood volume | [S2, moderate]

## 17. Computational realization
A `Mechanism` node in the system model with typed entity and activity references, an organization graph, conditions and scale. RT03 (ontology and profile resolver) stores it; RT05 (semantic validator) checks that a mechanism is invoked only inside its conditions; RT08 (planner) uses it to locate intervention targets. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0116 in its source basis; P018 takes the mechanism hypothesis BCSO:0114, not the mechanism itself.

## 19. Executable check
`validate_mechanism(m)` requires entities, activities, an organization, a produced phenomenon, conditions and a scale. It refuses a mechanism with no stated conditions (A31) and refuses an instance that lists only entities, with no activities, as a parts list rather than a mechanism.

## 20. Falsifier
If selectively blocking a declared activity of the mechanism (for example, baroreceptor denervation in an experimental model) left the phenomenon unchanged within the stated conditions, the mechanism as declared would be wrong.

## 21. Competency questions
- Which entities and activities produce this phenomenon, and how are they organized?
- Under what conditions does the mechanism hold, and where does it switch?
- Which part of the mechanism can an intervention reach?

## 22. Axiom bindings
- A09 Many-to-many manifestation: one mechanism produces several manifestations and one manifestation has several mechanisms.
- A14 Causal-claim burden: the mechanism's causal claims state their assumptions.
- A31 Boundary-condition obligation: the stated conditions are explicit validity limits.
- A37 Multi-scale consistency: a mechanism at one scale is not projected to another without an explicit model.
- A53 Scale binding: the scale is declared.

## 23. Source register
- S1: Hall JE and Hall ME, 2021 (published June 2020), Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, chapter 18 (Nervous Regulation of the Circulation and Rapid Control of Arterial Pressure) and chapter 24 (Circulatory Shock and Its Treatment) (pages not verified); verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, shock chapter (chapter numbers and pages not verified); verified 2026-12-18.
- S4: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2), Lancet 376(9734):23 to 32.
- S5: Machamer P, Darden L and Craver CF, 2000, Thinking about mechanisms, Philosophy of Science 67(1):1 to 25.
- S6: Pearl J, 2009, Causality: Models, Reasoning, and Inference, 2nd edition, Cambridge University Press, ISBN 978-0-521-89560-6 (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
The release parent "Process or relational structure" is a disjunction, not a single upper-level class; validators cannot type-check an instance against it without a profile choice. Mechanism sits in M08 Diagnostic Reasoning although it is a world-side class, not a reasoning object; Mechanism hypothesis BCSO:0114 is the reasoning object. No BCSOR relation lets a hypothesis point to the mechanism it proposes.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
