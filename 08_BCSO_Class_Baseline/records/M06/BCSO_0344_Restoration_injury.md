---
id: BCSO:0344
label: Restoration injury
module: M06
parent: BCSO:0343
constraints: A05, A19, A21, A36
predicates: none
links:
  - BCSOR:044 BCSO:0057 | follows: restoration injury arises only after a prolonged resource deficit or interrupted flow
  - BCSOR:105 BCSO:0056 | triggered by: the replenishment itself (reperfusion, refeeding, sodium correction) starts the injury
  - BCSOR:024 BCSO:0342 | restoration injury produces damage beyond what the deficit had already caused
  - BCSOR:026 BCSO:0853 | the harm is carried by an abrupt rise in a flux into or out of a depleted compartment
  - BCSOR:073 BCSO:0224 | severity depends on the rate at which the depleted quantity is restored
  - BCSOR:025 BCSO:0170 | restoration injury contributes to complications of an otherwise indicated treatment
  - BCSOR:099 BCSO:0409 | a titration rule that caps restoration rate mitigates restoration injury
---
# BCSO:0344 Restoration injury

## 1. Identity
ID BCSO:0344, label Restoration injury, module M06 Dysfunction & Pathology, release parent BCSO:0343 Injury, tier 1.
Release definition (RC-3.0 draft): "Harm caused by the rate or manner of restoring a depleted resource or interrupted flow after prolonged deficit."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process: an injury whose stressor is the restoring itself. Parent Injury BCSO:0343 fits if "harm" is read as damage produced by a stress beyond tolerance (the restoring flux exceeds what the adapted, depleted tissue tolerates). The definition says "harm", which is broader than damage (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the depleted resource or interrupted flow, the duration of the deficit, the restoring process with its rate or manner, and the damage that is attributable to the restoring rather than to the deficit. Ischaemia-reperfusion injury after return of spontaneous circulation, refeeding syndrome, and osmotic demyelination after rapid correction of chronic hyponatraemia are instances.
- Injury BCSO:0343 by the deficit itself: ischaemic damage present before reperfusion. Test: would the damage have occurred at the moment of restoration if restoration were slower or differently delivered? If not, it is restoration injury.
- Adverse effect BCSO:0149: any harmful outcome of an intervention, including toxicity of the agent. Test: restoration injury is harm from restoring the depleted quantity, not from a foreign property of the agent.
- Complication BCSO:0170: a broader outcome class; restoration injury is one mechanism that contributes to it.
- Resource deficit BCSO:0057 and Replenishment BCSO:0056: the precondition and the trigger.
- Recovery process BCSO:0157: restoration that does not injure.

## 4. Necessary conditions
- A prior deficit of a resource or interruption of a flow, long enough for the tissue to adapt to it (the "prolonged" clause). Acute deficits corrected quickly rarely produce this class.
- A restoring process with a declared rate or manner.
- Damage attributable to the restoring step (dependent on rate or manner), distinct from damage already caused by the deficit.

## 5. Required attributes
- `resource_ref` or `flow_ref`, `deficit_duration` (with unit), `restoring_process_ref`, `restoration_rate` (quantity per time, with unit), `manner` (bolus, staged, controlled), `damage_ref[]`, `attribution_evidence` separating deficit damage from restoration damage, `time` (A02).

## 6. Connections
- is_a BCSO:0343 Injury (release parent).
- follows (BCSOR:044) BCSO:0057 Resource deficit: cardiac arrest, starvation, chronic hyponatraemia (a deficit of plasma tonicity relative to the adapted brain).
- triggered by (BCSOR:105) BCSO:0056 Replenishment: reperfusion, refeeding, correction.
- causes (BCSOR:024) BCSO:0342 Damage: reperfusion necrosis, demyelination, arrhythmia from hypophosphataemia.
- mediated by (BCSOR:026) BCSO:0853 Flux: oxygen flux into ischaemic tissue, phosphate and potassium flux into cells on refeeding, water flux out of adapted brain cells on rapid sodium correction.
- changes at rate (BCSOR:073) BCSO:0224 Rate of change: harm depends on mmol/L per 24 h, kcal/kg per day, reperfusion pressure.
- contributes to (BCSOR:025) BCSO:0170 Complication.
- mitigated by (BCSOR:099) BCSO:0409 Titration rule: correction-rate caps and staged feeding.

## 7. Domain profile bindings
Not warranted: no single external code covers restoration injury as a class; specific entities (refeeding syndrome, osmotic demyelination syndrome, reperfusion injury) have codes that belong in a clinical domain profile.

## 8. Physiological exemplar
Ischaemia-reperfusion after resuscitation: the post-cardiac arrest syndrome combines brain injury, myocardial dysfunction and a systemic ischaemia-reperfusion response after return of spontaneous circulation [S1, high]. On reperfusion, a burst of reactive oxygen species, calcium overload and opening of the mitochondrial permeability transition pore in the first minutes kill cells that survived the ischaemia [S2, high]; in myocardial infarction reperfusion injury may account for up to half of final infarct size [S2, moderate]. After resuscitation from haemorrhagic shock, gut and limb reperfusion releases mediators that contribute to systemic inflammation and organ dysfunction [S3, moderate]. Refeeding after prolonged starvation drives phosphate, potassium and magnesium into cells under insulin and can cause hypophosphataemia, arrhythmia and heart failure [S4, high]. Rapid correction of chronic hyponatraemia shrinks brain cells that had shed organic osmolytes and can cause osmotic demyelination [S5, high].

## 9. Failure and pathophysiology
The adaptations that let tissue survive the deficit (osmolyte loss in the brain, depleted intracellular phosphate, ischaemic loss of ATP with intracellular sodium and calcium loading) become the vulnerability when the deficit is removed abruptly [S2, high] [S5, high]. The reasoning failure is to treat restoration as purely beneficial and to read faster normalization of the number as better care: "the sodium is normal" can coincide with the start of demyelination (A05). [authoring judgment]

## 10. Observables and measurement
Rate of correction of plasma sodium (mmol/L per 24 h) [S5, high]; serum phosphate, potassium and magnesium daily during early refeeding [S4, high]; post-reperfusion troponin and imaging; post-arrest neurological examination and biomarkers [S1, high]. Attribution to the restoration step rather than the deficit is rarely observable directly and usually rests on timing and mechanism. [authoring judgment]

## 11. Temporal behaviour
Reperfusion injury begins in the first minutes of restored flow [S2, high]. Refeeding syndrome typically appears within the first days of feeding [S4, high]. Osmotic demyelination becomes clinically apparent days after over-rapid correction [S5, high]. The deficit must have lasted long enough for adaptation: chronic hyponatraemia is conventionally hyponatraemia present 48 hours or more [S6, high].

## 12. Clinical reasoning use
Question: will restoring this resource at this rate harm the tissue that adapted to its absence? It sets pacing of nutrition, sodium correction and post-arrest oxygen and haemodynamic targets. Ignoring it leads to maximal-rate correction, judged by how fast the number normalizes. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Chronic hyponatraemia: limit the rise in serum sodium to 10 mmol/L in the first 24 h and 8 mmol/L in each subsequent 24 h [Evidence: guideline] [S6, high].
- Refeeding: in patients at high risk start nutrition at no more than 10 kcal/kg/day, 5 kcal/kg/day in extreme cases, increase slowly, and supplement potassium, phosphate and magnesium [Evidence: guideline] [S4, high].
- Post-arrest: avoid hyperoxaemia and target SpO2 94 to 98 percent after return of spontaneous circulation [Evidence: guideline] [S7, high].
- Myocardial reperfusion injury: remote ischaemic conditioning did not improve clinical outcomes in a large trial [Evidence: RCT] [S8, high], so no adjunct against reperfusion injury is established. [authoring judgment]

## 14. Non-biological realization
Thundering herd after an outage: when a service returns, every client retries at once and the restored service is knocked down again; cold-start cache stampede; inrush current when power is restored to a transformer [authoring judgment]. Mapping kind: control (rate of restoration exceeds the tolerance of a system adapted to the deficit; mitigation by backoff and staged ramp-up); TM0.

## 15. Mathematical representation
Let x(t) be the depleted quantity, x* its normal value, and a(t) an adaptation state that tracks x with time constant T_a: da/dt = (x − a)/T_a. Tissue tolerates the mismatch |x − a| up to τ. Restoration at rate r = dx/dt over an interval produces mismatch m(t) = x(t) − a(t); restoration injury occurs when m(t) > τ, with damage accruing as in Injury BCSO:0343: dD/dt = k · max(0, m − τ). After a prolonged deficit a ≈ x_low; restoring at rate r for long times gives a steady lag m_ss ≈ r · T_a, so the safe-rate condition is r ≤ τ / T_a. This expresses both clauses of the definition: "rate" (r) and "after prolonged deficit" (a has had time to adapt). The cap of 8 to 10 mmol/L per 24 h on sodium correction is a clinical estimate of τ / T_a for the adapted brain [S6, high] [authoring judgment].

## 16. Parameters and ranges
- maximum sodium rise in chronic hyponatraemia, first 24 h | r_Na,1 | 10 | mmol/L per 24 h | [S6, high]
- maximum sodium rise in each subsequent 24 h | r_Na,2 | 8 | mmol/L per 24 h | [S6, high]
- duration defining chronic hyponatraemia | T_chronic | 48 or more | h | [S6, high]
- initial energy intake, high refeeding risk | E_0 | 10 (5 in extreme cases) | kcal/kg/day | [S4, high]
- post-ROSC oxygen saturation target | SpO2_target | 94 to 98 | percent | [S7, high]
- fraction of final infarct size attributable to reperfusion injury | f_RI | up to about 50 | percent | [S2, moderate]

## 17. Computational realization
A `RestorationInjuryRisk` assessment attached to any planned replenishment of a resource after a declared deficit of duration above a profile threshold. RT08 (planner) must emit a rate-bounded plan (titration rule BCSO:0409) rather than a target value alone; RT05 (semantic validator) refuses a replenishment order with no rate when the deficit is flagged chronic; RT11 (monitor) tracks the realized correction rate (for example Δ[Na+] per rolling 24 h) and raises an escalation if it exceeds the cap, even while the value is still below normal. RT09 (assurance kernel) treats breach of a correction-rate cap as a safety-invariant violation. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Restoration injury in its source basis; it bears on P007 ActionAdmissible only through the hazards and rate constraints attached to the replenishing intervention.

## 19. Executable check
`check_restoration(plan, deficit)` refuses a replenishment plan for a deficit flagged prolonged that has no declared rate or ramp, refuses a plan whose rate exceeds the profile cap, and refuses to count a correction-rate breach as success because the target value was reached.

## 20. Falsifier
If, in a well-measured cohort with prolonged deficit, damage after restoration was independent of the restoration rate and manner (fast and slow correction producing the same damage), the harm was due to the deficit, not to restoration, and the class does not apply there.

## 21. Competency questions
- Has the deficit lasted long enough for tissue to adapt, so that restoration itself is a hazard?
- What restoration rate is safe, and is the realized rate within it?
- Is post-restoration damage attributable to the deficit or to how it was corrected?

## 22. Axiom bindings
- A05 Action is not success: normalizing the value does not mean the restoring action succeeded safely.
- A19 Sequence semantics: staged restoration is a dependency on rate and time, not a narrative note.
- A21 Adverse response monitoring: benefit (normalization) and harm (restoration injury) are monitored together.
- A36 Reversibility awareness: osmotic demyelination and reperfusion necrosis are hard to reverse, which raises the evidence threshold for fast correction.

## 23. Source register
- S1: Neumar RW, Nolan JP, Adrie C et al., 2008, Post-cardiac arrest syndrome: epidemiology, pathophysiology, treatment, and prognostication. A consensus statement from the International Liaison Committee on Resuscitation, Circulation 118(23):2452 to 2483.
- S2: Yellon DM and Hausenloy DJ, 2007, Myocardial reperfusion injury, New England Journal of Medicine 357(11):1121 to 1135, doi:10.1056/NEJMra071667.
- S3: Eltzschig HK and Eckle T, 2011, Ischemia and reperfusion: from mechanism to translation, Nature Medicine 17(11):1391 to 1401, doi:10.1038/nm.2507.
- S4: National Institute for Health and Care Excellence, 2006 (updated 2017), Nutrition support for adults: oral nutrition support, enteral tube feeding and parenteral nutrition, clinical guideline CG32.
- S5: Sterns RH, 2015, Disorders of plasma sodium: causes, consequences, and correction, New England Journal of Medicine 372(1):55 to 65, doi:10.1056/NEJMra1404489.
- S6: Spasovski G, Vanholder R, Allolio B et al., 2014, Clinical practice guideline on diagnosis and treatment of hyponatraemia, European Journal of Endocrinology 170(3):G1 to G47, doi:10.1530/EJE-13-1020.
- S7: Nolan JP, Sandroni C, Böttiger BW et al., 2021, European Resuscitation Council and European Society of Intensive Care Medicine guidelines 2021: post-resuscitation care, Resuscitation 161:220 to 269.
- S8: Hausenloy DJ, Kharbanda RK, Møller UK et al., 2019, Effect of remote ischaemic conditioning on clinical outcomes in patients with acute myocardial infarction (CONDI-2/ERIC-PPCI), Lancet 394(10207):1415 to 1424.

## 24. Known gaps and limitations
Release finding: the definition says "harm" while the parent Injury requires "damage"; harm from restoration that is functional but leaves no persistent alteration (transient refeeding arrhythmia that resolves) fits the definition but not the parent. Either the definition should say damage, or the parent should be Pathological process BCSO:0081. The "prolonged deficit" clause is not quantified; profiles must set it per resource (48 h for hyponatraemia is guideline-defined; refeeding uses intake history of more than 5 to 10 days in NICE risk criteria, to confirm). Wanted relation: "restores" from a process to a depleted resource with a rate attribute; BCSOR:017 replenishes runs from the process, so it cannot be used from this class. The adaptation model in field 15 is authoring judgment, not a validated model.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 tier 1. CM0: coherent specification only, not independently reviewed or tested.
