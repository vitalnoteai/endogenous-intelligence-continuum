---
id: BCSO:0091
label: Cascade
module: M06
parent: Process
constraints: A14, A37, A56
predicates: none
links:
  - BCSOR:026 BCSO:0279 | mediated by: a cascade travels along couplings between parts
  - BCSOR:025 BCSO:0093 | contributes to: each downstream failure in a cascade is a secondary dysfunction
  - BCSOR:099 BCSO:0296 | mitigated by: a cascade is limited by containment that breaks its propagation path
---
# BCSO:0091 Cascade

## 1. Identity
ID BCSO:0091, label Cascade, module M06 Dysfunction & Pathology, RC-3.0 parent Process.
RC-3.0 definition: "Propagation in which a change or failure in one part generates successive downstream changes or failures."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process of propagation through a structure of couplings. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the initiating change or failure, the ordered downstream changes, and the couplings along which each step travels. Haemorrhage causing hypoperfusion, hypoperfusion causing acidosis, acidosis and hypothermia impairing coagulation, coagulopathy increasing bleeding; or shock leading in turn to kidney, gut and lung injury.
- Common-cause failure BCSO:0092: several failures from one shared upstream cause, in parallel. A cascade is serial: each failure causes the next.
- Progression BCSO:0090: worsening of one dysfunction; a cascade spreads to other parts.
- Positive feedback BCSO:0036: a loop. A cascade can be open (A causes B causes C) or closed into a loop, in which case positive feedback drives it.
- Secondary dysfunction BCSO:0093: each downstream failure is one.

## 4. Necessary conditions
- An initiating change or failure in one part.
- At least one downstream change or failure in another part.
- A coupling by which the first generates the second, under a declared causal model (A14).

## 5. Required attributes
- `initiator_ref`, `steps[]` (each with part, change, time and coupling reference), `topology_ref`, `closed_loop` (yes or no), `scale` of each step (A37).

## 6. Connections
- is_a Process (release parent, BCSO:0014 in M02).
- mediated by (BCSOR:026) BCSO:0279 Coupling: haemodynamic coupling of organs to the circulation, or dependency links between services.
- contributes to (BCSOR:025) BCSO:0093 Secondary dysfunction: shock-related acute kidney injury is a downstream step.
- mitigated by (BCSOR:099) BCSO:0296 Containment: damage-control surgery stops the bleeding source and breaks the loop.
- Incoming: Positive feedback BCSO:0036 and Dependency BCSO:0008 contribute to it.

## 7. Domain profile bindings
Not warranted: cascades are described by their steps; no external code represents propagation as a class.

## 8. Physiological exemplar
The "bloody vicious cycle" of major trauma: haemorrhage leads to hypoperfusion and acidosis, hypothermia develops, and acidosis and hypothermia impair coagulation, which increases bleeding [S1, moderate] [S2, high]. Prolonged shock can propagate injury to kidneys, gut, liver and lungs, assessed as multiple organ dysfunction [S3, moderate].

## 9. Failure and pathophysiology
Cascades are fastest where couplings are tight and buffers few [S4, moderate]. Reasoning failure: treating each downstream failure separately (giving products for coagulopathy) while the upstream driver (bleeding source) continues [S2, high].

## 10. Observables and measurement
Ordered time stamps of failures across parts: lactate and base deficit, temperature, coagulation tests, then organ-specific markers (creatinine, bilirubin, oxygenation ratio) and organ scores [S2, high] [S3, moderate].

## 11. Temporal behaviour
Each step has a latency; a cascade unfolds over minutes (lethal triad) to days (multiple organ dysfunction). A closed loop accelerates until broken. [authoring judgment]

## 12. Clinical reasoning use
Question: is this new failure downstream of an earlier one, and where is the propagation path best cut? Ignoring the cascade structure leads to chasing downstream failures instead of the upstream driver [S2, high].

## 13. Intervention and pharmacological evidence
Damage-control resuscitation and surgery: control bleeding early, prevent hypothermia, restore perfusion and give haemostatic products, to break the cascade at several points [Evidence: guideline] [S2, high].

## 14. Non-biological realization
Interdependent networks such as a power grid and its communication network, where failures in one cause failures in the other; such coupled networks can fail more abruptly than either alone [S5, moderate]. Mapping kind: structural; TM1. [authoring judgment]

## 15. Mathematical representation
A directed graph G = (V, E) of parts and couplings. Failure state f_v(t) ∈ {0,1}; f_w(t + δ_vw) = 1 if f_v(t) = 1 and the coupling load on w exceeds its tolerance. A cascade is a path v_0 → v_1 → … → v_k of successive failures; size is k and speed the inverse of the summed latencies.

## 16. Parameters and ranges
Not warranted: propagation latencies and tolerances are specific to each coupled system and profile.

## 17. Computational realization
A `Cascade` trace: an ordered list of failure events linked by coupling references, built by RT07 from timestamped failures and the system topology. RT05 refuses a cascade step without a coupling and a causal model (A14). [authoring judgment]

## 18. Predicate roles
No release predicate names Cascade. A cascade into a critical part makes UncontainedCriticalFailure true in P001 Viable [S6, high]. [authoring judgment]

## 19. Executable check
A validator refuses a cascade step with no coupling between its parts, refuses a step whose downstream failure precedes its upstream cause, and refuses to label parallel failures from one cause as a cascade (that is common-cause failure).

## 20. Falsifier
If cutting the declared coupling (for example controlling the bleeding source) does not stop or slow the downstream failures, the cascade structure is wrong.

## 21. Competency questions
- Which failure started this, and what is the order of downstream failures?
- Along which coupling does each step travel?
- Where can the propagation be cut?

## 22. Axiom bindings
- A14 Causal-claim burden: each cascade step is a causal claim that needs a model.
- A37 Multi-scale consistency: a cascade that crosses scales (cell to organ to patient) needs explicit aggregation.
- A56 Regime awareness: closed cascades can cross tipping points beyond which removing the initiator does not restore the system.

## 23. Source register
- S1: Kashuk JL, Moore EE et al., 1982, Major abdominal vascular trauma: a unified approach, Journal of Trauma 22(8):672 to 679, doi:10.1097/00005373-198208000-00004, PMID 6980992; verified 2026-12-18.
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S3: Marshall JC et al., 1995, Multiple organ dysfunction score: a reliable descriptor of a complex clinical outcome, Critical Care Medicine 23(10).
- S4: Perrow C, 1984, Normal Accidents: Living with High-Risk Technologies, Basic Books.
- S5: Buldyrev SV, Parshani R, Paul G, Stanley HE and Havlin S, 2010, Catastrophic cascade of failures in interdependent networks, Nature 464(7291).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001.

## 24. Known gaps and limitations
The mitigated by link (BCSOR:099) has domain "Hazard or threat"; a cascade is a process, not a hazard, so this is a stretch. Whether a closed loop is a cascade or positive feedback is not settled by the RC-2.2 core, carried into RC-3.0. Multiple organ dysfunction may also arise in parallel from a common cause (shock), so the same organs can be a cascade or a common-cause failure depending on the causal model.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
