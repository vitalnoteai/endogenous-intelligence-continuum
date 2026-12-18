---
id: BCSO:0735
label: Regulated component elimination
module: M24
parent: BCSO:0014
constraints: A02, A36, A53
predicates: none
links:
  - BCSOR:111 BCSO:0345 | inhibits: apoptosis of damaged or transformed cells restrains autonomous proliferation
  - BCSOR:105 BCSO:0342 | triggered by: irreparable damage triggers the elimination program
  - BCSOR:111 BCSO:0759 | inhibits: contained elimination without release of cell contents avoids provoking inflammation
  - BCSOR:121 BCSO:0540 | modulated by: inhibitors of anti-apoptotic proteins (BCL-2 inhibitors) lower the threshold for elimination
  - BCSOR:003 BCSO:0727 | regulated elimination participates in development (sculpting of digits, selection of neurons and lymphocytes)
---
# BCSO:0735 Regulated component elimination

## 1. Identity
ID BCSO:0735, label Regulated component elimination, module M24 Biological Organization & Function, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 2).
Definition: "Process by which a system removes a damaged, superfluous or dangerous component through an intrinsic controlled program that limits harm to neighbours."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process with an intrinsic program and a containment requirement. Parent Process BCSO:0014 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: apoptosis (intrinsic and extrinsic), developmental cell death, negative selection of self-reactive lymphocytes, programmed elimination of infected cells; at molecular scale, targeted degradation of organelles (mitophagy) when read as elimination.
- Viability cessation BCSO:0805: loss of viability of a whole system; this class removes a component so the whole survives.
- Injury BCSO:0343 and necrosis: uncontrolled death with release of contents and inflammation; this class is controlled and contained.
- Component quality control BCSO:0726: the wider process that detects defects; elimination is its last resort.
- Turnover BCSO:0742: renewal regardless of defect.

## 4. Necessary conditions
- A component judged damaged, superfluous or dangerous by an intrinsic criterion.
- An intrinsic, regulated program that removes it.
- Containment: neighbours are not harmed by the removal. Remove containment and it is necrosis or injury.

## 5. Required attributes
- `component_ref` and scale (A53), `trigger` (damage, developmental signal, immune signal), `program` (intrinsic, extrinsic), `containment` evidence.
- `rate`, `clearance_of_remnants`, `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process.
- inhibits (BCSOR:111) BCSO:0345 Autonomous proliferation: evasion of apoptosis is a hallmark of cancer.
- triggered by (BCSOR:105) BCSO:0342 Damage.
- inhibits (BCSOR:111) BCSO:0759 Inflammatory response: apoptotic cells are cleared without release of danger signals, unlike necrosis.
- modulated by (BCSOR:121) BCSO:0540 Inhibitor: BCL-2 inhibitors such as venetoclax shift the threshold.
- participates in (BCSOR:003) BCSO:0727 Developmental process.

## 7. Domain profile bindings
Gene Ontology "apoptotic process" (GO:0006915, to confirm against the current release) and its children bind the molecular profile; the Nomenclature Committee on Cell Death defines the subtypes [S3, high] [S5, moderate].

## 8. Physiological exemplar
DNA damage stabilizes p53, which induces pro-apoptotic BCL-2 family proteins; mitochondrial outer membrane permeabilization releases cytochrome c, caspases execute the cell, and phagocytes clear the remnants without inflammation [S1, high] [S2, high]. In haemorrhagic shock with reperfusion, both apoptosis and necrosis occur in gut and liver; the necrotic fraction, not the apoptotic, releases danger signals that drive systemic inflammation [S2, moderate].

## 9. Failure and pathophysiology
Too little elimination: cancer, autoimmunity from failed lymphocyte deletion. Too much: neurodegeneration, ischaemic tissue loss. Loss of containment: secondary necrosis when clearance fails [S2, high] [S3, high]. The reasoning error is reading all cell death as failure; regulated elimination is a maintenance and defense act [authoring judgment].

## 10. Observables and measurement
Research measures: annexin V binding, caspase activity, TUNEL staining, cytochrome c release; clinically, no routine apoptosis assay, though tumour response to therapy is in part apoptotic and tumour lysis markers reflect massive elimination [S1, high] [S4, moderate].

## 11. Temporal behaviour
Once committed, execution takes tens of minutes to hours, and clearance is fast enough that apoptotic cells are rarely seen in tissue sections [S1, high].

## 12. Clinical reasoning use
Question: is this component loss controlled (apoptosis) or uncontrolled (necrosis), and is elimination too little or too much? The distinction predicts inflammation and guides therapy: drugs that restore apoptosis in cancer cells can cause tumour lysis syndrome, which requires prophylaxis [S4, high].

## 13. Intervention and pharmacological evidence
Venetoclax plus rituximab improved progression-free survival over bendamustine-rituximab in relapsed chronic lymphocytic leukaemia [Evidence: RCT] [S4, high]. Tumour lysis syndrome risk from venetoclax requires dose ramp-up and prophylaxis per the label [Evidence: guideline] [S6, high].

## 14. Non-biological realization
Graceful process termination and controlled decommissioning: a worker that detects its own corruption drains its connections, releases its locks and exits, rather than crashing and corrupting shared state; container orchestrators that kill unhealthy pods after a grace period [authoring judgment]. Mapping kind: functional; TM0. The analogy is close for "intrinsic program, containment of side effects". It breaks because a biological cell's decision is a threshold integrated over many signals and is irreversible, whereas a software process can be restarted from the same image, so elimination in software rarely loses information.

## 15. Mathematical representation
Commitment as a threshold on an integrated pro-death signal: commit at t* = min{t : S_pro(t) − S_anti(t) > θ}; population loss dN/dt = −k_apo(S)·N with clearance of remnants dR/dt = k_apo·N − k_clear·R; containment holds while k_clear ≫ k_apo·N/R_capacity.

## 16. Parameters and ranges
- commitment threshold form | theta_apo | S_pro − S_anti > θ | dimensionless | [authoring judgment]
- execution time after commitment | t_exec | about 0.5 to a few | hours | [S1, moderate]

## 17. Computational realization
An `EliminationEvent` `{component, scale, trigger, program, containment_evidence, interval}` and a threshold model per population. RT05 (semantic validator) refuses classifying a death as regulated without containment evidence, and refuses counting regulated elimination as a failure mode by default; RT11 (monitor) tracks tumour lysis markers when an elimination-inducing drug starts; RT09 (assurance kernel) treats elimination as irreversible when gating (A36). [authoring judgment]

## 18. Predicate roles
No predicate names Regulated component elimination in its source basis. Mass elimination exceeding clearance threatens P001 Viable through tumour lysis [S7, high]. [authoring judgment]

## 19. Executable check
`validate_elimination(e)` refuses an instance with no intrinsic program declared, refuses one with evidence of uncontained release (that is necrosis or injury), and refuses applying it to a whole system (that is viability cessation).

## 20. Falsifier
If blocking the intrinsic program (caspase inhibition, BCL-2 overexpression) did not reduce elimination of the damaged components in a declared setting, those components were not being removed by regulated elimination.

## 21. Competency questions
- Is this component loss controlled or uncontrolled?
- Is elimination deficient or excessive here?
- Will an elimination-inducing therapy overwhelm clearance?

## 22. Axiom bindings
- A02 State-time binding: commitment and execution are time indexed.
- A36 Reversibility awareness: elimination is irreversible, so therapies inducing it carry higher evidence thresholds.
- A53 Scale binding: molecular, organelle and cell elimination are distinct claims.

## 23. Source register
- S1: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; cell death chapter; edition and page to confirm.
- S2: Galluzzi L et al., 2018, Molecular mechanisms of cell death: recommendations of the Nomenclature Committee on Cell Death 2018, Cell Death and Differentiation 25(3):486 to 541.
- S3: Kerr JF, Wyllie AH and Currie AR, 1972, Apoptosis: a basic biological phenomenon with wide-ranging implications in tissue kinetics, British Journal of Cancer 26(4):239 to 257.
- S4: Seymour JF et al., 2018, Venetoclax-rituximab in relapsed or refractory chronic lymphocytic leukemia, New England Journal of Medicine 378(12):1107 to 1120.
- S5: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S6: US prescribing information for venetoclax (Venclexta), DailyMed, https://dailymed.nlm.nih.gov; tumour lysis syndrome warning; section text to confirm.
- S7: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P001.

## 24. Known gaps and limitations
The definition requires containment, which excludes regulated necrosis forms (necroptosis, pyroptosis) that are intrinsic and controlled but deliberately inflammatory; the NCCD classes them as regulated cell death. Either the definition should drop "limits harm to neighbours" or those forms need a sibling class. Parent Process BCSO:0014 is general; a Defense mechanism BCSO:0295 reading also fits the immune instances. Wished relation: "eliminates / eliminated by" from a process to a component.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
