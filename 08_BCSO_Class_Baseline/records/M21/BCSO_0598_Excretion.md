---
id: BCSO:0598
label: Excretion
module: M21
parent: BCSO:0597
constraints: A53, A45, A12
predicates: none
links:
  - BCSOR:001 BCSO:0576 | part of: excretion is one constituent of the agent disposition process, alongside absorption, distribution and biotransformation
  - BCSOR:018 BCSO:0006 | constrained by: excretion runs across a declared exit interface (glomerular filtration barrier, tubular epithelium, biliary canaliculus, alveolus)
  - BCSOR:027 BCSO:0016 | excretion is moderated by system state: renal perfusion and glomerular filtration fall in shock and acute kidney injury
  - BCSOR:027 BCSO:0611 | only the unbound fraction is filtered at the glomerulus, so filtration-driven excretion scales with it
  - BCSOR:025 BCSO:0577 | contributes to: renal (and biliary) excretion of unchanged agent contributes its share to total clearance
---
# BCSO:0598 Excretion

## 1. Identity
ID BCSO:0598, label Excretion, module M21 Pharmacokinetics & Exposure, parent BCSO:0597 Elimination (RC-3.0 Tier 2 addition).
Definition: "Removal of an agent or its transformation products unchanged from the system across an exit interface."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A process: the transfer of molecules of an agent (or of its transformation products) out of the focal system through an exit interface, without chemical change during that transfer. Parent Elimination (BCSO:0597) fits: excretion and biotransformation are the two routes by which an agent is removed. [authoring judgment]

## 3. Scope and distinctions
An instance is the removal of a named chemical species by a named route over an interval: urinary excretion of unchanged gentamicin; urinary excretion of the esmolol acid metabolite; urinary excretion of normetanephrine and vanillylmandelic acid conjugates after noradrenaline.
- Biotransformation BCSO:0589: chemical conversion of the agent. Test: does the species leaving the system differ chemically from the species that entered the process? If the change happens inside the body before transfer, it is biotransformation followed by excretion of the product.
- Elimination BCSO:0597 (parent): all irreversible loss of the parent agent; excretion is the share that leaves unchanged by a route.
- Distribution BCSO:0594: reversible transfer between compartments inside the system. Test: is the agent still within the system boundary (BCSO:0004) after the transfer?
- Pathway-specific clearance BCSO:0607: the quantity (renal clearance) that measures excretion; excretion is the process.
- Transformation product BCSO:0610: what may be excreted; excretion is the removal.

## 4. Necessary conditions
- A declared exit interface between the system and its environment (kidney, bile, lung, sweat, breast milk). Remove it and the transfer is distribution, not excretion.
- The species removed is chemically identical to the species presented to the interface. If chemical conversion occurs, the class does not apply to the parent agent.
- Irreversibility with respect to the system: enterohepatic recycling of biliary excreted agent is excretion only for the fraction finally lost in faeces.

## 5. Required attributes
- `species_ref` (parent agent or named transformation product), `route` (renal filtration, tubular secretion, biliary, pulmonary, other), `interface_ref`, `interval`, `amount_excreted` (Ae) or `rate`, `fraction_excreted_unchanged` (fe), `system_state_ref` (GFR, perfusion), `scale` (organ or whole body, A53), `time`.

## 6. Connections
- is_a BCSO:0597 Elimination (parent).
- part of (BCSOR:001) BCSO:0576 Agent disposition process: the excretion step of ADME.
- constrained by (BCSOR:018) BCSO:0006 Interface: the exit interface sets what can pass (size, charge, transporter).
- moderated by (BCSOR:027) BCSO:0016 System state: renal hypoperfusion and AKI in shock lower glomerular filtration.
- moderated by (BCSOR:027) BCSO:0611 Unbound fraction: filtration removes only unbound agent.
- contributes to (BCSOR:025) BCSO:0577 Clearance: CL_R adds to total clearance.
- Wanted incoming (not editable here): BCSO:0607 Pathway-specific clearance is about this process (written in that record).

## 7. Domain profile bindings
Not warranted: excretion as a process has no clean external code; urinary amounts excreted are bound as LOINC observations or CDISC PK parameters in measurement records.

## 8. Physiological exemplar
Noradrenaline is removed mainly by uptake and metabolism (COMT and MAO); its metabolites (normetanephrine, vanillylmandelic acid) are excreted in urine mainly as sulfate and, to a lesser extent, glucuronide conjugates, and only small quantities of noradrenaline appear unchanged [S1, moderate]. So excretion of the parent is a minor elimination route for the pressor, while excretion of products is the main route out for its carbon. Esmolol is hydrolysed by red blood cell esterases; its acid metabolite is excreted in urine, so renal function matters for the metabolite, not the parent [S2, moderate].

## 9. Failure and pathophysiology
In shock, glomerular filtration falls with renal perfusion and in acute kidney injury, so agents with a large fraction excreted unchanged (aminoglycosides, vancomycin) accumulate [S3, high]. Early sepsis and high cardiac output can show augmented renal clearance, raising excretion above normal [S3, moderate]. A reasoning failure is assuming a drug is unaffected by AKI because the parent is metabolized, when an active or toxic product depends on excretion. [authoring judgment]

## 10. Observables and measurement
Amount excreted unchanged in urine over a timed collection (Ae, mg) with plasma AUC over the same interval gives renal clearance CL_R = Ae / AUC [S4, high]. Creatinine clearance or eGFR is the routine surrogate for filtration capacity [S4, high]. Biliary and other routes are rarely measured clinically. [authoring judgment]

## 11. Temporal behaviour
Excretion rate follows plasma concentration of the unbound species with first-order kinetics when filtration dominates; it falls within hours of a drop in GFR and recovers with renal recovery, often days later [authoring judgment]. Product excretion lags parent exposure by the product's own formation and elimination time course [S4, moderate].

## 12. Clinical reasoning use
Question: does this agent (or its active product) depend on the kidney to leave the body? The why_needed draft is borne out: knowing fe separates renally adjusted drugs from hepatically adjusted ones [S4, high]. Ignoring it causes accumulation in AKI and wrong attribution of toxicity. [authoring judgment]

## 13. Intervention and pharmacological evidence
Renal dose adjustment for drugs with substantial renal excretion, keyed to estimated creatinine clearance, is standard labelling practice [Evidence: guideline] [S4, high]. Urinary alkalinization to increase excretion of weak acids (salicylate) is an established toxicology measure [Evidence: expert consensus] [S4, moderate].

## 14. Non-biological realization
Eviction of unchanged items from a cache or queue to an external sink (a log shipped off-host, a message dead-lettered out of the system), as opposed to transforming them in place. The translation note "deletion or eviction of unchanged input" fits. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Excretion rate of species s by route r: dAe_s,r/dt = CL_r,s × C_s(t). Renal: CL_R = fu × GFR + CL_secretion − reabsorbed fraction. Fraction excreted unchanged fe = CL_R / CL = Ae_∞ / (F × Dose). Total elimination of the parent = excretion + biotransformation: CL = CL_R + CL_m.

## 16. Parameters and ranges
- normal adult glomerular filtration rate | GFR | about 125 | mL/min | [S5, high]
- filtration clearance of an agent | CL_filt | fu × GFR | mL/min | [S4, high]
- fraction of dose excreted unchanged | fe | CL_R / CL, agent-specific | dimensionless | [S4, high]
- normal adult creatinine clearance | CrCl | about 90 to 130 | mL/min | [S4, moderate]

## 17. Computational realization
An `EliminationRoute(kind=excretion, route, species, fe)` attached to each agent's disposition model. RT07 (reasoning engine) recomputes CL_R from current CrCl and fe when renal function changes; RT11 (monitor) raises the change; RT05 (semantic validator) refuses to treat a metabolized parent as renally independent when an active product has fe recorded (A12: unknown fe is UNKNOWN, not zero). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Excretion feeds predicted exposure, which P017 ReassessmentRequired reads when deciding whether nonresponse followed adequate exposure. [authoring judgment]

## 19. Executable check
Given an agent profile and a renal function value, the check computes CL_R and flags dose review when fe ≥ the profile threshold and CrCl is below its limit. It refuses an excretion record whose species is not the parent or a declared transformation product, refuses fe greater than 1, and refuses an Ae without a collection interval.

## 20. Falsifier
If, for an agent recorded with fe near 1, plasma exposure stayed unchanged when GFR fell by half in the same patient (with no change in other pathways), the record's claim that excretion governs its elimination would be wrong for that agent.

## 21. Competency questions
- What fraction of this agent leaves the body unchanged in urine, and does it need renal dose adjustment?
- Is an active or toxic transformation product cleared by excretion, so that AKI raises its exposure even if the parent is unaffected?
- Has shock-related renal hypoperfusion reduced excretion of a drug the patient is receiving?

## 22. Axiom bindings
- A53 Scale binding: renal excretion (organ scale) is distinct from whole-body elimination.
- A45 Reference contextuality: a normal fe or CL_R names the population and renal function it came from.
- A12 Uncertainty explicitness: an unknown excretion route is represented as unknown, not as zero renal dependence.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3 (metabolism and elimination).
- S2: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (revision to confirm).
- S3: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S5: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; glomerular filtration chapter (chapter/page to confirm).

## 24. Known gaps and limitations
Release finding: the definition "an agent or its transformation products unchanged" is ambiguous; it should read "an agent, or a transformation product, in unchanged chemical form", since a transformation product is by definition changed relative to the parent. Release finding: there is no relation for "removed by" or "eliminated via" from an agent or product to its elimination route, so the product-to-excretion tie is carried in Transformation product BCSO:0610 by BCSOR:003 participates in. The interface link uses BCSOR:018 constrained by; an "occurs across" relation would be more exact. Wanted link: none beyond Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only, not independently reviewed or tested.
