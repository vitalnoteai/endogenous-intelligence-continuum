---
id: BCSO:0194
label: Order
module: M12
parent: Information content entity
constraints: A17, A18, A25, A26
predicates: P007
links:
  - BCSOR:053 BCSO:0174 | authorized by: an order is valid only under the orderer's authority
  - BCSOR:040 BCSO:0140 | justified by: an order carries its clinical rationale
  - BCSOR:041 BCSO:0144 | requires precondition: some orders hold until a stated condition is met
  - BCSOR:042 BCSO:0145 | contraindicated by: a contraindication blocks or raises the threshold for the order
  - BCSOR:059 BCSO:0193 | governed by: orders implement activities of the care plan
  - BCSOR:060 BCSO:0196 | recorded in: the order and its status are part of the clinical record
---
# BCSO:0194 Order

## 1. Identity
ID BCSO:0194, label Order, module M12 Healthcare Lifecycle, RC-3.0 parent Information content entity.
RC-3.0 definition: "Authorized request or directive for a healthcare activity, test, treatment, service, or supply."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A directive information artifact with deontic force: it requests an activity under authority. Parent Information content entity fits; the order is not the activity it requests. [authoring judgment]

## 3. Scope and distinctions
An instance needs a requested activity, an authorizing agent with the right to order, a patient, and a time. "Release 4 units O-negative red cells and 4 units plasma now, massive haemorrhage protocol" signed by the trauma team leader is one.
- Care plan BCSO:0193: coordinates many activities; an order is one executable directive.
- Intervention BCSO:0133: the act performed; the order requests it, and the act may never occur.
- Referral BCSO:0195: directs a patient or question to another service; an order requests an activity.
- Authorization BCSO:0201: a payer or gatekeeper decision about permission, distinct from the clinical order.

## 4. Necessary conditions
- A specified requested activity, test, treatment, service or supply.
- An orderer with authority for that order type (A25).
- A patient and an order time; orders without either are unexecutable.

## 5. Required attributes
- `patient_ref`, `encounter_ref`, `requested_item` (code), `dose` or `quantity` where relevant, `priority` (routine, urgent, stat), `requester`, `authority_ref`, `reason_refs[]`, `preconditions[]`, `status` (draft, active, on-hold, completed, revoked), `authored_on`, `performer_type`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- authorized by (BCSOR:053) BCSO:0174 Authority: a prescriber with ordering privileges.
- justified by (BCSOR:040) BCSO:0140 Intervention rationale: "ongoing haemorrhage, shock index 1.45".
- requires precondition (BCSOR:041) BCSO:0144 Precondition: crossmatch before non-emergency group-specific red cells; consent where feasible.
- contraindicated by (BCSOR:042) BCSO:0145 Contraindication: documented refusal of blood products.
- governed by (BCSOR:059) BCSO:0193 Care plan: the massive haemorrhage plan.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.

## 7. Domain profile bindings
HL7 FHIR R4 ServiceRequest (tests, procedures, services) and MedicationRequest (medications), with intent "order" distinguishing them from proposals and plans [S1, high]. Order item codes come from LOINC, SNOMED CT or local catalogues. [authoring judgment]

## 8. Physiological exemplar
On activation of a massive transfusion protocol, the blood bank issues products in predefined packs; emergency release of group O red cells is used before crossmatch when delay would endanger life [S2, high]. Tranexamic acid 1 g over 10 minutes then 1 g over 8 hours is ordered within 3 hours of injury [S3, high].

## 9. Failure and pathophysiology
Orders fail through wrong patient, wrong dose, ambiguous wording, unauthorized orderer, or delays between order and execution; computerized order entry with decision support reduces some medication errors [S4, moderate]. In haemorrhage, a delayed product order is a delay to treatment. [authoring judgment]

## 10. Observables and measurement
Order-to-execution interval (minutes), order status transitions, cancellation and override rates [S1, high]. Order existence is evidence of intent, not of administration. [authoring judgment]

## 11. Temporal behaviour
Stat orders are executed in minutes; standing orders persist until stopped; time-limited orders expire. Status moves from active to completed or revoked, and the history must stay reconstructable (A26). [authoring judgment]

## 12. Clinical reasoning use
Question: what has been requested, by whom, on what authority and rationale, and has it been done? Ignoring the class confuses ordered with given: an ordered unit of blood is not a transfused unit. [authoring judgment]

## 13. Intervention and pharmacological evidence
Tranexamic acid 1 g loading over 10 minutes followed by 1 g infusion over 8 hours, started within 3 hours of injury, is the regimen tested in CRASH-2 and recommended by guideline [Evidence: RCT] [S3, high]. Computerized prescriber order entry reduces medication errors in hospital studies [Evidence: observational] [S4, moderate].

## 14. Non-biological realization
A signed change request in IT operations that directs a specific action and is executed by another team under a change-management policy. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Ord = ⟨patient, item, params, requester, auth, t, status⟩; executable(Ord, t) = active(Ord, t) ∧ Authority(requester, item) ∧ ∀p ∈ preconditions: p(Z_t) ∧ ¬HardContraindication(item, Z_t).

## 16. Parameters and ranges
- tranexamic acid loading dose in trauma | TXA_load | 1 | g over 10 min | [S3, high]
- tranexamic acid maintenance dose in trauma | TXA_maint | 1 | g over 8 h | [S3, high]
- tranexamic acid window from injury | t_TXA | within 3 | h | [S3, high]

## 17. Computational realization
An order object created only through RT09 (assurance kernel) authority checks, stored in RT06 (event-sourced state store) with status history; RT05 (semantic validator) checks preconditions and contraindications before status becomes active; execution and its observed response are separate events. P007 is evaluated before the order becomes executable. [authoring judgment]

## 18. Predicate roles
- P007 ActionAdmissible(a, Z_t): an active order is the request whose action a must pass Safety, Authority, Preconditions, Resources and NOT HardContraindication before execution; UNKNOWN does not authorize execution unless a safe exception (such as emergency release) is declared. The release source basis names Intervention BCSO:0133, Authority and Safety invariant, not this class; the binding is by role [authoring judgment].

## 19. Executable check
`order_executable(o, z)` refuses an order from a requester without authority for that item, refuses execution when a mandatory precondition is unsatisfied (A17) or a hard contraindication is active without an authorized exception (A18), and refuses to record the order as administered.

## 20. Falsifier
If gating orders on authority, preconditions and contraindications produced no fewer wrong-patient or contraindicated executions than ungated orders in a comparable setting, the gating rules attached to this class would be unsupported.

## 21. Competency questions
- Which orders are active, and which are blocked by an unmet precondition?
- Was the ordered tranexamic acid given within 3 hours of injury?

## 22. Axiom bindings
- A17 Precondition enforcement: an order is not executable when a mandatory precondition is unmet.
- A18 Contraindication precedence: a hard contraindication blocks execution unless an authorized exception applies.
- A25 Authority before mutation: order creation is gated by the requester's role and privileges.
- A26 Audit reconstructability: order creation, changes, cancellation and execution are reconstructable.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (4.0.1), 2019, ServiceRequest and MedicationRequest resource definitions.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; chapter 3, Shock, blood replacement (page not verified); verified 2026-12-18.
- S3: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2), Lancet 376(9734):23 to 32.
- S4: Radley DC et al., 2013, Reduction in medication errors in hospitals due to adoption of computerized provider order entry systems, Journal of the American Medical Informatics Association 20(3):470 to 476.

## 24. Known gaps and limitations
The release definition requires authorization but does not distinguish verbal orders awaiting signature, which are executed before formal authorization in emergencies; a profile must declare that safe exception. No release relation expresses "requests" from order to intervention; justified by and governed by are used.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
