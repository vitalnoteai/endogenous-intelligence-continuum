---
id: BCSO:0587
label: Administration route
module: M21
parent: BCSO:0006
constraints: A01, A17, A57
predicates: none
links:
  - BCSOR:123 BCSO:0575 | route of: the route is the entry interface declared by each administration event
  - BCSOR:123 BCSO:0574 | route of: the route is the pathway by which the administered agent enters the system
  - BCSOR:117 BCSO:0302 | has quality: each route has an interface selectivity (gut wall and liver for oral, none for IV)
  - BCSOR:025 BCSO:0588 | the route contributes to bioavailability: F is 1 for IV and reduced by first-pass loss for oral
  - BCSOR:118 BCSO:0402 | member of: the route is one element of the dosing regimen specification
  - BCSOR:098 BCSO:0288 | the route carries hazards: extravasation necrosis with peripheral IV noradrenaline
---
# BCSO:0587 Administration route

## 1. Identity
ID BCSO:0587, label Administration route, module M21 Pharmacokinetics & Exposure, parent BCSO:0006 Interface (RC-3.0 Tier 2 addition).
Definition: "Interface and pathway through which an administered agent enters a system, determining barriers, first-pass loss and input kinetics."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A relational entity: an interface (site plus pathway) between the outside and the system's reference compartment. Parent Interface (BCSO:0006) fits. In clinical records the route is also a coded value on an administration event; that value is information about this interface. [authoring judgment]

## 3. Scope and distinctions
An instance is one declared entry pathway: intravenous (peripheral or central venous), oral, subcutaneous, intramuscular, inhaled, intraosseous, epidural.
- Administration event BCSO:0575: one act of delivery that uses a route. Test: occurrent with a time versus a standing interface.
- Delivery formulation BCSO:0593: what the agent is packaged in; the same route can take different formulations.
- Distribution barrier BCSO:0595: an internal interface between compartments; a route is the entry interface from outside.
- Absorption BCSO:0584: the transfer process along an extravascular route.

## 4. Necessary conditions
- A declared site of entry and path to the reference compartment.
- At least one administered agent that can enter by it.
- A declared system boundary that the route crosses (A01).

## 5. Required attributes
- `route_code` (from a declared terminology), `site` (for example peripheral vein, central vein, deltoid), `device` (cannula, central line, nebulizer), `first_pass` (yes or no), `input_kinetics` (bolus, infusion, first-order), `F_typical` per agent, `preconditions` (for example confirmed intravascular placement).

## 6. Connections
- is_a BCSO:0006 Interface (parent).
- route of (BCSOR:123) BCSO:0575 Administration event: each event names its route.
- route of (BCSOR:123) BCSO:0574 Administered agent: noradrenaline enters by IV infusion.
- has quality (BCSOR:117) BCSO:0302 Interface selectivity.
- contributes to (BCSOR:025) BCSO:0588 Bioavailability.
- member of (BCSOR:118) BCSO:0402 Dosing regimen: route is one of the regimen's elements.
- has hazard (BCSOR:098) BCSO:0288 Hazard: extravasation.

## 7. Domain profile bindings
In a SNOMED CT profile: 47625008 Intravenous route, 26643006 Oral route, 34206005 Subcutaneous route, 78421000 Intramuscular route [S5, moderate]. In HL7 FHIR R4, the route is carried in MedicationAdministration.dosage.route [S6, high].

## 8. Physiological exemplar
Noradrenaline is given by IV infusion into a large vein; extravasation can cause local necrosis, and the label advises infiltrating the area with phentolamine [S1, high]. Oral catecholamines are largely inactivated before reaching the systemic circulation, which is one reason the IV route is used [S2, moderate]. Metoprolol is given IV (5 mg boluses) or orally; after myocardial infarction the label moves from three IV boluses to oral 50 mg doses, reflecting oral first-pass loss [S3, moderate].

## 9. Failure and pathophysiology
Route failures: extravasation from a peripheral cannula (tissue necrosis with vasopressors) [S1, high]; inadvertent intra-arterial injection; loss of enteral route in ileus; erratic subcutaneous uptake in shock. The reasoning failure is converting between routes with a 1:1 dose. [authoring judgment]

## 10. Observables and measurement
The route is recorded on the administration record and checked at the bedside (cannula site, blood return, line position on imaging for central lines) [S6, high]. Its kinetic effect is observed as F and the shape of the concentration-time curve [S4, high].

## 11. Temporal behaviour
The route fixes input kinetics: immediate for IV bolus, rate-controlled for infusion, minutes to hours for extravascular routes [S4, high]. A route's availability changes with the patient's state and devices (a central line placed, an enteral tube removed). [authoring judgment]

## 12. Clinical reasoning use
Question: by which path will the agent enter, with what loss and delay, and what hazards? Ignoring it produces 1:1 IV-to-oral conversions, delays waiting for central access, and missed extravasation. [authoring judgment]

## 13. Intervention and pharmacological evidence
The Surviving Sepsis Campaign 2021 suggests starting vasopressors peripherally rather than delaying until central venous access is secured [Evidence: guideline] [S7, high]. Phentolamine infiltration for noradrenaline extravasation is a label recommendation [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
The entry point of an input into an AI system: system prompt, user turn, retrieved document, tool output, fine-tuning data or weight patch. Each route has its own filtering (first-pass loss), latency and attack surface. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A route r maps a dose D to an input function into the reference compartment: u_r(t) = F_r·D·δ(t − t0) for an IV bolus (F = 1), u_r(t) = R for t0 ≤ t ≤ t1 for an infusion, u_r(t) = F_r·D·ka·e^(−ka·(t − t0 − tlag)) for first-order extravascular input. Route conversion: D_new = D_old·F_old/F_new. [S4, high]

## 16. Parameters and ranges
- IV bioavailability | F_iv | 1 | dimensionless | [S4, high]
- metoprolol tartrate oral systemic availability | F_metoprolol_po | about 50 | percent | [S3, moderate]
- noradrenaline label dilution concentration | C_bag_NE | 4 | microgram/mL | [S1, high]
- route conversion dose | D_new | D_old·F_old/F_new | dose unit | [S4, high]

## 17. Computational realization
A coded `Route` value on each administration event, linked to an interface record with `{first_pass, input_kinetics, hazards[], preconditions[]}`. RT04 (type and unit checker) refuses an infusion rate on a bolus-only route; RT05 (semantic validator) refuses a route conversion without F for both routes; RT03 (permission gate) blocks administration by a route whose precondition (confirmed intravascular placement) is unmet (A17). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Route preconditions feed P007 ActionAdmissible through the administration event. [authoring judgment]

## 19. Executable check
`validate_route(event)` refuses an event with no route, refuses a route code outside the declared terminology, refuses an agent-route pair the agent's label excludes (for example oral noradrenaline), and refuses a dose converted between routes without both F values.

## 20. Falsifier
If the same dose of an agent produced the same exposure profile by IV and oral routes in the same patients, route would not determine first-pass loss or input kinetics for that agent, and the definition's claim would fail for it.

## 21. Competency questions
- Can this agent be given by the route available now, and what are the preconditions?
- What is the equivalent dose when switching from IV to oral?
- What route-specific hazard needs monitoring (extravasation, line infection)?

## 22. Axiom bindings
- A01 Contextualized identity: a route is defined relative to a declared system boundary and site.
- A17 Precondition enforcement: administration by a route is not executable until its preconditions are met.
- A57 Hazard primacy: high-consequence routes (peripheral vasopressor, intrathecal) carry declared hazards and mitigations.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, sections 2, 5 and 12.3.
- S2: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; adrenergic agonists chapter (edition and page to confirm).
- S3: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology and dosage sections (revision to confirm).
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S5: SNOMED International, SNOMED CT, route of administration value concepts 47625008, 26643006, 34206005, 78421000 (release to confirm).
- S6: HL7 International, FHIR Release 4 (4.0.1), MedicationAdministration resource, hl7.org/fhir/R4/medicationadministration.html.
- S7: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Intensive Care Medicine 47(11):1181 to 1247, doi:10.1007/s00134-021-06506-y.

## 24. Known gaps and limitations
The definition merges the interface (site) and the pathway (route to the reference compartment); peripheral versus central IV are the same route by most terminologies but differ in hazard, so the site must be a separate attribute. BCSOR:118 member of is used for route-in-regimen for want of a "specifies" relation. The SNOMED CT codes are given from knowledge and need confirming against a current release.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
