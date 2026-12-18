---
id: BCSO:0773
label: Fibrosis
module: M25
parent: BCSO:0767
constraints: A02, A23, A36, A56
predicates: none
links:
  - BCSOR:105 BCSO:0751 | triggered by: persistent defense activation drives continued matrix deposition
  - BCSOR:019 BCSO:0062 | sustained by persistent injury (viral hepatitis, alcohol, toxic or mechanical stress) acting as a stressor
  - BCSOR:024 BCSO:0026 | causes functional loss: functional components are replaced and the organ stiffens
  - BCSOR:111 BCSO:0762 | inhibits: dense matrix and altered architecture prevent regeneration
  - BCSOR:025 BCSO:0089 | contributes to chronic failure (cirrhosis, idiopathic pulmonary fibrosis, chronic kidney disease)
  - BCSOR:126 BCSO:0524 | counteracted by: antifibrotic mechanisms of action (nintedanib kinase inhibition, pirfenidone) slow progression
  - BCSOR:117 BCSO:0347 | has quality: partial reversibility, since fibrosis can regress when the cause is removed early enough
---
# BCSO:0773 Fibrosis

## 1. Identity
ID BCSO:0773, label Fibrosis, module M25 Defense, Immunity & Repair, parent BCSO:0767 Substitutive repair (RC-3.0 draft addition, Tier 3).
Definition: "Excessive, progressive substitutive repair that replaces functional components and stiffens the system, usually sustained by persistent injury or defense activation."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A pathological process, a subclass of substitutive repair. Parent BCSO:0767 fits for the mechanism; the class is also a progression (BCSO:0090) and the release gives it only one parent (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: liver fibrosis progressing to cirrhosis in chronic hepatitis B or C, alcohol-related or metabolic liver disease; idiopathic pulmonary fibrosis; interstitial myocardial fibrosis in hypertensive heart disease; renal interstitial fibrosis in chronic kidney disease; systemic sclerosis.
- Substitutive repair BCSO:0767 (parent): bounded scar replacing lost tissue; fibrosis is excessive and progressive. Test: does matrix deposition continue beyond the original defect?
- Remodeling BCSO:0764: architectural reorganization under load, which may or may not include fibrosis.
- Chronic defense activation BCSO:0751: the usual driver.
- Degeneration BCSO:0348: loss from damage outpacing maintenance, without matrix substitution.

## 4. Necessary conditions
- Matrix deposition replacing functional components.
- Excess: deposition beyond what restores continuity.
- Progression or persistence over time, usually with a persistent driver.
- Increased stiffness or loss of compliance of the affected structure.

## 5. Required attributes
- `organ`, `stage` (e.g. METAVIR F0 to F4 for liver), `driver_ref[]`, `stiffness_measure` with unit, `functional_measure`, `trajectory` (progressing, stable, regressing) over time (A02), `reversibility_assessment`.

## 6. Connections
- is_a BCSO:0767 Substitutive repair (release parent).
- triggered by (BCSOR:105) BCSO:0751 Chronic defense activation.
- perturbed by (BCSOR:019) BCSO:0062 Stressor: the persistent injury.
- causes (BCSOR:024) BCSO:0026 Functional loss: the causal model is replacement of parenchyma plus loss of compliance.
- inhibits (BCSOR:111) BCSO:0762 Regeneration.
- contributes to (BCSOR:025) BCSO:0089 Chronic failure.
- counteracted by (BCSOR:126) BCSO:0524 Mechanism of action: antifibrotics.
- has quality (BCSOR:117) BCSO:0347 Damage reversibility: partial.

## 7. Domain profile bindings
Clinical profiles stage liver fibrosis by METAVIR (F0 to F4) or Ishak scores on biopsy, and by liver stiffness on transient elastography in kPa [S1, high] [S2, moderate]. ICD-10 K74 codes hepatic fibrosis and cirrhosis.

## 8. Physiological exemplar
In chronic liver injury, activated hepatic stellate cells deposit collagen; progressive fibrosis distorts the lobule and becomes cirrhosis, raising portal resistance [S3, high]. Portal hypertension causes oesophageal varices whose rupture produces massive upper gastrointestinal haemorrhage, joining the haemorrhage and shock exemplar [S3, high]. Transient elastography values above about 12.5 kPa suggested cirrhosis in chronic hepatitis C in the original validation study [S2, moderate].

## 9. Failure and pathophysiology
Fibrosis is a failure of repair termination: continued injury and defense activation keep fibroblasts active, matrix accumulates, and stiffness itself activates more fibroblasts (a mechanical positive feedback) [S4, high] [S5, high]. Consequences: loss of function (liver synthetic failure, restrictive lung disease, diastolic dysfunction), portal hypertension, arrhythmia substrate, and in liver a cancer risk [S3, high]. Reasoning failure: assuming fibrosis is irreversible in every case, or reversible in every case (A56). [authoring judgment]

## 10. Observables and measurement
Biopsy with staging scores (METAVIR, Ishak), elastography (kPa), serum scores (FIB-4, ELF), high-resolution CT pattern in lung, forced vital capacity decline in mL per year, and cardiac magnetic resonance T1 mapping and extracellular volume for myocardium [S1, high] [S6, high] [S7, high].

## 11. Temporal behaviour
Progresses over years to decades (liver fibrosis stages typically advance over many years in chronic hepatitis C); idiopathic pulmonary fibrosis loses forced vital capacity at about 150 to 250 mL per year untreated in trial placebo arms [S6, moderate] [S7, moderate]. Regression after removal of the driver takes years: cirrhosis regressed in most of a cohort treated with tenofovir for chronic hepatitis B over 5 years [S8, moderate].

## 12. Clinical reasoning use
Questions: is the organ stiffening and losing function, what drives it, and can the driver be removed? Staging fixes prognosis, surveillance obligations (varices, hepatocellular carcinoma) and the urgency of removing the cause [S3, high]. Ignoring it leaves a treatable driver active until the change is no longer reversible. [authoring judgment]

## 13. Intervention and pharmacological evidence
Removing the driver is the most effective antifibrotic: antiviral suppression of hepatitis B led to regression of fibrosis and cirrhosis in many treated patients [Evidence: observational] [S8, moderate]. Nintedanib and pirfenidone reduced the annual decline in forced vital capacity in idiopathic pulmonary fibrosis but do not reverse fibrosis [Evidence: RCT] [S6, high] [S7, high]. Non-selective beta-blockers reduce first variceal bleeding in cirrhosis with large varices, acting on portal pressure, not on fibrosis [Evidence: guideline] [S3, moderate].

## 14. Non-biological realization
Accretion of patches, workarounds and technical debt that make a codebase rigid: each fix restores operation but adds coupling, change becomes slower and riskier, and capability falls, sustained by a persistent source of incidents. Mapping kind: heuristic; TM0. The translation keeps excess, persistence, stiffening and driver dependence; it lacks a clean analogue of the mechanical feedback loop. [authoring judgment]

## 15. Mathematical representation
Matrix content M(t): dM/dt = k_dep · A(t) − k_deg · M, with activation A(t) = A_0 + α·I(t) + β·M (driver I and stiffness feedback β). Functional fraction F = 1 − M/M_max. With β·k_dep > k_deg the system has a self-sustaining high-M state that persists after I falls (hysteresis), which is the formal content of irreversibility beyond a threshold. Stiffness E rises with M. [authoring judgment]

## 16. Parameters and ranges
- liver stiffness suggesting cirrhosis in chronic hepatitis C (original validation) | LSM_F4_HCV | about 12.5 | kPa | [S2, moderate]
- liver fibrosis stage range (METAVIR) | F_METAVIR | 0 to 4 | stage | [S1, high]
- annual decline in forced vital capacity in untreated idiopathic pulmonary fibrosis (trial placebo arms) | dFVC_IPF | about 150 to 250 | mL per year | [S6, moderate]

## 17. Computational realization
A `Fibrosis` process record `{organ, stage, drivers[], stiffness, function, trajectory, reversibility}`. RT11 (monitor) tracks stage and stiffness trajectory and opens surveillance obligations at advanced stages; RT07 (reasoning engine) searches for an active driver whenever progression is recorded; RT05 (semantic validator) refuses an irreversibility claim without stage and driver status, and refuses a stable or regressing trajectory from a single measurement. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Fibrosis; it reaches P009 Recovered and P010 ApparentRecovery through the residual deficit of its parent class.

## 19. Executable check
`validate_fibrosis(x)` refuses an instance without a stage or stiffness measure, refuses one with no declared driver or "driver unknown" marker, and refuses mixing staging systems (METAVIR versus Ishak) without conversion.

## 20. Falsifier
If fibrosis routinely progressed after complete removal of its driver in early stages, the dependence on persistent injury in the definition would be wrong; if it never regressed after driver removal, the partial reversibility quality would be wrong.

## 21. Competency questions
- Is fibrosis progressing, and what drives it?
- At what stage is it, and which surveillance obligations follow?
- Is regression still possible if the driver is removed?

## 22. Axiom bindings
- A02 State-time binding: stage and trajectory are time indexed.
- A23 Recovery burden test: normal enzymes with progressing fibrosis are not recovery.
- A36 Reversibility awareness: reversibility is assessed, not assumed.
- A56 Regime awareness: advanced fibrosis can become self-sustaining.

## 23. Source register
- S1: Bedossa P and Poynard T, 1996, An algorithm for the grading of activity in chronic hepatitis C (METAVIR Cooperative Study Group), Hepatology 24(2):289 to 293.
- S2: Castera L et al., 2005, Prospective comparison of transient elastography, Fibrotest, APRI, and liver biopsy for the assessment of fibrosis in chronic hepatitis C, Gastroenterology 128(2):343 to 350.
- S3: Kumar V, Abbas AK and Aster JC, 2020, Robbins and Cotran Pathologic Basis of Disease, 10th edition, Elsevier; liver chapter; edition and page to confirm.
- S4: Wynn TA and Ramalingam TR, 2012, Mechanisms of fibrosis: therapeutic translation for fibrotic disease, Nature Medicine 18(7):1028 to 1040.
- S5: Henderson NC, Rieder F and Wynn TA, 2020, Fibrosis: from mechanisms to medicines, Nature 587(7835):555 to 566.
- S6: Richeldi L et al., 2014, Efficacy and safety of nintedanib in idiopathic pulmonary fibrosis (INPULSIS), New England Journal of Medicine 370(22):2071 to 2082.
- S7: King TE et al., 2014, A phase 3 trial of pirfenidone in patients with idiopathic pulmonary fibrosis (ASCEND), New England Journal of Medicine 370(22):2083 to 2092.
- S8: Marcellin P et al., 2013, Regression of cirrhosis during treatment with tenofovir disoproxil fumarate for chronic hepatitis B: a 5-year open-label follow-up study, Lancet 381(9865):468 to 475.

## 24. Known gaps and limitations
Release finding: idiopathic pulmonary fibrosis and systemic sclerosis are fibrosis without a clear preceding loss of components to replace, which strains "substitutive repair" as the parent; the definition's "usually sustained by" covers them but the parent assumes a defect. The class is also a progression, and the release allows one parent. Stiffness has no quality class, so it is carried as an attribute. The FVC decline range is from memory of trial placebo arms and graded moderate. Wished relation: "sustained by" (a pathological process to its maintaining factor BCSO:0086), which triggered by and perturbed by only approximate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
