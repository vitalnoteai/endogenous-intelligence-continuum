---
id: BCSO:0093
label: Secondary dysfunction
module: M06
parent: Dysfunction
constraints: A14, A15, A21
predicates: none
links:
  - BCSOR:044 BCSO:0081 | follows: secondary dysfunction arises after a primary pathological process
  - BCSOR:026 BCSO:0082 | mediated by: the primary cause reaches the secondary site through a failure mechanism
  - BCSOR:064 BCSO:0170 | maps to: when the harm arises from the primary condition or from its interaction with an intervention, the same realized harm is recorded as a complication
  - BCSOR:064 BCSO:0149 | maps to: when an intervention is the declared cause, the same realized harm is recorded as an adverse effect
---
# BCSO:0093 Secondary dysfunction

## 1. Identity
ID BCSO:0093, label Secondary dysfunction, module M06 Dysfunction & Pathology, RC-3.0 parent Dysfunction.
RC-3.0 definition: "Dysfunction arising downstream of another primary mechanism, condition, or intervention; it is the dysfunction-state reading of a complication or adverse effect, not a separate outcome realization."
Development record. RC-3.0 definition controls.

## 2. Ontological category
A dysfunction (a system state) qualified by its causal position downstream of a primary cause. Parent Dysfunction BCSO:0078 fits. RC-3.0 adds that the class is the dysfunction-state reading of a complication or adverse effect and not a separate outcome realization, so the realized event is recorded under the outcome class and the persisting impaired state under this one. "Secondary" is relational: the same dysfunction is primary in another causal model. [authoring judgment]

## 3. Scope and distinctions
An instance names the dysfunction, the primary mechanism, condition or intervention, and the path from one to the other. Acute kidney injury after haemorrhagic shock; dilutional coagulopathy after large-volume crystalloid; transfusion-associated circulatory overload after rapid transfusion.
- Primary dysfunction (Dysfunction BCSO:0078): has no declared upstream dysfunction or intervention in the model.
- Complication BCSO:0170: the outcome realization where the harm arises from the primary condition or from the interaction of that condition with an intervention. It is the event; this class is the dysfunction state the same harm leaves behind, so the two are different readings of one occurrence and not competing kinds.
- Adverse effect BCSO:0149: the outcome realization where an intervention is the declared cause. Under RC-3.0 intervention-caused harm is an adverse effect and not a complication, so an intervention-caused secondary dysfunction reads against BCSO:0149.
- Cascade BCSO:0091: the propagation process; secondary dysfunctions are its downstream products.
- Residual dysfunction BCSO:0094: remains after stabilization; defined by time, not causal position.

## 4. Necessary conditions
- A dysfunction against a declared reference.
- A named primary mechanism, condition or intervention.
- A causal path from primary to secondary under a declared model (A14), not only a time sequence (A15).

## 5. Required attributes
- `dysfunction_ref`, `primary_ref` and `primary_type` (mechanism, condition or intervention), `path_ref`, `onset_time`, `causal_model_ref`, `evidence_refs`.

## 6. Connections
- is_a Dysfunction (release parent, BCSO:0078 in this module).
- follows (BCSOR:044) BCSO:0081 Pathological process: renal injury follows the period of hypoperfusion.
- mediated by (BCSOR:026) BCSO:0082 Failure mechanism: renal hypoperfusion and ischaemic tubular injury.
- maps to (BCSOR:064) BCSO:0170 Complication: mapping kind equivalence, scoped to one realized harm read two ways; used where the harm arises from the primary condition or from its interaction with an intervention, such as acute kidney injury after haemorrhagic shock.
- maps to (BCSOR:064) BCSO:0149 Adverse effect: mapping kind equivalence, same scope; used where an intervention is the declared cause, such as dilutional coagulopathy after large-volume crystalloid.
- Incoming: Cascade BCSO:0091 contributes to it.

## 7. Domain profile bindings
Not warranted: secondary status depends on the causal model of the episode, so no fixed external code fits it.

## 8. Physiological exemplar
Haemorrhagic shock reduces renal perfusion and can cause acute kidney injury hours to days later [S1, high]. Large volumes of crystalloid dilute clotting factors and platelets and worsen coagulopathy; trauma guidelines therefore limit crystalloid and favour early blood products [S2, high]. Rapid transfusion can cause circulatory overload (TACO) [S3, moderate].

## 9. Failure and pathophysiology
Secondary dysfunctions can become maintaining factors for the primary state (coagulopathy sustaining bleeding) [S2, high]. Reasoning failures: attributing a dysfunction to the primary cause by time sequence alone (A15); missing that an intervention, not the disease, caused it (A21) [authoring judgment].

## 10. Observables and measurement
Markers of the secondary organ or process with time stamps relative to the primary: creatinine and urine output for AKI, coagulation and viscoelastic tests for dilutional coagulopathy, oxygenation and fluid balance for TACO [S1, high] [S2, high].

## 11. Temporal behaviour
Follows the primary cause with a latency, minutes for dilution, hours to days for AKI; may persist after the primary resolves. [authoring judgment]

## 12. Clinical reasoning use
Question: is this new dysfunction a consequence of the primary problem or of our treatment, and should we change the treatment? Ignoring the class treats it as an independent problem and continues the harmful intervention [S2, high].

## 13. Intervention and pharmacological evidence
Prevent intervention-caused secondary dysfunction: restrict crystalloid and use early blood products in bleeding trauma patients [Evidence: guideline] [S2, high]. Prevent shock-related AKI by restoring perfusion and avoiding nephrotoxins [Evidence: guideline] [S1, high].

## 14. Non-biological realization
A database failover that succeeds but doubles load on the replica, which then breaches its latency objective: dysfunction caused by the corrective action. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Secondary(d) ≡ Dysfunction(d) ∧ ∃ p ∈ Primary: p → d in causal model M with t_onset(p) < t_onset(d). Attribution weight can be expressed as the change in P(d) under do(p absent).

## 16. Parameters and ranges
Not warranted: latencies and attribution measures are specific to each primary and secondary pair.

## 17. Computational realization
A `SecondaryDysfunction` assertion with a primary reference and a causal path, kept by RT07 as a hypothesis; RT11 monitors for known secondary dysfunctions after interventions (A21), and links intervention-caused ones to the intervention record for P017 reassessment. [authoring judgment]

## 18. Predicate roles
No release predicate names Secondary dysfunction. An intervention-caused instance is an adverse response that triggers P017 ReassessmentRequired [S4, high]. [authoring judgment]

## 19. Executable check
A validator refuses a secondary label with no named primary, refuses one whose onset precedes the primary, and refuses a causal path supported only by temporal sequence.

## 20. Falsifier
If the dysfunction occurs at the same rate in comparable cases without the declared primary mechanism, condition or intervention, it is not secondary to it.

## 21. Competency questions
- Which primary mechanism, condition or intervention produced this dysfunction?
- Is our treatment the primary cause?
- Does this secondary dysfunction now maintain the primary state?

## 22. Axiom bindings
- A14 Causal-claim burden: "secondary to" is a causal claim and needs a model.
- A15 Association non-equivalence: occurring after the primary is not enough.
- A21 Adverse response monitoring: intervention models must watch for secondary harm alongside benefit.

## 23. Source register
- S1: KDIGO Acute Kidney Injury Work Group, 2012, KDIGO clinical practice guideline for acute kidney injury, Kidney International Supplements 2(1).
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S3: Semple JW, Rebetz J and Kapur R, 2019, Transfusion-associated circulatory overload and transfusion-related acute lung injury, Blood 133(17):1840 to 1853, doi:10.1182/blood-2018-10-860809, PMID 30808638; verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P017.

## 24. Known gaps and limitations
Secondary is relative to a causal model; the release still does not say whether the class is a role or a kind. RC-3.0 C063 resolved the overlap with Complication BCSO:0170 and Adverse effect BCSO:0149: this class is now declared to be the dysfunction-state reading of those outcome realizations, and the same change limited Complication to harm from the primary condition or from condition-intervention interaction, leaving intervention-caused harm to Adverse effect. The maps to links in field 6 were re-aimed accordingly. A relation "secondary to" would still be more direct than follows plus mediated by.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
