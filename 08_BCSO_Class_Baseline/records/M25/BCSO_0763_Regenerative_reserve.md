---
id: BCSO:0763
label: Regenerative reserve
module: M25
parent: BCSO:0050
constraints: A06, A08, A22, A53
predicates: none
links:
  - BCSOR:113 BCSO:0762 | defined against: the reserve is measured against the regeneration demand placed on it
  - BCSOR:023 BCSO:0724 | depleted by: ageing reduces the pool and its proliferative capacity
  - BCSOR:111 BCSO:0767 | inhibits: an adequate reserve keeps repair from defaulting to substitution
  - BCSOR:026 BCSO:0728 | mediated by: the reserve is realized through differentiation into replacement components
  - BCSOR:018 BCSO:0046 | constrained by: mobilizing the reserve requires substrate and energy
  - BCSOR:117 BCSO:0051 | quality of: regenerative reserve is one of the capacities recovery reserve comprises
---
# BCSO:0763 Regenerative reserve

## 1. Identity
ID BCSO:0763, label Regenerative reserve, module M25 Defense, Immunity & Repair, parent BCSO:0050 Reserve capacity (RC-3.0 draft addition, Tier 2).
Definition: "Reserve of undifferentiated or multipotent components able to generate replacements for lost components."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
Ambiguous in the release: BCSO:0050 Reserve capacity is a quality ("accessible capability beyond current demand"), while this definition names a population of components, which is an entity aggregate. The record treats the class as the capacity borne by that population and records the tension (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: haematopoietic stem and progenitor cells in marrow, epidermal and intestinal crypt stem cells, satellite cells in skeletal muscle, hepatic progenitor cells, and the proliferative capacity of surviving differentiated cells where that is the replacement route [S1, high] [S2, high].
- Reserve capacity BCSO:0050 (parent): the genus; this is the reserve specifically for generating replacement components.
- Recovery reserve BCSO:0051: the reserve drawn on by recovery generally; regenerative reserve is one of its constituents, which the quality of link records.
- Regeneration BCSO:0762: the process that draws on it. The reserve can be adequate while regeneration fails for other reasons.
- Network reserve BCSO:0283: redundancy and alternative routes in a network; not a source of replacement components.
- Regenerative reserve is not the same as current regenerative activity: a quiescent pool is a reserve precisely because it is not being used.

## 4. Necessary conditions
- A population of undifferentiated or multipotent components.
- Accessibility within the relevant time horizon, which is what makes it reserve rather than mere presence (A06).
- Capacity to generate replacements of the needed type; a pool that cannot produce the lost lineage is not reserve for that demand.

## 5. Required attributes
- `pool_identity`, `lineage_potential`, `size` with unit, `proliferative_capacity`, `accessibility` and mobilization route, `demand_class` it is reserve against (A06), `horizon` (A22), `scale` (A53).

## 6. Connections
- is_a BCSO:0050 Reserve capacity (parent).
- defined against (BCSOR:113) BCSO:0762 Regeneration: the reserve is measured against the regeneration demand it must meet, which is A06 made structural.
- depleted by (BCSOR:023) BCSO:0724 Ageing: read as depletes with the reverse reading stated here in prose; stem cell number and function fall with age, and the relation is one-way in the release (field 24).
- inhibits (BCSOR:111) BCSO:0767 Substitutive repair: an adequate reserve keeps the repair mode from defaulting to scar.
- mediated by (BCSOR:026) BCSO:0728 Differentiation: the reserve becomes replacement components through differentiation.
- constrained by (BCSOR:018) BCSO:0046 Resource: mobilization and proliferation need substrate, energy and a niche.
- quality of (BCSOR:117) BCSO:0051 Recovery reserve: read as the regenerative capacity being one of the qualities recovery reserve comprises.

## 7. Domain profile bindings
Clinical profiles bind the haematopoietic case: CD34-positive cell dose is a standard transplant measure with a recognized minimum, and marrow cellularity is reported histologically [S3, high]. Other pools have no clinical measure, so the binding is partial.

## 8. Physiological exemplar
Haematopoietic reserve is the measurable instance and the one that touches the haemorrhage case: after major blood loss the marrow must regenerate red cell mass over weeks, and a patient whose marrow is suppressed by chemotherapy, infiltrated by malignancy or exhausted by chronic disease cannot do so, which converts a survivable bleed into prolonged transfusion dependence [S1, high]. In transplantation the reserve is dosed explicitly: a CD34-positive cell dose of at least about 2 x 10^6 per kg recipient weight is the usual minimum for reliable engraftment, with 4 to 5 x 10^6 per kg preferred [S3, high]. Muscle satellite cells give the non-haematopoietic instance: repeated injury depletes them and repair shifts to fibrosis [S2, high].

## 9. Failure and pathophysiology
Depletion (ageing, repeated injury, chemotherapy, radiation), functional exhaustion with replicative senescence, niche failure, and clonal distortion (clonal haematopoiesis, myelodysplasia) [S4, moderate] [S2, high]. The consequence is a shift in repair mode toward substitution and a loss of capacity to survive a second hit, which is reserve logic rather than function logic: the first injury is survived with the reserve spent, and nothing in current function shows it (A08) [authoring judgment].

## 10. Observables and measurement
CD34-positive cell count (cells per microlitre in blood, or 10^6 per kg as a graft dose), marrow cellularity (percent, age-adjusted), reticulocyte production index as a functional read-out of marrow reserve, and colony-forming assays in research [S1, high] [S3, high]. Most pools are not measurable clinically, so reserve is usually inferred from age, prior injury and treatment history rather than observed, which must be declared (A03, A12) [authoring judgment].

## 11. Temporal behaviour
Mobilization over days (granulocyte colony-stimulating factor mobilizes CD34-positive cells over about 4 to 5 days), regeneration over weeks, and depletion over a lifetime [S3, high] [S4, moderate]. The horizon matters: a pool that could regenerate the tissue over years is not reserve against a demand that must be met in weeks (A06, A22).

## 12. Clinical reasoning use
Question: can this system still generate replacements, how many, and in what time? It separates "recovered from this injury" from "able to recover from the next one", which is the standing distinction in the frailty and ageing literature, and in oncology it governs whether a further cycle of myelosuppressive therapy is deliverable [S4, moderate] [S5, moderate].

## 13. Intervention and pharmacological evidence
Granulocyte colony-stimulating factor mobilizes haematopoietic progenitors into blood for collection and shortens post-chemotherapy neutropenia [Evidence: guideline] [S5, high]. Plerixafor, a CXCR4 antagonist, mobilizes additional CD34-positive cells in poor mobilizers by releasing them from the marrow niche [Evidence: RCT] [S6, high]. Haematopoietic stem cell transplantation replaces the reserve outright when it is destroyed or defective [Evidence: guideline] [S3, high]. No agent restores satellite cell or neuronal reserve in humans [Evidence: expert consensus] [S2, moderate].

## 14. Non-biological realization
Spare generic capacity that can be specialized on demand: a pool of hot spare nodes that can be imaged into any role, or unallocated disks in an array that a rebuild can consume [authoring judgment]. Mapping kind: functional; TM0. The counterpart carries accessibility, horizon and the fact that spending the pool to survive one failure leaves nothing for the next; it does not carry replicative senescence, since a spare node does not lose capability by being used once.

## 15. Mathematical representation
Reserve R against a replacement demand D over horizon T: adequacy is R·k·T >= D, where k is the per-unit generation rate, so reserve is a three-way relation between pool size, rate and horizon rather than a pool size alone. Depletion over episodes: R_{n+1} = R_n − d·D_n + s·R_n·(1 − R_n/R_max), self-renewal partially replacing what each episode spends; when d·D exceeds the self-renewal term the pool declines monotonically across episodes, which is the formal shape of reserve exhaustion with age and repeated injury.

## 16. Parameters and ranges
- minimum CD34-positive cell dose for reliable engraftment | D_CD34_min | at least about 2 x 10^6 | cells per kg recipient weight | [S3, high]
- preferred CD34-positive cell dose | D_CD34_pref | about 4 to 5 x 10^6 | cells per kg recipient weight | [S3, moderate]
- duration of granulocyte colony-stimulating factor mobilization before collection | t_mobilize | about 4 to 5 | days | [S3, high]
- per-unit replacement generation rate used in the adequacy relation | k_regen | tissue-specific | components per unit per day | [authoring judgment]

## 17. Computational realization
A `RegenerativeReserve` record `{pool, lineage_potential, size, unit, accessibility, demand_class, horizon, scale}`. RT05 refuses a reserve assertion with no demand class and horizon (A06), and refuses to infer adequate reserve from normal current function (A08); RT11 carries the reserve state forward across episodes so that the cost of surviving the last one is visible before the next; RT08 checks deliverability of a further myelosuppressive cycle against the recorded reserve; RT06 keeps the inference basis when reserve is estimated from history rather than measured. [authoring judgment]

## 18. Predicate roles
No predicate names Regenerative reserve in its source basis. It is directly read by P005 ReserveAdequate for any profile that declares structural replacement as a recovery requirement, and its depletion is one of the standard ways P009 Recovered is false while function is normal [authoring judgment].

## 19. Executable check
`validate_regenerative_reserve(r)` refuses an instance with no declared demand class or horizon, refuses one whose lineage potential does not cover the lost component type, refuses an adequacy claim inferred from current function alone, and refuses to treat an actively proliferating population as reserve without stating what remains uncommitted.

## 20. Falsifier
If a system with a documented depleted pool regenerated the lost component type fully within the declared horizon, the pool was not the limiting reserve for that demand, and either the measure or the demand class was wrong. In the haematopoietic case the standing positive evidence is the dose-response between CD34 cell dose and engraftment speed [S3, high].

## 21. Competency questions
- Can this system still generate replacements of this type, and in what time?
- What did the last episode cost the pool?
- Would repair default to substitution if this injury recurred?

## 22. Axiom bindings
- A06 Reserve contextuality: reserve is declared against a demand class, accessibility and horizon.
- A08 Health beyond output: normal function with a spent reserve is not health.
- A22 Recovery persistence: the horizon over which replacements must appear is declared.
- A53 Scale binding: a cell-population reserve claim is not an organ-level claim.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; haematopoiesis chapter; edition and page to confirm.
- S2: Blau HM, Cosgrove BD and Ho ATV, 2015, The central role of muscle stem cells in regenerative failure with aging, Nature Medicine 21(8):854 to 862.
- S3: Duong HK et al., 2014, Peripheral blood progenitor cell mobilization for autologous and allogeneic hematopoietic cell transplantation: guidelines from the American Society for Blood and Marrow Transplantation, Biology of Blood and Marrow Transplantation 20(9):1262 to 1273.
- S4: Lopez-Otin C, Blasco MA, Partridge L, Serrano M and Kroemer G, 2013, The hallmarks of aging, Cell 153(6):1194 to 1217; stem cell exhaustion section.
- S5: Smith TJ et al., 2015, Recommendations for the use of WBC growth factors: American Society of Clinical Oncology clinical practice guideline update, Journal of Clinical Oncology 33(28):3199 to 3212.
- S6: DiPersio JF et al., 2009, Phase III prospective randomized double-blind placebo-controlled trial of plerixafor plus G-CSF compared with placebo plus G-CSF for autologous stem-cell mobilization and transplantation for patients with non-Hodgkin's lymphoma, Journal of Clinical Oncology 27(28):4767 to 4773.

## 24. Known gaps and limitations
Release finding: the definition names a population of components ("reserve of undifferentiated or multipotent components") while the parent Reserve capacity BCSO:0050 is a quality, an accessible capability; an instance is therefore either an entity aggregate or a quality depending on which text is read, and the record has to treat it as a capacity borne by a population. BCSOR:023 depletes is one-way, so "ageing depletes the reserve" has to be written from the reserve to ageing with the reading given in prose, and a reader of the front matter alone sees the arrow backwards. The clinically important property is not pool size but the three-way adequacy relation of size, rate and horizon, and no attribute or relation in the release carries a rate, so field 15 holds it. Wanted link (Tier 3): defined against BCSO:0772 Detector repertoire has an analogous reserve reading for immune regeneration after depletion, which neither class can currently express.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
