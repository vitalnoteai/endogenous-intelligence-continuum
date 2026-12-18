---
id: BCSO:0346
label: Compartment invasion
module: M06
parent: BCSO:0081
constraints: A31, A36, A53
predicates: none
links:
  - BCSOR:002 BCSO:0003 | process of: the invading component, such as a carcinoma clone, that leaves its assigned compartment
  - BCSOR:044 BCSO:0345 | follows: invasion follows autonomous proliferation of the component
  - BCSOR:026 BCSO:0741 | spread to distant parts is mediated by transport through lymphatic or blood vessels
  - BCSOR:025 BCSO:0090 | invasion and metastasis contribute to progression of the condition
  - BCSOR:037 BCSO:0127 | has severity: extent of invasion is graded as stage (TNM T, N and M categories)
  - BCSOR:111 BCSO:0296 | inhibited by: containment, such as resection with clear margins, limits further invasion
---
# BCSO:0346 Compartment invasion

## 1. Identity
ID BCSO:0346, label Compartment invasion, module M06 Dysfunction & Pathology, release parent BCSO:0081 Pathological process, tier 2.
Release definition (RC-3.0 draft): "Process in which a component breaches its assigned compartment boundary and establishes itself in other parts of the system, including distant ones."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process with two phases: breach of the boundary (local invasion) and establishment elsewhere (colonization, metastasis). Parent Pathological process fits. The definition does not say "pathological" and would also cover physiological migration (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the component, its assigned compartment and boundary, the breach, and the site where it established itself. Carcinoma crossing the basement membrane, nodal spread and distant metastasis are instances.
- Autonomous proliferation BCSO:0345: growth without breach. Test: carcinoma in situ proliferates but has not crossed the basement membrane.
- Infection BCSO:0758 and Invasive replicator BCSO:0761: entry by a foreign agent. Test: the invader here is the system's own component.
- Transport BCSO:0741 and regulated migration (leukocyte extravasation): movement across a boundary that the system permits and directs. Test: was the crossing licensed by the system's own signals, and does the component return or die on schedule?
- Cascade BCSO:0091: propagation of a failure through coupled parts, not movement of a component.

## 4. Necessary conditions
- A component with a declared assigned compartment and boundary.
- A breach of that boundary not licensed by system signals.
- Establishment (survival and persistence) outside the compartment; transient crossing with no persistence is not invasion.

## 5. Required attributes
- `component_ref`, `home_compartment_ref`, `boundary_ref`, `breach_evidence`, `sites[]` (local, regional, distant), `route` (direct, lymphatic, haematogenous, cavity), `stage` with staging system, `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0081 Pathological process (release parent).
- process of (BCSOR:002) BCSO:0003 Component: the invading clone.
- follows (BCSOR:044) BCSO:0345 Autonomous proliferation.
- mediated by (BCSOR:026) BCSO:0741 Transport: lymphatic and haematogenous dissemination.
- contributes to (BCSOR:025) BCSO:0090 Progression.
- has severity (BCSOR:037) BCSO:0127 Stage: TNM.
- inhibited by (BCSOR:111) BCSO:0296 Containment: resection, lymphadenectomy.

## 7. Domain profile bindings
Not warranted: compartment invasion is domain-neutral; TNM categories and ICD-O behaviour codes (in situ versus malignant) apply only in an oncology profile and are not a clean class-level match.

## 8. Physiological exemplar
Colorectal carcinoma: adenocarcinoma confined within the mucosa is Tis; invasion through the muscularis mucosae into the submucosa is T1; spread to regional nodes is N1 or N2; distant spread, often to the liver through the portal circulation, is M1 [S1, high] [S5, high]. Invasion requires degradation of basement membrane and stroma, altered adhesion and motility, intravasation, survival in the circulation, extravasation and colonization of a receptive site ("seed and soil") [S2, high] [S3, high] [S4, high].

## 9. Failure and pathophysiology
Most disseminated cells fail to colonize; colonization, not dissemination, is the rate-limiting step, and dormant micrometastases can lie undetected for years [S4, high]. The reasoning failure is to equate the size of the primary tumour with spread, or to treat a resected primary with clear margins as cure when micrometastases have already established elsewhere [authoring judgment].

## 10. Observables and measurement
Histology of the boundary (basement membrane breach, lymphovascular invasion), nodal examination, cross-sectional and functional imaging for distant sites; stage is assigned by a declared system (AJCC/UICC TNM 8th edition) [S5, high]. Imaging misses deposits below its detection limit, so M0 means "none detected" [authoring judgment].

## 11. Temporal behaviour
Local invasion can precede detectable metastasis by years, or dissemination can be early with late colonization; recurrence after resection reveals earlier establishment [S4, moderate]. Invasion is effectively irreversible once distant establishment occurs [authoring judgment].

## 12. Clinical reasoning use
Question: has the component left its compartment, and how far? Stage decides whether local treatment can be curative or whether systemic treatment is needed. Ignoring it leads to undertreatment of occult spread or overtreatment of in-situ disease. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Complete resection with clear margins and regional lymphadenectomy is the standard containment of localized colorectal cancer [Evidence: guideline] [S1, high].
- Adjuvant oxaliplatin with fluorouracil and leucovorin improved disease-free survival after resection of stage II and III colon cancer, acting on presumed micrometastases [Evidence: RCT] [S6, high].

## 14. Non-biological realization
Lateral movement by a compromised process across sandbox or network-segment boundaries, establishing persistence on other hosts [authoring judgment]. Mapping kind: structural (boundary breach plus establishment at a new site); TM0.

## 15. Mathematical representation
Compartments C_1 … C_n with a boundary-crossing rate matrix k_ij for the component. Normal: k_ij = 0 for unlicensed crossings. Invasion: k_ij > 0 for some unlicensed i → j and the establishment probability p_j > 0, so the expected number of established sites grows as Σ_j N_i k_ij p_j over time. Metastatic inefficiency means p_j ≪ 1 [S4, moderate] [authoring judgment].

## 16. Parameters and ranges
- T category for invasion into submucosa, colorectum | T1 | T1 | category | [S5, high]
- unlicensed crossing rate | k_ij | above 0 in invasion, 0 normally | per day | [authoring judgment]

## 17. Computational realization
A `CompartmentInvasion` record `{component_ref, home_compartment, sites[], route, stage, staging_system, evidence}` on the case state. RT04 (type and unit checker) refuses a stage without a named staging system and version; RT05 (semantic validator) refuses "no invasion" on absence of evidence when the detection limit is undeclared; RT08 (planner) uses stage to choose local versus systemic plans. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Compartment invasion in its source basis; it affects decisions only through stage, prognosis and the interventions chosen for them.

## 19. Executable check
`check_invasion(i)` refuses an invasion record with no declared home compartment or boundary, refuses one whose only evidence is a large primary, and refuses an M0 assertion without the imaging method and its detection limit.

## 20. Falsifier
If cells counted as invasive were shown to cross only by a licensed route and fail to persist outside the compartment, the process was transport, not invasion.

## 21. Competency questions
- Has the component breached its compartment boundary, and by which route?
- Where has it established itself, and at what stage?
- Could occult establishment exist below the detection limit of the tests used?

## 22. Axiom bindings
- A31 Boundary-condition obligation: "no spread" holds only above the detection limit of the method.
- A36 Reversibility awareness: distant establishment is hard to reverse, which justifies adjuvant treatment thresholds.
- A53 Scale binding: invasion is asserted at tissue scale (basement membrane) and at system scale (distant site).

## 23. Source register
- S1: Kumar V, Abbas AK and Aster JC, 2020, Robbins and Cotran Pathologic Basis of Disease, 10th edition, Elsevier; chapters on neoplasia and the gastrointestinal tract; edition and page to confirm.
- S2: Hanahan D and Weinberg RA, 2011, Hallmarks of cancer: the next generation, Cell 144(5):646 to 674.
- S3: Fidler IJ, 2003, The pathogenesis of cancer metastasis: the 'seed and soil' hypothesis revisited, Nature Reviews Cancer 3(6):453 to 458.
- S4: Valastyan S and Weinberg RA, 2011, Tumor metastasis: molecular insights and evolving paradigms, Cell 147(2):275 to 292.
- S5: Amin MB, Edge SB, Greene FL et al. (eds), 2017, AJCC Cancer Staging Manual, 8th edition, Springer; colon and rectum chapter; page to confirm.
- S6: André T, Boni C, Mounedji-Boudiaf L et al., 2004, Oxaliplatin, fluorouracil, and leucovorin as adjuvant treatment for colon cancer (MOSAIC), New England Journal of Medicine 350(23):2343 to 2351.

## 24. Known gaps and limitations
Release finding: the definition omits "unlicensed" or "pathological", so leukocyte extravasation and other regulated migration meet it literally; it should say the breach is not licensed by system signals. "Component" excludes foreign invaders, which go to Infection BCSO:0758. Wanted relation: "breaches" from a process to a boundary or interface (BCSO:0004, BCSO:0302); none exists, so the boundary lives in attributes. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
