---
id: BCSO:0607
label: Pathway-specific clearance
module: M21
parent: BCSO:0577
constraints: A43, A45, A53, A39
predicates: none
links:
  - BCSOR:001 BCSO:0577 | part of: a pathway-specific clearance is one additive part of total clearance
  - BCSOR:103 BCSO:0589 | is about: a metabolic partial clearance is about one biotransformation pathway and quantifies its contribution
  - BCSOR:103 BCSO:0598 | is about: the renal partial clearance is about excretion of unchanged agent
  - BCSOR:027 BCSO:0606 | moderated by: pathway inhibition reduces the partial clearance of the inhibited pathway
  - BCSOR:027 BCSO:0605 | moderated by: pathway induction raises the partial clearance of the induced pathway
  - BCSOR:077 BCSO:0240 | a partial clearance has the quantity kind volumetric flow rate, like total clearance
  - BCSOR:079 BCSO:0242 | a partial clearance carries a volume per time unit such as L/h or mL/min
---
# BCSO:0607 Pathway-specific clearance

## 1. Identity
ID BCSO:0607, label Pathway-specific clearance, module M21 Pharmacokinetics & Exposure, release parent BCSO:0577 Clearance (RC-3.0 Tier 2 addition).
Release definition (RC-3.0 draft): "Portion of total clearance attributable to one elimination pathway; partial clearances are additive."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quantity: a model parameter with the same quantity kind and units as total clearance, indexed to one pathway. Parent Clearance (BCSO:0577) fits both as is_a (it is a clearance) and mereologically (it is a part of the total), which is why the record states both readings. [authoring judgment]

## 3. Scope and distinctions
An instance is the clearance of one agent by one declared pathway in one system: the CYP2D6 partial clearance of metoprolol; the renal partial clearance of an agent excreted unchanged; the COMT partial clearance of noradrenaline.
- Clearance BCSO:0577 (parent): the total, the sum over pathways.
- Extraction ratio BCSO:0619 (Tier 3): organ-level efficiency; partial clearance is the organ or pathway contribution in volume per time.
- Pathway capacity phenotype BCSO:0604: a categorical predictor of this quantity.
- Pathway inhibition BCSO:0606 and Pathway induction BCSO:0605: processes that change it.
- Fraction metabolized fm: the dimensionless ratio of this quantity to the total; the two are not interchangeable, and fm is what bounds the exposure effect of changing one pathway.
- Organ clearance versus pathway clearance: hepatic clearance may comprise several enzymatic pathways, so "pathway" must be declared at a stated granularity (organ, enzyme, or reaction), which is a scale declaration (A53).

## 4. Necessary conditions
- A named pathway at a declared granularity, and a named agent.
- First-order elimination over the declared range, as for total clearance; a saturable pathway has a concentration-dependent partial clearance.
- Additivity with the other declared pathways to the measured total: partial clearances that do not sum to the total mean a pathway is missing or double counted.

## 5. Required attributes
- `agent_ref`, `pathway_ref`, `granularity` (organ, enzyme, reaction), `value`, `unit`, `fm`, `reference_fluid`, `model_ref`, `population_ref`, `basis` (mass balance, in vitro scaling, interaction study), `time`.

## 6. Connections
- is_a BCSO:0577 Clearance (parent), and part of (BCSOR:001) BCSO:0577: the partial clearances sum to it.
- is about (BCSOR:103) BCSO:0589 Biotransformation: for a metabolic pathway.
- is about (BCSOR:103) BCSO:0598 Excretion: for the renal or biliary pathway.
- moderated by (BCSOR:027) BCSO:0606 Pathway inhibition and (BCSOR:027) BCSO:0605 Pathway induction.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: volumetric flow rate.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: L/h, mL/min.
- Incoming: BCSO:0604 Pathway capacity phenotype is an indicator of it.
- Wanted: BCSO:0619 Extraction ratio (Tier 3).

## 7. Domain profile bindings
In a CDISC SDTM PP profile, renal clearance has its own parameter test code (CLR) distinct from total clearance, which is the one routine case where a partial clearance is coded separately; metabolic partial clearances are generally reported as derived quantities in the analysis rather than as coded parameters [S4, low].

## 8. Physiological exemplar
Noradrenaline's total metabolic clearance is high, about 3.1 L/min, and is carried by COMT, MAO and neuronal and extraneuronal uptake acting throughout the body, which is why the total exceeds hepatic blood flow [S1, high] [S2, moderate]; the split of that total between the individual pathways is not resolved by the cited label and is therefore left unquantified here. The clinically decisive example is metoprolol, whose clearance runs mainly through CYP2D6, so the partial clearance carried by that one enzyme is a large share of the total and its loss (by phenotype or by inhibition) changes exposure severalfold [S3, moderate]. The contrasting case in the same exemplar is esmolol, hydrolysed by red-cell esterases, where the partial clearance by that pathway dominates and is independent of liver and kidney function [S5, moderate].

## 9. Failure and pathophysiology
A pathway's partial clearance falls with the organ or enzyme that carries it: renal partial clearance with glomerular filtration in hypoperfusion and acute kidney injury, hepatic partial clearance with hepatic blood flow in shock for flow-limited pathways [S6, high] [S2, moderate]. The reasoning failure is at the level of the sum. When one pathway is lost, the remaining pathways do not expand to compensate, so the exposure rise is governed by that pathway's fm; a single-pathway agent (high fm) is fragile and a multi-pathway agent is robust, and the same inhibitor therefore produces a severalfold change in one victim and almost none in another [S6, high]. Conversely, a spare pathway taking over can be saturable, so the agent moves out of first-order kinetics while apparently still being cleared [S6, moderate].

## 10. Observables and measurement
Renal partial clearance is measured directly as the urinary excretion rate of unchanged agent divided by plasma concentration, and its fraction fe as the amount recovered unchanged divided by the dose [S6, high]. A metabolic partial clearance is estimated from metabolite recovery, from the change in total clearance under a selective inhibitor, or by scaling in vitro intrinsic clearance from recombinant enzymes and hepatocytes [S6, high]. Each route carries a different error, and the record must say which was used (A45).

## 11. Temporal behaviour
A parameter, time indexed through the organ and enzyme that carry it: renal partial clearance tracks filtration minute to minute in shock and over days in injury and recovery; an inhibited metabolic partial clearance falls within a dose of the inhibitor; an induced one rises over days. The agent's half-life responds to the sum, not to any single pathway. [authoring judgment]

## 12. Clinical reasoning use
Question: which route carries most of this agent's clearance, and is that route intact in this patient? That one question decides whether an organ failure or an interaction matters at all, and it is the reason a drug cleared by several routes can be given with far less adjustment than one cleared by a single route. [authoring judgment] It is also why an interaction alert without fm is uninformative: the alert says a pathway is inhibited, the partial clearance says how much of the drug went that way [S6, high].

## 13. Intervention and pharmacological evidence
Renal dose adjustment is anchored on the renally excreted fraction fe and on estimated filtration, as stated in labels and pharmacokinetics texts [Evidence: guideline] [S6, high]. Selecting an agent whose dominant partial clearance avoids the impaired or inhibited route (esmolol in a patient with hepatic and renal hypoperfusion) is standard practice supported by the agent's clinical pharmacology [Evidence: expert consensus] [S5, moderate]. The additivity of partial clearances itself is a mass-balance consequence rather than a trial result [Evidence: mechanistic] [S6, high].

## 14. Non-biological realization
The throughput share of one cleanup mechanism among several: in a store drained by a periodic compaction job, a TTL expiry sweep and a size-triggered eviction, each contributes items per second, the total drain is their sum, and disabling one raises backlog in proportion to the share it carried, not to the total. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
CL = sum_i CL_i over declared pathways, with fm_i = CL_i/CL and sum_i fm_i = 1 when the declaration is complete. Renal partial clearance CL_R = excretion rate / C = fe·CL, and for a filtration-only agent CL_filt = fu·GFR. For an enzymatic pathway, CL_i = Q·fu·CL_int,i/(Q + fu·sum_j CL_int,j) at the organ, reducing to fu·CL_int,i for a low-extraction agent. The effect of losing a pathway on exposure is AUC_ratio = 1/(1 - fm_i), which is the bound used by the validators in fields 17 and 19.

## 16. Parameters and ranges
- noradrenaline total metabolic clearance, the sum over its pathways | CL_NE | 3.1 | L/min | [S1, high]
- normal adult glomerular filtration rate | GFR | about 125 | mL/min | [S6, high]
- fraction of total clearance carried by pathway i | fm_i | CL_i/CL, agent-specific | dimensionless | [S6, high]
- renal partial clearance of a filtered, non-secreted agent | CL_R | fu x GFR | mL/min | [S6, high]
- maximum exposure change from losing pathway i | AUC_ratio_max | 1/(1 - fm_i) | fold | [S6, high]

## 17. Computational realization
A `PartialClearance{agent, pathway, granularity, value, unit, fm, basis}` list whose sum is checked against the declared total clearance. RT04 (type and unit checker) refuses mixing units or adding a partial clearance to a CL/F (A43); RT05 (semantic validator) refuses a partial-clearance set whose values exceed the total or whose fm values sum above 1, and refuses pathways declared at mixed granularity in one sum (A53); RT07 (reasoning engine) recomputes total clearance, half-life and the predicted AUC ratio when one pathway is impaired. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. It supplies the fm that makes any exposure-side explanation quantitative, so that P017 ReassessmentRequired can distinguish an interaction that matters from one that is merely present. [authoring judgment]

## 19. Executable check
`partial_clearances(agent)` returns the set with fm values. It refuses a set that sums above the declared total clearance, refuses fm values summing above 1, refuses a partial clearance with no declared pathway granularity, refuses mixing organ-level and enzyme-level pathways in one additive set, and refuses a renal partial clearance larger than fu times GFR for an agent declared to be filtered only.

## 20. Falsifier
If, for an agent with a well-characterised single dominant pathway, complete inhibition of that pathway produced an exposure change far from 1/(1 - fm) with no other pathway change, additivity of partial clearances would fail as a representation for that agent, and the definition's closing clause would be wrong.

## 21. Competency questions
- What fraction of this agent's clearance goes by each route, and is any route dominant?
- Which organ failure or interaction can materially change this agent's exposure, and by how much at most?
- Is the declared set of pathways complete, that is, do the partial clearances sum to the measured total?

## 22. Axiom bindings
- A43 Unit compatibility: partial clearances are added only in compatible units and only to clearances of the same reference fluid and route basis.
- A45 Reference contextuality: a partial clearance names the method it was estimated by and the population it holds for.
- A53 Scale binding: organ-level, enzyme-level and reaction-level pathways are different scales and must not be summed together.
- A39 Model-error allowance: in-vitro-scaled partial clearances are out of distribution in shock, hepatic failure and augmented renal clearance.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; hepatic circulation and adrenergic transmitter removal (chapter and page to confirm).
- S3: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology (revision to confirm).
- S4: CDISC, SDTM Controlled Terminology, PK Parameters Test Code (PKPARMCD) codelist (version to confirm).
- S5: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (revision to confirm).
- S6: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: the definition says "one elimination pathway", but the quantity is also used for non-eliminating transfers (biliary secretion with enterohepatic recycling, and transporter-mediated uptake that precedes metabolism), where the agent is not yet irreversibly lost; the wording should say "elimination or transfer pathway" or the class should state that recycling is out of scope. Release finding: "pathway" has no declared granularity in the definition, yet additivity only holds within one granularity; this record adds a required `granularity` attribute and a validator refusal rather than redefining the class. Release finding: the relation set has no "quantifies" relation from a parameter to the process it summarises, so BCSOR:103 is about carries the tie to Biotransformation and Excretion, and the mereological tie to total clearance needs BCSOR:001 alongside the is_a parent, stating the same fact twice. The split of noradrenaline's clearance between COMT, MAO and uptake is not given in the cited label, so field 16 reports the total only and does not invent a split. Wanted link: BCSOR:101 BCSO:0619 Extraction ratio, Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
