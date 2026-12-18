---
id: BCSO:0574
label: Administered agent
module: M21
parent: BCSO:0173
constraints: A01, A16, A21
predicates: none
links:
  - BCSOR:003 BCSO:0575 | the agent's bearer participates in each administration event that delivers it
  - BCSOR:003 BCSO:0576 | the agent's bearer participates in the disposition process that absorbs, distributes, transforms and eliminates it
  - BCSOR:122 BCSO:0529 | acts at: the agent initiates its effect at a pharmacological target (noradrenaline at adrenoceptors)
  - BCSOR:120 BCSO:0635 | binds: the agent associates with receptors; binding alone asserts no functional consequence
  - BCSOR:098 BCSO:0288 | the administered agent carries recognized hazards (extravasation necrosis, arrhythmia, excessive vasoconstriction)
---
# BCSO:0574 Administered agent

## 1. Identity
ID BCSO:0574, label Administered agent, module M21 Pharmacokinetics & Exposure, parent BCSO:0173 Role (RC-3.0 Tier 1 addition).
Definition: "Role borne by an exogenous entity introduced into a system to modulate its state, and subject to that system's disposition processes."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A role, borne by a material entity (a drug substance, a blood product, an oxygen mixture). The same molecule can bear the role or not: noradrenaline infused from a bag bears it; noradrenaline released from sympathetic nerve terminals is an endogenous ligand and does not. Parent Role (BCSO:0173) fits, because the role exists only relative to a focal system and an act of introduction. [authoring judgment]

## 3. Scope and distinctions
An instance is an exogenous entity, introduced into a declared focal system, that the system then disposes of. Examples: noradrenaline infused IV in septic shock; esmolol given as a bolus; tranexamic acid in trauma.
- Endogenous ligand BCSO:0522: produced by the system itself. Test: was it introduced across the system boundary? Endogenous noradrenaline fails the test even at an identical plasma concentration.
- Ligand BCSO:0523 and Modulator BCSO:0526: roles defined by what the entity does at a target. Administered agent is defined by origin and by being disposed of. One entity often bears all three roles at once.
- Administration event BCSO:0575: the act of delivery, not the thing delivered.
- Intervention BCSO:0133: the process; the agent is a participant in it.
- Hazard BCSO:0288: an agent may carry hazards, but a hazard need not be administered.

## 4. Necessary conditions
- Exogenous origin relative to a declared focal system boundary (A01). Remove it and the entity is endogenous.
- Introduction into the system by a route. Without it there is only a stored product.
- Subjection to the system's disposition processes. An entity the system cannot absorb, distribute or eliminate (an inert implant) is a device, not an administered agent.
- An intended effect on system state ("to modulate"); accidental exposures sit awkwardly, see field 24.

## 5. Required attributes
- `substance_ref` (the bearer, with salt form and whether dose is expressed as base or salt), `focal_system_ref`, `intended_target_ref`, `administration_events[]`, `disposition_model_ref`, `hazards[]`, `context` (A01).

## 6. Connections
- is_a BCSO:0173 Role (parent).
- participates in (BCSOR:003) BCSO:0575 Administration event: each pump start or bolus delivers the agent.
- participates in (BCSOR:003) BCSO:0576 Agent disposition process: once inside, the system distributes, metabolizes (COMT, MAO) and eliminates it.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: noradrenaline acts at alpha-1 adrenoceptors on vascular smooth muscle and beta-1 adrenoceptors on myocardium.
- binds (BCSOR:120) BCSO:0635 Receptor: association with the receptor, recorded separately from efficacy (BCSO:0521).
- has hazard (BCSOR:098) BCSO:0288 Hazard: extravasation necrosis, arrhythmia, digital and splanchnic ischaemia.
- Wanted: administered by route (BCSOR:123) BCSO:0587 Administration route and transformed into (BCSOR:124) BCSO:0586 Active metabolite, both Tier 2 (field 24).

## 7. Domain profile bindings
In a pharmacology domain profile the bearer, not the role, takes external codes: noradrenaline is ATC C01CA03 in the WHO ATC index [S4, high]. The role itself has no external code. [authoring judgment]

## 8. Physiological exemplar
Noradrenaline (norepinephrine) infused IV for septic or haemorrhagic shock. It is a peripheral vasoconstrictor through alpha-adrenergic action and an inotropic stimulator of the heart through beta-adrenergic action [S1, high]; at receptor level these are alpha-1 and beta-1 adrenoceptors [S2, high]. Once infused it is subject to disposition: steady-state plasma concentration within about 5 minutes, volume of distribution 8.8 L, about 25 percent protein bound, metabolized in the liver and other tissues by COMT and MAO to inactive normetanephrine and vanillylmandelic acid, mean half-life about 2.4 minutes [S1, high]. A beta-blocker (esmolol, or chronic metoprolol) is a second administered agent in the same patient, acting at beta-1 adrenoceptors to blunt the heart-rate rise of baroreflex compensation [S2, high].

## 9. Failure and pathophysiology
The agent fails to reach its target (infiltrated line, wrong pump channel), reaches it in the wrong amount (base versus salt confusion, a mg/microgram error), or harms (extravasation causing local necrosis, treated by phentolamine infiltration per the label) [S1, high]. Drug interactions change effect: co-administration with MAO inhibitors or tricyclic antidepressants can cause severe prolonged hypertension [S1, high]. The reasoning failure is treating the infused noradrenaline as if it were endogenous sympathetic tone, so a blood pressure held by the pump is read as compensation (A07). [authoring judgment]

## 10. Observables and measurement
The agent is identified from the order and the pump record (substance, concentration, rate). Its presence in plasma can be assayed (catecholamine assay), but in routine shock care the observable is the effect (MAP), not the level [S3, moderate]. [authoring judgment]

## 11. Temporal behaviour
The role begins at introduction and ends when the agent and its active products are eliminated. For noradrenaline that is minutes after stopping (half-life about 2.4 min) [S1, high]; for chronic metoprolol, hours [S2, moderate].

## 12. Clinical reasoning use
Question: is this effect coming from the patient or from something we gave? Ignoring the class merges exogenous support with endogenous compensation: a patient on 0.3 microgram/kg/min of noradrenaline with a MAP of 65 mmHg is not compensating, they are supported, and P002 Compensated excludes external support unless the profile says otherwise. A beta-blocked patient's normal heart rate is an administered-agent effect, not reassurance. [authoring judgment]

## 13. Intervention and pharmacological evidence
Noradrenaline is the recommended first-line vasopressor in adult septic shock [Evidence: guideline] [S3, high]. Phentolamine infiltration is the labelled antidote for extravasation [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
A configuration patch, steering vector or retrieved document injected into a running model or service: exogenous, introduced to change behaviour, and subject to the host's processing, caching and eviction. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A role assignment R = (e, S, t_in, M) where e is the bearer entity, S the focal system, t_in the set of introduction times, and M the disposition model (field 15 of BCSO:0576). The amount of agent in S obeys dA/dt = input(t) − elimination(A, t); endogenous production of the same molecule is a separate source term R_endo that the role excludes.

## 16. Parameters and ranges
- noradrenaline volume of distribution | Vd_NE | 8.8 | L | [S1, high]
- noradrenaline mean half-life | t_half_NE | about 2.4 | min | [S1, high]
- noradrenaline plasma protein binding | fu_bound_NE | about 25 | percent | [S1, high]
- noradrenaline average metabolic clearance | CL_NE | 3.1 | L/min | [S1, high]

## 17. Computational realization
An `AdministeredAgent` record: `{id, substance_ref, salt_form, dose_basis (base|salt), focal_system_ref, target_refs[], hazards[], disposition_model_ref}`. RT03 (ontology and profile resolver) resolves the substance to its profile codes; RT04 (type and unit checker) refuses a dose whose base/salt basis is undeclared; RT05 (semantic validator) refuses to count an administered agent's effect as internal compensation; RT11 (monitor) tracks hazards and effects concurrently (A21). [authoring judgment]

## 18. Predicate roles
No predicate names this class in its source basis. It is an indirect input to P002 Compensated, whose CompensationActive term excludes external support (BCSO:0136), so the runtime needs to know which effects come from an administered agent, and to P007 ActionAdmissible, whose HardContraindication term reads the agent's interactions. [authoring judgment]

## 19. Executable check
`declare_agent(substance, system, origin)` refuses an agent whose origin is endogenous to the declared system, refuses a substance with no dose basis (base or salt), and refuses an agent with no declared disposition (the record must say how it leaves the system or that this is unknown).

## 20. Falsifier
If an entity introduced from outside were shown not to be processed by the system at all (no distribution, no transformation, no elimination) yet still modulated its state, the definition's second clause would be wrong for that case, and the class would need to admit non-disposed agents.

## 21. Competency questions
- Which effects in this patient come from administered agents, and which from endogenous regulation?
- Which administered agents act at the same target (noradrenaline and a beta-blocker at beta-1)?
- What hazards does each administered agent carry, and are they being monitored?

## 22. Axiom bindings
- A01 Contextualized identity: "exogenous" is defined only relative to a declared focal system boundary.
- A16 Intervention rationale: an administered agent references its target, rationale, expected response and monitoring.
- A21 Adverse response monitoring: benefit (MAP) and harm (ischaemia, arrhythmia) are monitored together.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, sections 2, 7, 12.1, 12.3 (labeling.pfizer.com and pfizermedical.com).
- S2: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; adrenergic agonists and antagonists chapters (edition and page to confirm).
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Intensive Care Medicine 47(11):1181 to 1247, doi:10.1007/s00134-021-06506-y.
- S4: WHO Collaborating Centre for Drug Statistics Methodology, ATC/DDD Index, entry C01CA03 norepinephrine (whocc.no; year of index to confirm).

## 24. Known gaps and limitations
The definition says "to modulate its state", which excludes accidental or toxic exposures that the system still disposes of; a toxicology profile would want them in. Release finding: the modulation chain lacks a relation from an administered agent to its endogenous counterpart ("exogenous form of"), so the distinction from BCSO:0522 is carried only in text. Wanted links: BCSOR:123 BCSO:0587 Administration route, Tier 2; BCSOR:124 BCSO:0586 Active metabolite, Tier 2. BCSOR:121 modulates was not used: noradrenaline partly supplies vascular tone rather than changing its gain, which the relation's semantics exclude. The label's clearance (3.1 L/min) and half-life (2.4 min) with Vd 8.8 L are not exactly consistent with t1/2 = 0.693 Vd/CL (which gives about 2.0 min); they likely come from different studies.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only, not independently reviewed or tested.
