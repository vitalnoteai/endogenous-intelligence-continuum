---
id: BCSO:0296
label: Containment
module: M19
parent: Intervention
constraints: A16, A21, A25, A32, A36
predicates: P001
links:
  - BCSOR:039 BCSO:0091 | targets: containment targets the propagation of a cascade
  - BCSOR:018 BCSO:0299 | constrained by: containment must preserve the declared safe state where possible
  - BCSOR:098 BCSO:0288 | has hazard: containment introduces hazards of its own, such as limb ischaemia or loss of service
  - BCSOR:048 BCSO:0149 | has adverse effect: realized harms of containment, such as tourniquet nerve injury or downtime
  - BCSOR:053 BCSO:0174 | authorized by: isolating a system or limiting authority requires declared authority
---
# BCSO:0296 Containment

## 1. Identity
ID BCSO:0296, label Containment, module M19 Safety, Security & Adversarial Systems, RC-3.0 parent Intervention.
RC-3.0 definition: "An intervention that limits propagation, exposure, authority, or consequence while preserving defined safe function where possible."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A deliberate process (an intervention) aimed at the spread or reach of a harm, not at its cause. Parent Intervention fits; Corrective intervention BCSO:0135 also lists "contain" in its definition (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names what is limited (propagation, exposure, authority or consequence), the boundary drawn, the safe function to be preserved and what is given up. A tourniquet on a bleeding limb, damage-control laparotomy with packing and temporary closure, isolating infected hosts from a hospital network, and revoking an AI agent's write permissions after anomalous behaviour are instances.
- Corrective intervention BCSO:0135: removes or reverses the cause; containment limits spread while the cause remains. Damage-control surgery contains; definitive repair corrects.
- Rollback BCSO:0298: reverts configuration; containment draws a boundary without reverting.
- Defense mechanism BCSO:0295: an intrinsic or standing mechanism; containment is a deliberate act in response to a hazard or incident.
- Safe state BCSO:0299: the state containment tries to reach or preserve.
- Compensation BCSO:0065: holds function despite a deficit; containment limits the deficit's growth.

## 4. Necessary conditions
- A deliberate action (an intervention).
- A named propagating harm, exposure, authority or consequence to limit.
- A declared boundary and a declared safe function to preserve where possible. Without a boundary the action is general treatment.

## 5. Required attributes
- `target_ref` (cascade, exposure, authority or consequence), `boundary`, `safe_function_ref`, `authority_ref` (A25), `onset`, `max_duration`, `expected_response`, `monitoring` for benefit and harm (A16, A21), `reversibility` (A36), `exit_criteria`.

## 6. Connections
- is_a Intervention (release parent, M09).
- targets (BCSOR:039) BCSO:0091 Cascade: the spreading loss, from exsanguination and the lethal triad to ransomware moving across a network.
- constrained by (BCSOR:018) BCSO:0299 Safe state: preserve limb viability where possible, keep the blood-bank system available, keep downtime procedures running.
- has hazard (BCSOR:098) BCSO:0288 Hazard: a tourniquet risks ischaemia and nerve injury; network isolation risks loss of clinical systems.
- has adverse effect (BCSOR:048) BCSO:0149 Adverse effect: realized harms of the containment itself.
- authorized by (BCSOR:053) BCSO:0174 Authority: the trauma surgeon, the incident commander or the security officer.
- Incoming: Hazard BCSO:0288 is mitigated by it; Rollback BCSO:0298 follows it.

## 7. Domain profile bindings
Information security incident-response profile: NIST SP 800-61 "containment" (the phase in which an incident's spread is limited before eradication and recovery) is a clean match for the security reading [S1, high]. Clinical profiles have no single code for containment; tourniquet application and damage-control surgery are coded as procedures.

## 8. Physiological exemplar
A limb tourniquet applied to life-threatening extremity bleeding limits the consequence (exsanguination) while sacrificing distal perfusion for a limited time [S2, moderate]. Damage-control laparotomy controls haemorrhage and contamination with packing and temporary closure, then moves the patient to intensive care to correct the lethal triad before definitive repair; it contains rather than corrects [S3, moderate] [S2, moderate].

## 9. Failure and pathophysiology
Containment fails when the boundary is drawn too late or in the wrong place (a venous tourniquet that increases bleeding), when it is held too long (tourniquet ischaemia, prolonged network isolation), or when it is mistaken for resolution: a packed abdomen is not a repaired one (A07 applies by analogy) [S2, moderate] [authoring judgment].

## 10. Observables and measurement
Clinical: cessation of distal bleeding, tourniquet time (minutes), stabilization of haemoglobin and lactate [S2, moderate]. Security: number of hosts affected over time, lateral movement stopped, services preserved [S1, high].

## 11. Temporal behaviour
Containment is time-limited by design. Guidelines advise leaving a tourniquet in place until surgical control of bleeding is achieved and keeping its time as short as possible, because prolonged application can cause nerve palsy and limb ischaemia [S2, moderate]. A two-hour mark is widely used as a reference point, but in a military series tourniquet time was not associated with morbidity: fasciotomy rates were 28 percent with 2 hours or less and 36 percent beyond 2 hours (p = 0.4) [S6, moderate]. Damage-control surgery plans a return to theatre once physiology is corrected, typically within 24 to 48 hours [S3, moderate].

## 12. Clinical reasoning use
Question: can we stop the harm from spreading now, at an acceptable cost, while we prepare the definitive fix? The error from ignoring the class is to attempt definitive repair in a patient who is cold, acidotic and coagulopathic, or to restore systems before the spread has been stopped. [authoring judgment]

## 13. Intervention and pharmacological evidence
Guidelines recommend adjunct tourniquet use to stop life-threatening bleeding from open extremity injuries in the pre-surgical setting [Evidence: guideline] [S2, moderate]. Military observational series associated tourniquet use, especially before the onset of shock, with improved survival [Evidence: observational] [S4, moderate]. Damage-control surgery for exsanguinating abdominal injury was associated with improved survival in an early retrospective series [Evidence: observational] [S3, moderate].

## 14. Non-biological realization
Network segmentation and host isolation during a ransomware outbreak [S1, high]; revoking an automated agent's permissions; a circuit breaker isolating a faulted feeder. Mapping kind: functional; TM0.

## 15. Mathematical representation
Given a spread process on graph G with infected set I(t), containment removes or restricts edges E_c ⊂ E (or authority set A_c) so that the reachable set from I(t) is bounded: Reach(I(t), G \ E_c) ⊆ B, the declared boundary, subject to SafeFunction(G \ E_c) = TRUE where possible, and to cost C(E_c, duration) ≤ budget. [authoring judgment]

## 16. Parameters and ranges
- tourniquet time threshold used in military outcome analysis (no significant difference in morbidity either side) | t_tq | 2 | hours | [S6, moderate]
- typical planned interval to re-look after damage-control laparotomy | t_relook | about 24 to 48 | hours | [S3, moderate]

## 17. Computational realization
A `Containment` action with boundary, target, safe function, authority, maximum duration and exit criteria. RT09 (assurance kernel) authorizes it (A25) and prefers containment over optimization actions when an uncontained critical failure is present (A32). RT11 (monitor) watches both the contained harm and the containment's own harms, and raises an obligation when maximum duration approaches. RT05 (semantic validator) refuses to mark an incident resolved because containment succeeded. [authoring judgment]

## 18. Predicate roles
- P001 Viable: successful containment makes the NOT UncontainedCriticalFailure conjunct true; containment does not satisfy the other conjuncts on its own [S5, high]. No release predicate names this class. [authoring judgment]

## 19. Executable check
`containment_valid(c)` refuses a containment with no boundary, no authority, no maximum duration or no exit criteria; refuses to treat containment as correction (an incident stays open); and refuses an action whose boundary violates a declared safe function without an explicit authorized exception.

## 20. Falsifier
If the harm spread across the declared boundary at the same rate with and without the containment, the action did not contain it.

## 21. Competency questions
- What is spreading, where is the boundary, and what safe function must be kept?
- What does the containment itself cost, and when must it end?
- Who authorized it?

## 22. Axiom bindings
- A16 Intervention rationale: containment states target, rationale, expected response and monitoring.
- A21 Adverse response monitoring: harms of containment are monitored with its benefit.
- A25 Authority before mutation: isolating systems or revoking authority is gated by role.
- A32 Safety priority: containing a critical failure dominates performance.
- A36 Reversibility awareness: containment that is hard to reverse (amputation, data destruction) needs higher thresholds.

## 23. Source register
- S1: Cichonski P, Millar T, Grance T and Scarfone K, National Institute of Standards and Technology, 2012, SP 800-61 Revision 2, Computer Security Incident Handling Guide, containment, eradication and recovery section; page not verified; verified 2026-12-18.
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S3: Rotondo MF et al., 1993, Damage control: an approach for improved survival in exsanguinating penetrating abdominal injury, Journal of Trauma 35(3):375 to 382.
- S4: Kragh JF Jr, Walters TJ, Baer DG, Fox CJ, Wade CE, Salinas J and Holcomb JB, 2009, Survival with emergency tourniquet use to stop bleeding in major limb trauma, Annals of Surgery 249(1):1 to 7, doi:10.1097/SLA.0b013e31818842ba; verified 2026-12-18.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001.
- S6: Kragh JF Jr, Walters TJ, Baer DG, Fox CJ, Wade CE, Salinas J and Holcomb JB, 2008, Practical use of emergency tourniquets to stop bleeding in major limb trauma, Journal of Trauma 64(2 Suppl):S38 to S49, doi:10.1097/TA.0b013e31816086b1; verified 2026-12-18.

## 24. Known gaps and limitations
Finding for the RC-2.2 core, carried into RC-3.0: Corrective intervention BCSO:0135 includes "contain" in its definition, while Containment is a sibling under Intervention, not a child of Corrective intervention; the boundary between the two is not stated in the RC-2.2 core, carried into RC-3.0. Source check 2026-12-18: the two-hour tourniquet limit was not supported by S4 (which reports survival, not tourniquet time) or S2 (which sets no time limit); the parameter is re-cited to S6, which found no association between tourniquet time and morbidity at a 2-hour threshold. NIST SP 800-61 has a 2025 revision that reorganizes incident response around CSF 2.0; Revision 2 is cited for its explicit containment phase.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
