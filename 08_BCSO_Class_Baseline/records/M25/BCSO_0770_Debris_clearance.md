---
id: BCSO:0770
label: Debris clearance
module: M25
parent: BCSO:0748
constraints: A02, A22, A47
predicates: none
links:
  - BCSOR:105 BCSO:0753 | triggered by: find-me and damage-associated signals from dying and dead components recruit phagocytes
  - BCSOR:105 BCSO:0759 | triggered by: the inflammatory response delivers the phagocytes that clear the site
  - BCSOR:020 BCSO:0359 | clearance responds to unregulated component destruction, which leaves necrotic debris
  - BCSOR:044 BCSO:0747 | precedes: repair proceeds once debris is removed
  - BCSOR:111 BCSO:0751 | inhibits: efficient clearance, and the anti-inflammatory signalling it induces, prevents persistent defense activation
  - BCSOR:018 BCSO:0048 | constrained by: phagocytic capacity limits how fast a site can be cleared
---
# BCSO:0770 Debris clearance

## 1. Identity
ID BCSO:0770, label Debris clearance, module M25 Defense, Immunity & Repair, parent BCSO:0748 Resolution (RC-3.0 draft addition, Tier 3).
Definition: "Process that removes dead, damaged or foreign material from a site so resolution and repair can proceed."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process. The parent Resolution BCSO:0748 is the whole terminating process whose definition already includes removal of debris; clearance is better read as a part of resolution than a kind of it (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: macrophage efferocytosis of apoptotic neutrophils in a resolving wound; removal of necrotic myocytes in the days after infarction; resorption of a haematoma; mucociliary clearance of inhaled particles; surgical debridement of a necrotic wound.
- Resolution BCSO:0748: the whole terminating program (stop recruitment, remove effectors, restore); clearance is the removal step.
- Regulated component elimination BCSO:0735: the death of the component; clearance removes what remains.
- Repair BCSO:0747: rebuilds after clearance.
- Turnover BCSO:0742 and Component quality control BCSO:0726: routine removal within cells or populations without a site of injury.
- Elimination BCSO:0597 (pharmacokinetics): removal of an agent from the body; different subject matter despite the shared verb.

## 4. Necessary conditions
- Dead, damaged or foreign material at a site.
- Its removal (engulfment and degradation, drainage, or excision).
- A downstream purpose: resolution or repair can proceed. Removal that leaves the site inflamed and unrepaired is incomplete clearance, not a different class.

## 5. Required attributes
- `site_ref`, `material_type` (apoptotic, necrotic, foreign, extracellular matrix), `clearing_agent` (macrophage, neutrophil, mucociliary, surgical), `onset` and `completion` (A02), `extent_cleared`, `capacity_ref`.

## 6. Connections
- is_a BCSO:0748 Resolution (release parent).
- triggered by (BCSOR:105) BCSO:0753 Damage-associated signal: find-me signals (nucleotides, lipids) and necrotic contents recruit phagocytes.
- triggered by (BCSOR:105) BCSO:0759 Inflammatory response: brings neutrophils and monocytes to the site.
- responds to (BCSOR:020) BCSO:0359 Unregulated component destruction.
- precedes (BCSOR:044) BCSO:0747 Repair.
- inhibits (BCSOR:111) BCSO:0751 Chronic defense activation: engulfment of apoptotic cells induces anti-inflammatory and pro-resolving mediators.
- constrained by (BCSOR:018) BCSO:0048 Capacity: phagocyte number and degradative capacity.

## 7. Domain profile bindings
Not warranted: clearance is a cellular process without a clinical code; surgical debridement is coded as a procedure, which binds that instance, not the class.

## 8. Physiological exemplar
After myocardial infarction, neutrophils infiltrate in the first days and macrophages then clear necrotic cardiomyocytes and apoptotic neutrophils; efficient clearance is followed by a reparative phase with scar formation over weeks [S1, high]. Engulfment of apoptotic cells drives macrophages to release TGF-beta and IL-10 and pro-resolving lipid mediators, switching the site from inflammation to repair [S2, high] [S3, high]. In haemorrhage, a large haematoma is resorbed over weeks, and its breakdown can raise bilirubin [authoring judgment].

## 9. Failure and pathophysiology
Defective efferocytosis leaves apoptotic cells to undergo secondary necrosis, releasing contents and sustaining inflammation; it is implicated in the necrotic core of advanced atherosclerotic plaques and in autoimmunity, where uncleared self material becomes immunogenic [S2, high]. Retained necrotic tissue or foreign bodies in wounds maintain infection and prevent healing [S4, high].

## 10. Observables and measurement
Clinically, clearance is inferred from wound appearance (slough, necrosis), imaging of collections and haematomas, and falling inflammatory markers; experimentally from apoptotic cell counts and efferocytic index [S2, moderate]. No routine biomarker measures clearance directly. [authoring judgment]

## 11. Temporal behaviour
At a sterile injury site, neutrophil influx peaks within about a day and macrophage-dominated clearance over the following days; in myocardium the inflammatory clearance phase lasts roughly 3 to 7 days before the proliferative phase [S1, moderate]. Clearance of apoptotic cells in healthy tissue is so fast that they are rarely seen in histology [S3, high].

## 12. Clinical reasoning use
Question: is the site clean enough to heal, or is retained material maintaining inflammation? It underpins surgical debridement and drainage of collections, and explains why a wound with slough does not close. Ignoring it attributes non-healing to the wrong cause. [authoring judgment]

## 13. Intervention and pharmacological evidence
Debridement of necrotic tissue is recommended care for diabetic foot ulcers [Evidence: guideline] [S4, high]. Drainage of abscesses is required source control; antibiotics alone do not clear a collection [Evidence: guideline] [S5, high]. Pro-resolving mediators that enhance efferocytosis are experimental [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
Garbage collection of unreferenced objects, purging of corrupted records and reaping of orphaned processes, so that the system can return to normal operation and allocate new resources. A memory leak or zombie processes are the counterpart of failed clearance that keeps alarms raised. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Debris load D(t) at a site: dD/dt = r_prod(t) − k_c · P(t) · D/(K + D), with production rate r_prod from destruction, phagocyte number P, maximal per-phagocyte clearance rate k_c and half-saturation K. Clearance is complete when D < D_threshold, which gates the transition to repair. Saturation (P·k_c below r_prod) gives accumulating debris and persistent signalling. [authoring judgment]

## 16. Parameters and ranges
- duration of the inflammatory clearance phase after myocardial infarction | t_clear_MI | about 3 to 7 | days | [S1, moderate]
- per-phagocyte maximal clearance rate | k_c | cell-type-specific | particles per cell per hour | [authoring judgment]

## 17. Computational realization
A `DebrisClearance` process `{site_ref, material_type, agent, onset, completion, extent}`. RT11 (monitor) tracks debris load and gates the transition to repair; RT05 (semantic validator) refuses a repair-complete claim at a site still recorded with retained necrotic or foreign material; RT08 (planner) proposes debridement or drainage when clearance capacity is exceeded. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Debris clearance; incomplete clearance bears on P009 Recovered only through the persistent activation it leaves.

## 19. Executable check
`validate_debris_clearance(x)` refuses an instance with no material named, refuses one marked complete while imaging or examination shows retained material, and refuses clearance attributed to antibiotics alone for an undrained collection.

## 20. Falsifier
If repair routinely proceeded normally in the presence of retained necrotic or foreign material, the "so resolution and repair can proceed" clause, and the precedes link to Repair, would be wrong.

## 21. Competency questions
- Is the site cleared enough for repair to proceed?
- Is clearance capacity outpaced by ongoing destruction?
- Does retained material explain persistent inflammation?

## 22. Axiom bindings
- A02 State-time binding: onset and completion of clearance are time indexed.
- A22 Recovery persistence: a site with retained debris has not durably recovered.
- A47 Recovery process/state distinction: clearance is a process on the way to recovery, not the recovered state.

## 23. Source register
- S1: Frangogiannis NG, 2015, Pathophysiology of myocardial infarction, Comprehensive Physiology 5(4):1841 to 1875.
- S2: Doran AC, Yurdagul A and Tabas I, 2020, Efferocytosis in health and disease, Nature Reviews Immunology 20(4):254 to 267.
- S3: Serhan CN and Savill J, 2005, Resolution of inflammation: the beginning programs the end, Nature Immunology 6(12):1191 to 1197.
- S4: National Institute for Health and Care Excellence, 2015 (updated 2019), Diabetic foot problems: prevention and management, NICE guideline NG19; recommendation numbers to confirm.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: the parent Resolution BCSO:0748 is defined as the whole terminating process including removal of debris, so clearance is a part of resolution, not a kind of it; mucociliary clearance and surgical debridement happen without any defense response to resolve. A parent Process BCSO:0014 with "part of Resolution" would be cleaner. The relation set has no "removes" relation; inhibits and responds to carry the content.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
