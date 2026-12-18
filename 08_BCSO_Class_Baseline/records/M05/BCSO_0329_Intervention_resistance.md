---
id: BCSO:0329
label: Intervention resistance
module: M05
parent: BCSO:0081
predicates: none
constraints: A20, A29, A58
links:
  - BCSOR:111 BCSO:0133 | inhibits: resistance reduces the effect of the intervention it is resistance to
  - BCSOR:103 BCSO:0777 | is about: resistance is a property of a target population, not of one molecule
  - BCSOR:024 BCSO:0150 | causes: resistance is one mechanism of nonresponse to adequate exposure
  - BCSOR:019 BCSO:0579 | perturbed by: exposure to the intervention is the selection pressure
  - BCSOR:064 BCSO:0294 | maps to: in adversarial settings resistance is the biological case of strategic adaptation
  - BCSOR:030 BCSO:0328 | evidence against: persistence after washout counts against desensitization as the explanation
  - BCSOR:039 BCSO:0139 | targets: resistance is defined relative to a declared intervention target
---
# BCSO:0329 Intervention resistance

## 1. Identity
ID BCSO:0329, label Intervention resistance, module M05 Stress, Adaptation & Compensation, parent BCSO:0081 Pathological process.
Definition: "A heritable or persistent change in a target population that reduces intervention effect, arising through selection or acquired mechanisms."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
A process in the release (selection or acquisition over time) whose product is a persistent disposition of the population. Parent Pathological process BCSO:0081 fits the clinical cases (antimicrobial resistance, cancer drug resistance) but reads oddly for herbicide resistance, where the process is pathological only from the intervener's point of view. [authoring judgment]

## 3. Scope and distinctions
An instance names the target population, the intervention, the resistance mechanism, and the measured loss of effect, with evidence that the change is heritable or persists after the intervention is withdrawn. Methicillin-resistant Staphylococcus aureus carrying mecA, and tumour clones selected under targeted therapy, are instances [S1, high] [S2, high].
- Desensitization BCSO:0328: rapid and reversible loss of responsiveness in the same system; resistance persists after washout. The reversibility test separates them and is the main clinical discriminator.
- Tolerance BCSO:0076: reduced response needing more intensity, established mechanistically; in microbiology "tolerance" has a narrower meaning (survival of a bactericidal agent without a rise in MIC), which a profile must disambiguate [S3, high].
- Strategic adaptation BCSO:0294: an adversary adapting in response to the system; resistance is its biological case, and A58 requires it to be modelled separately from random disturbance.
- Intervention fidelity BCSO:0405 (Tier 1, M09) and Implementation failure BCSO:0437 (Tier 1, M10): the intervention not delivered as intended, which must be excluded before resistance is asserted.
- Vasopressor-refractory shock is included only where the mechanism is a persistent change in the target, and is discussed in field 9 as a case that often fails that test.

## 4. Necessary conditions
- Adequate exposure delivered (otherwise this is implementation failure, A17, A20).
- A measurable reduction of effect against a declared comparator population or baseline.
- Heritability or persistence: the change survives withdrawal of the intervention, or is transmitted to progeny.

## 5. Required attributes
- `population_ref`, `intervention_ref`, `effect_measure` before and after with the comparator, `mechanism` (target alteration, efflux, enzymatic inactivation, bypass pathway, clonal selection), `heritability_evidence` or `persistence_evidence`, `exposure_adequacy`, `time` (A02).

## 6. Connections
- is_a BCSO:0081 Pathological process (parent).
- inhibits (BCSOR:111) BCSO:0133 Intervention: the effect of the intervention is reduced.
- is about (BCSOR:103) BCSO:0777 Population: the bearer is a population of organisms or cells, which is why selection applies.
- causes (BCSOR:024) BCSO:0150 Nonresponse: asserted with a declared selection model (A14).
- perturbed by (BCSOR:019) BCSO:0579 Exposure: exposure is both trigger and selection pressure.
- maps to (BCSOR:064) BCSO:0294 Strategic adaptation: the adaptive-adversary reading required by A58.
- evidence against (BCSOR:030) BCSO:0328 Desensitization: persistence after washout excludes desensitization as the explanation.
- targets (BCSOR:039) BCSO:0139 Intervention target: resistance is always resistance to something, at a named target.
- Incoming: Nonresponse BCSO:0150 and Reassessment BCSO:0456 follow from it.

## 7. Domain profile bindings
Antimicrobial susceptibility is coded: LOINC has susceptibility observations and EUCAST or CLSI breakpoints define susceptible, intermediate and resistant categories per organism and agent, so a microbiology profile binds here cleanly [S4, high]. Oncology and vector-control profiles have no comparable single code set [authoring judgment].

## 8. Physiological exemplar
Antimicrobial resistance: MRSA expresses PBP2a from mecA, a target with low affinity for beta-lactams, so the intervention's binding step fails at achievable concentrations; the trait is heritable and persists indefinitely without exposure [S1, high]. The mechanism families are target alteration, enzymatic inactivation (beta-lactamases), reduced permeability and efflux [S5, high]. Oncology: resistance to targeted therapy arises by selection of pre-existing subclones and by acquired mutations such as EGFR T790M under first-generation tyrosine kinase inhibitors [S2, high].

## 9. Failure and pathophysiology
Vasopressor-refractory (catecholamine-resistant) shock is the exemplar's hard case and usually does not meet this class's test. Refractory shock is commonly defined as persistent hypotension requiring high-dose vasopressors, for example noradrenaline above about 0.5 micrograms per kg per minute, to hold MAP at target, with high mortality [S6, moderate] [S7, moderate]. Its mechanisms are vasoplegia from nitric oxide and prostacyclin excess, ATP-sensitive potassium channel activation, adrenoceptor desensitization, acidaemia, and relative vasopressin and cortisol deficiency: these are reversible states of one patient, not heritable changes in a population, so the honest classification is desensitization BCSO:0328 plus vasoplegia, with "resistance" used loosely [S8, moderate] [S9, moderate]. Recording it under this class without that distinction would license the wrong inference, that nothing can restore responsiveness. The reasoning failures to avoid: calling nonresponse resistance before checking exposure adequacy and the diagnosis (A20); and assuming resistance is irreversible when the evidence is a single susceptibility result.

## 10. Observables and measurement
Microbiology: minimum inhibitory concentration in mg/L against breakpoints, resistance gene detection by PCR or sequencing, with susceptibility categories defined per organism-agent pair [S4, high]. Oncology: progression on therapy with re-biopsy or circulating tumour DNA showing a resistance mutation [S2, high]. Critical care: vasopressor dose in micrograms per kg per minute required to hold MAP at target, which measures the loss of effect but not its persistence [S6, moderate].

## 11. Temporal behaviour
Selection acts over generations: hours to days for bacteria under exposure, months for tumour clones, seasons for herbicide resistance; the change then persists without exposure, though fitness costs can cause slow reversion in the population [S5, high] [S2, high].

## 12. Clinical reasoning use
Question: did the intervention fail because it was not delivered, because the target has changed persistently, or because responsiveness fell reversibly? Each answer points to a different action: fix delivery, change agent or target, or treat the reversible contributors. The error from ignoring the distinction is abandoning an agent that would work once acidaemia and vasopressin deficiency are corrected [S8, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
Antimicrobial stewardship reduces the exposure that selects resistance, and is recommended as a core practice [Evidence: guideline] [S10, high]. In refractory shock, rather than escalating one agonist, guidelines suggest adding vasopressin at moderate noradrenaline dose, and corticosteroids for ongoing requirement, both acting outside the desensitized adrenoceptor pathway [Evidence: guideline] [S11, high]; APROCCHSS showed lower 90-day mortality with hydrocortisone plus fludrocortisone in septic shock [Evidence: RCT] [S12, high]. Angiotensin II raises MAP in high-output vasodilatory shock (ATHOS-3), again by a different receptor, without a demonstrated mortality benefit [Evidence: RCT] [S13, high].

## 14. Non-biological realization
Evolving evasion of spam and abuse filters, and reward hacking selected by an optimization process: both are heritable-in-the-population changes under the selection pressure of the intervention. Mapping kind: mechanism-level (selection dynamics are shared); TM0 until validated in the target domain (A29). [authoring judgment]

## 15. Mathematical representation
Selection: with susceptible fraction s and resistant fraction r = 1 − s, and growth rates mu_s(E) and mu_r(E) under exposure E, dr/dt = r (1 − r) (mu_r(E) − mu_s(E)); resistance rises whenever exposure makes the resistant growth advantage positive, and falls slowly when a fitness cost makes it negative at E = 0 [S5, high]. Effect loss on the response function of BCSO:0314 appears as a right shift of EC50 (or a rise of MIC) rather than a fall in E_max for target-alteration mechanisms: E(C) = E_max C^n / (EC50_R^n + C^n), with EC50_R >> EC50_S [authoring judgment]. The separating test against desensitization is the washout operator: resistance has EC50_R(t) roughly constant after exposure stops, whereas desensitization has phi(t) returning towards one with time constant tau_r.

## 16. Parameters and ranges
- noradrenaline dose commonly used to define refractory shock | D_refractory | above about 0.5 | microgram per kg per min | [S6, moderate]
- MAP target held against vasopressor requirement | MAP_target | 65 | mmHg | [S11, high]
- MIC fold-change marking acquired resistance | MIC ratio | above breakpoint, commonly 4-fold or more rise | dimensionless | [S4, moderate]
- resistant fraction at which population effect is lost | r* | profile defined, commonly above 0.5 | dimensionless | [authoring judgment]
- washout interval over which persistence is tested | T_washout | several multiples of the resensitization time constant | h | [authoring judgment]

## 17. Computational realization
A `Resistance` assertion: population, intervention, effect measure with comparator, mechanism, and persistence evidence. RT05 computes effect loss against the declared comparator; RT07 requires exposure adequacy and an excluded implementation failure before resistance may be asserted (A17, A20); RT08 must not recommend dose escalation on a resistance assertion whose mechanism is target alteration, since the curve is shifted beyond achievable concentrations (P018 MechanismMatched); RT11 keeps desensitization in the differential until washout evidence exists (A11, A12). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It is a principal trigger of P017 ReassessmentRequired, and interacts with P007 ActionAdmissible, since continuing an ineffective agent has cost without benefit. [authoring judgment]

## 19. Executable check
`intervention_resistance(population, intervention, evidence)` returns TRUE, FALSE or UNKNOWN. It refuses TRUE when exposure adequacy is not documented, refuses TRUE when the loss of effect reverses after washout (classifying it as desensitization instead), and returns UNKNOWN rather than TRUE for a single-patient refractory state with no heritability or persistence evidence, which is where vasopressor-refractory shock usually lands.

## 20. Falsifier
If a population declared resistant regained full susceptibility within one exposure-free interval shorter than a generation time, the change was not heritable and the classification is wrong. If an intervention's effect were restored simply by correcting a reversible contributor (pH, vasopressin, cortisol) with no change in the target population, the case was never resistance.

## 21. Competency questions
- Was the intervention delivered adequately before its failure was called resistance?
- Is the loss of effect heritable or persistent, or does it reverse after washout?
- Does the mechanism shift the curve beyond achievable exposure, so escalation cannot work?

## 22. Axiom bindings
- A20 Nonresponse reassessment: adequate exposure followed by nonresponse creates a reassessment obligation, which is where a resistance hypothesis is first raised.
- A29 Target-domain validation: a resistance mechanism translated to a non-biological domain must be validated there before high-consequence reliance.
- A58 Adversarial distinction: a population that adapts in response to the intervention must be modelled as an adaptive adversary, not as random variation.

## 23. Source register
- S1: Peacock SJ and Paterson GK, 2015, Mechanisms of methicillin resistance in Staphylococcus aureus, Annual Review of Biochemistry 84:577 to 601, doi:10.1146/annurev-biochem-060614-034516.
- S2: Vasan N, Baselga J and Hyman DM, 2019, A view on drug resistance in cancer, Nature 575(7782):299 to 309, doi:10.1038/s41586-019-1730-1.
- S3: Brauner A, Fridman O, Gefen O and Balaban NQ, 2016, Distinguishing between resistance, tolerance and persistence to antibiotic treatment, Nature Reviews Microbiology 14(5):320 to 330, doi:10.1038/nrmicro.2016.34.
- S4: European Committee on Antimicrobial Susceptibility Testing (EUCAST), Breakpoint tables for interpretation of MICs and zone diameters, current version; eucast.org; version and year to confirm.
- S5: Blair JMA, Webber MA, Baylay AJ, Ogbolu DO and Piddock LJV, 2015, Molecular mechanisms of antibiotic resistance, Nature Reviews Microbiology 13(1):42 to 51, doi:10.1038/nrmicro3380.
- S6: Jentzer JC, Vallabhajosyula S, Khanna AK, Chawla LS, Busse LW and Kashani KB, 2018, Management of refractory vasodilatory shock, Chest 154(2):416 to 426, doi:10.1016/j.chest.2017.12.021.
- S7: Brand DA, Patrick PA, Berger JT et al., 2017, Intensity of vasopressor therapy for septic shock and the risk of in-hospital death, Journal of Pain and Symptom Management 53(5):938 to 943, doi:10.1016/j.jpainsymman.2016.12.333.
- S8: Levy B, Fritz C, Tahon E, Jacquot A, Auchet T and Kimmoun A, 2018, Vasoplegia treatments: the past, the present, and the future, Critical Care 22(1):52, doi:10.1186/s13054-018-1967-3.
- S9: Lambden S, Creagh-Brown BC, Hunt J, Summers C and Forni LG, 2018, Definitions and pathophysiology of vasoplegic shock, Critical Care 22(1):174, doi:10.1186/s13054-018-2102-1.
- S10: World Health Organization, 2015, Global Action Plan on Antimicrobial Resistance, WHO, Geneva, ISBN 978-92-4-150976-3.
- S11: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.
- S12: Annane D et al., 2018, Hydrocortisone plus fludrocortisone for adults with septic shock (APROCCHSS), New England Journal of Medicine 378(9):809 to 818, doi:10.1056/NEJMoa1705716.
- S13: Khanna A et al., 2017, Angiotensin II for the treatment of vasodilatory shock (ATHOS-3), New England Journal of Medicine 377(5):419 to 430, doi:10.1056/NEJMoa1704154.

## 24. Known gaps and limitations
Release finding: the definition requires a "heritable or persistent change in a target population", which excludes the clinical usage "catecholamine-resistant shock", where the change is in one patient and is largely reversible; the record therefore refuses that case and routes it to Desensitization BCSO:0328 plus vasoplegia, and the release should either narrow the label (for example "Population intervention resistance") or add a separate class for refractory states of an individual. Second finding: the parent Pathological process does not fit non-clinical cases such as herbicide resistance, where the process is adaptive for the organism. Relation wished for: "selected by / selects for", which the exposure link (BCSOR:019 perturbed by) expresses only weakly.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
