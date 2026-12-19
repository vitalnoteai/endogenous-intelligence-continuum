---
id: BCSO:0288
label: Hazard
module: M19
parent: Disposition
constraints: A12, A32, A53, A57
predicates: none
links:
  - BCSOR:025 BCSO:0289 | contributes to: exposure to a hazard is one route into a hazardous state
  - BCSOR:025 BCSO:0129 | contributes to: a hazard is a term in the risk of an adverse outcome, not the risk itself
  - BCSOR:099 BCSO:0295 | mitigated by: defense mechanisms detect, resist, contain or mitigate the hazard
  - BCSOR:099 BCSO:0296 | mitigated by: containment limits the propagation or consequence of a realized hazard
---
# BCSO:0288 Hazard

## 1. Identity
ID BCSO:0288, label Hazard, module M19 Safety, Security & Adversarial Systems, RC-3.0 parent Disposition.
RC-3.0 definition: "A source, condition, process, or circumstance with the potential to produce harm or violate a safety invariant."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A disposition: a potential to produce harm or to violate a safety invariant, borne by a source, condition, process or circumstance, and held whether or not it is ever realized. The parent Disposition captures what the old union "Entity or process" could not, that a source which loses the potential stops being a hazard while remaining the same entity. The definition still names the bearer ("a source, condition, process, or circumstance") rather than the potential, so the class is read here as the potential, with the bearer carried in `source_ref` (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names a source (uncontrolled bleeding from a pelvic fracture, an ABO-incompatible red cell unit, a hospital network running an unsupported operating system) and the harm or safety invariant it threatens. Potential is enough; nothing need have happened.
- Hazardous state BCSO:0289: a state of the focal system in which exposure has occurred or control has failed. The bleeding vessel is the hazard; the patient at 35 percent blood loss is in a hazardous state. Leveson's systems-safety "hazard" is a system state and so maps to BCSO:0289, not here; ISO 14971 "hazard" (potential source of harm) maps here.
- Threat BCSO:0290: a modeled possibility of exploitation or harm, usually by an actor. A hazard need not involve any actor or intent.
- Risk BCSO:0129: the probability of an adverse outcome over a stated horizon, or, in its declared probability-weighted form, that probability combined with the consequence. A hazard is an input to risk and is neither a probability nor an expected loss.
- Stressor BCSO:0062: defined by its effect on regulatory demand; a hazard is defined by its potential for harm. Blood loss is both, under different questions.
- Harm BCSO:0270: an assessment of realized adverse consequence; the hazard is its potential source.
- Incident BCSO:0297: the realized or nearly realized event.

## 4. Necessary conditions
- A named source, condition, process or circumstance.
- A named harm or safety invariant that it could produce or violate. Without a stated harm the item is only a property, not a hazard.
- A declared context and scale in which the potential holds (A53); a unit of blood is hazardous to one recipient, not in the fridge.

## 5. Required attributes
- `source_ref`, `harm_or_invariant_ref`, `context_ref`, `scale` (A53), `exposure_pathway`, `severity_class` of the worst credible harm, `controls[]` already in place, `status` (identified, analysed, controlled, residual), `time` of identification.

## 6. Connections
- is_a Disposition (RC-3.0 parent, upper level): the potential for harm, borne by the named source.
- contributes to (BCSOR:025) BCSO:0289 Hazardous state: uncontrolled haemorrhage contributes to the hazardous state of class III shock; exposure is one route in, failed control another.
- contributes to (BCSOR:025) BCSO:0129 Risk: the hazard supplies the potential harm whose probability the risk states, and whose consequence a declared probability-weighted risk also weighs.
- mitigated by (BCSOR:099) BCSO:0295 Defense mechanism: haemostasis, a two-person bedside transfusion check, a network firewall.
- mitigated by (BCSOR:099) BCSO:0296 Containment: a tourniquet or damage-control packing limits the consequence of the bleeding source.
- Incoming: systems, interventions and processes link here through BCSOR:098 has hazard; Containment BCSO:0296 links here because containment itself carries hazards.

## 7. Domain profile bindings
Medical device risk-management profile: ISO 14971 "hazard", potential source of harm, is a clean match for the source reading of this class [S1, high]. The RC-3.0 definition adds "violate a safety invariant", which ISO 14971 does not include; a profile using ISO 14971 must say whether invariant violation without harm counts.

## 8. Physiological exemplar
In a patient with a pelvic fracture, bleeding from the pelvic venous plexus and fracture surfaces is the hazard: a process with the potential to exhaust compensation once loss exceeds roughly 30 to 40 percent of blood volume, which is where ATLS class III and IV haemorrhage begin [S2, high]. In the same emergency department, an ABO-incompatible red cell unit is a hazard to the recipient; transfusion of the wrong blood is a recognized serious hazard of transfusion reported every year in UK haemovigilance [S3, moderate].

## 9. Failure and pathophysiology
Reasoning about hazards fails in three common ways. Hazards are missed because analysis follows the components and not their interactions; systems-safety analysis argues that many losses come from unsafe interactions among working components [S4, high]. Hazards are scored only by likelihood, so a rare hazard of catastrophic severity is ranked below common trivial ones [S1, high]. And the hazard is named at the wrong scale, for example "bleeding" for a patient when the controllable source is one vessel (A53). [authoring judgment]

## 10. Observables and measurement
A hazard is not measured directly; its presence is established by analysis (hazard identification, FMEA, STPA) and by surveillance of incidents and near misses [S1, high] [S4, high]. What can be measured is exposure (for example estimated blood loss in mL, number of units transfused) and the reliability of the controls on it. [authoring judgment]

## 11. Temporal behaviour
A hazard persists until the source is removed or isolated; in haemorrhage, until surgical or angiographic control. Hazards appear with every change in system or use, so hazard logs are maintained across the life cycle, not written once [S1, high].

## 12. Clinical reasoning use
Question: what could harm this patient, from where, and what stands between the source and the harm? Ignoring the class lets a team treat the visible manifestation (low pressure) while the source (an uncontrolled bleed) stays active, or start a transfusion without the identification step that defends against the wrong-blood hazard. [authoring judgment]

## 13. Intervention and pharmacological evidence
The hierarchy of controls ranks hazard elimination above engineering safeguards, then administrative controls and warnings; ISO 14971 orders risk control the same way, with inherent safety by design first and information for safety last [Evidence: guideline] [S1, high]. In bleeding trauma, source control (surgery, angioembolization, pelvic binder for pelvic bleeding) is the intervention on the hazard itself [Evidence: guideline] [S5, moderate].

## 14. Non-biological realization
A software defect that can deliver a tenfold infusion dose; a battery with thermal-runaway potential. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A hazard h is a tuple (source, harm set H_h, context c, scale s, exposure pathway). Its contribution to a declared probability-weighted risk in context c is R_h = Σ_k P(harm k | h, c) · S_k, with S_k the severity of harm k [S1, high]; its contribution to a plain probability risk is the P(harm k | h, c) term alone. h is a hazard to invariant I if there exists a reachable trajectory x(t) under h with I(x(t)) = FALSE. [authoring judgment]

## 16. Parameters and ranges
Not warranted: a hazard is a qualitative source whose numbers (probability, severity, exposure) belong to Risk and to the named harm.

## 17. Computational realization
A `Hazard` entry in a hazard log, versioned (A35), with source, harm, context, scale and the list of controls that mitigate it. RT03 (ontology and profile resolver) attaches the hazard log of the active profile. RT05 (semantic validator) refuses a hazard with no harm or invariant reference. RT09 (assurance kernel) reads open hazards when gating actions and blocks optimization claims for a high-consequence deployment whose material hazards are not listed (A57). [authoring judgment]

## 18. Predicate roles
No release predicate names Hazard. Hazards feed P001 Viable indirectly, through the HardInvariantsSatisfied and NOT UncontainedCriticalFailure terms, and the Safety(a, Z_t) conjunct of P007 ActionAdmissible is evaluated against open hazards [S6, high]. [authoring judgment]

## 19. Executable check
`hazard_valid(h, profile)` refuses a hazard with no named harm or invariant, a hazard with no context or scale, and a hazard log for a high-consequence deployment that has an empty mitigation list on a severity-critical entry. Unknown severity is carried as UNKNOWN, not as low (A12).

## 20. Falsifier
If a source listed as a hazard could not, under any credible condition in the declared context, produce the named harm or violate the named invariant, the entry is not a hazard. Conversely, a loss traced to a source that was absent from a hazard log claimed to be complete falsifies the completeness claim.

## 21. Competency questions
- What are the material hazards to this patient or deployment, and what harm does each threaten?
- Which controls mitigate each hazard, and which hazards have none?
- At what scale is each hazard controllable?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unknown severity or probability is not treated as low.
- A32 Safety priority: controls on hazards dominate performance optimization.
- A53 Scale binding: a hazard is named at the scale at which it is controllable.
- A57 Hazard primacy: a high-consequence deployment identifies its material hazards before optimization claims are accepted.

## 23. Source register
- S1: International Organization for Standardization, ISO 14971:2019, Medical devices: application of risk management to medical devices, 3rd edition, terms and definitions and risk control clauses; clause numbers not verified; verified 2026-12-18.
- S2: American College of Surgeons, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, shock chapter, classes of haemorrhage; chapter/page not verified; verified 2026-12-18.
- S3: Serious Hazards of Transfusion (SHOT) Steering Group, Annual SHOT Report 2023 (published 2024), Chapter 10 Incorrect Blood Component Transfused (IBCT) and Chapter 3 Headline data: deaths, major morbidity and ABO-incompatible transfusions; page not verified; verified 2026-12-18.
- S4: Leveson NG, 2011, Engineering a Safer World: Systems Thinking Applied to Safety, MIT Press (page to confirm).
- S5: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001 and P007.

## 24. Known gaps and limitations
RC-3.0 C035 reparented Hazard from the union "Entity or process" to Disposition, which fixes the finding that the old parent did not capture the potential. What the change leaves open: the definition still names the bearer ("a source, condition, process, or circumstance") while the parent says the class is a potential, so bearer and disposition are not cleanly separated, and there is no relation from the hazard to its bearer; and Disposition itself is an upper-level node with no definition in this release, since C033 was not applied to the tables. Finding: the definition merges the ISO 14971 sense (source of harm) with the systems-safety sense ("violate a safety invariant"), which Leveson treats as a state; the record maps the state sense to BCSO:0289. Finding: no relation reads "threatens" or "could violate" from a hazard to a Safety invariant BCSO:0181, so that tie is stated only in prose.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
