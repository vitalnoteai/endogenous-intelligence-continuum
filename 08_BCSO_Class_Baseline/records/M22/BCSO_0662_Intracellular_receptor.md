---
id: BCSO:0662
label: Intracellular receptor
module: M22
parent: BCSO:0635
constraints: A01, A02, A34, A42, A53
predicates: none
links:
  - BCSOR:120 BCSO:0523 | bound by: an intracellular receptor is bound by a ligand that has first crossed the receiver boundary
  - BCSOR:121 BCSO:0731 | modulates: the bound receptor acts as a transcription factor and changes the receiver's expression regulation
  - BCSOR:071 BCSO:0227 | the genomic action of an intracellular receptor has a latency of tens of minutes to hours
  - BCSOR:005 BCSO:0648 | the permissive effect of glucocorticoid on adrenergic vasoconstriction is realized in intracellular receptor signalling
  - BCSOR:122 BCSO:0529 | site of action of: the glucocorticoid receptor is the site of action of hydrocortisone given in vasopressor-dependent shock
  - BCSOR:044 BCSO:0667 | follows: within one receiver, surface-receptor signalling precedes the slower intracellular-receptor response to the same stressor
---
# BCSO:0662 Intracellular receptor

## 1. Identity
ID BCSO:0662, label Intracellular receptor, module M22 Signalling & Neuromodulation, parent BCSO:0635 Receptor (RC-3.0 draft addition, Tier 3).
Definition: "Receptor inside the receiver boundary that, after messenger entry and binding, directly regulates the receiver's stored programme (gene transcription), producing slow, durable effects."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A material entity (a protein) bearing a sensing function, located inside the receiver boundary, whose transduction step is regulation of transcription rather than generation of a second messenger. Parent Receptor BCSO:0635 fits exactly; the differentia are location and mode of transduction. [authoring judgment]

## 3. Scope and distinctions
An instance is a named nuclear or cytosolic receptor in a named receiver: the glucocorticoid receptor in vascular smooth muscle, the mineralocorticoid receptor in the distal nephron, thyroid hormone receptors in cardiac myocytes, the vitamin D receptor, retinoic acid receptors.
- Surface receptor BCSO:0667 (sibling): at the boundary, fast and reversible, messenger does not enter. Test: must the messenger cross the membrane for the receptor to be engaged?
- Receptor BCSO:0635 (parent): either location.
- Second messenger BCSO:0650: a small intracellular signal molecule produced by transduction, not a receptor.
- Pre-receptor regulation BCSO:0665: converts the messenger before it reaches this receptor; it is a process, not a receptor.
- Encoded specification BCSO:0729 and Expression regulation BCSO:0731: what the receptor acts on, not the receptor.
- Note that membrane-initiated (non-genomic) steroid actions exist and are not instances of this class even though the ligand is the same: the class is the receptor and its genomic transduction, not the hormone.

## 4. Necessary conditions
- Location inside the receiver boundary, so the messenger must cross a membrane (by diffusion or by a transporter) to reach it.
- Ligand-dependent regulation of transcription as the transduction step. Remove this and the entity is an intracellular binding protein or carrier, not a receptor of this class.
- Selective recognition of a messenger class.
- A declared receiver and scale (A53): the effect is asserted at the cell and tissue level, not at the organism level without aggregation.

## 5. Required attributes
- `receptor_type` (for example glucocorticoid, mineralocorticoid, thyroid hormone), `bearer_ref`, `subcellular_location` (cytosolic with nuclear translocation, or constitutively nuclear).
- `affinity` (K_d) with unit (A42), `ligand_refs[]`, `response_elements` or target programme where declared.
- `latency` and `persistence` of the transcriptional response with time index (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0635 Receptor (parent).
- bound by (BCSOR:120) BCSO:0523 Ligand: cortisol, aldosterone, triiodothyronine and their synthetic analogues.
- modulates (BCSOR:121) BCSO:0731 Expression regulation: the liganded receptor acts as a transcription factor.
- has latency (BCSOR:071) BCSO:0227 Latency: genomic effects appear after tens of minutes to hours.
- realized in (BCSOR:005) BCSO:0648 Permissive effect: glucocorticoid permissiveness for adrenergic vasoconstriction is realized through this receptor.
- site of action of (BCSOR:122) BCSO:0529 Pharmacological target: the glucocorticoid receptor is where hydrocortisone acts in shock.
- follows (BCSOR:044) BCSO:0667 Surface receptor: in the same receiver, the fast surface response comes first and the genomic response follows.

## 7. Domain profile bindings
Nuclear receptors have authoritative identifiers in the IUPHAR/BPS Guide to Pharmacology nuclear hormone receptor list and in HGNC gene symbols (NR3C1 for the glucocorticoid receptor, NR3C2 for the mineralocorticoid receptor), and a clinical profile reuses those rather than minting BCSO children per receptor (A27) [S4, high].

## 8. Physiological exemplar
Cortisol diffuses into cells and binds the cytosolic glucocorticoid receptor, which dissociates from chaperones, translocates to the nucleus and regulates transcription of target genes, including genes for adrenergic receptors and for enzymes of catecholamine synthesis; this underlies the permissive action of glucocorticoid on vascular responsiveness to catecholamines [S1, high] [S2, high]. The mineralocorticoid receptor binds aldosterone and cortisol with similar affinity and is protected from cortisol in the nephron by pre-receptor inactivation, which is why 11-beta-hydroxysteroid dehydrogenase type 2 inhibition produces an apparent mineralocorticoid excess [S3, high]. Thyroid hormone receptors in the heart regulate the expression of myosin heavy chain isoforms and of the sarcoplasmic calcium ATPase, which is why thyroid status alters contractility over days [S1, high].

## 9. Failure and pathophysiology
Failure modes are loss-of-function mutation (generalized glucocorticoid resistance, thyroid hormone resistance), acquired tissue resistance from receptor downregulation during prolonged high ligand exposure, loss of ligand (adrenal insufficiency), and blockade (mifepristone at the glucocorticoid receptor, spironolactone at the mineralocorticoid receptor) [S2, high] [S3, moderate]. Critical illness-related corticosteroid insufficiency is partly a receiver-level phenomenon: cortisol levels may be high while tissue glucocorticoid action is inadequate, which is invisible to a cortisol assay [S5, moderate]. The characteristic reasoning failure is expecting a genomic intervention to act within minutes and declaring nonresponse before the latency has elapsed [authoring judgment].

## 10. Observables and measurement
The receptor is not measured clinically; its state is inferred from the time course and magnitude of the downstream programme (for example a change in transcript or protein abundance, or a clinical response with genomic latency) [S2, high]. In research, affinity and density come from ligand-binding assays and receptor occupancy from nuclear translocation imaging [S2, moderate]. Clinically, the nearest observable is the response itself, which conflates ligand availability, pre-receptor conversion, receptor state and downstream programme (A03) [authoring judgment].

## 11. Temporal behaviour
Ligand entry and binding take minutes; nuclear translocation of the glucocorticoid receptor occurs within minutes to tens of minutes; new transcript appears within 30 minutes to hours and protein-level effects over hours to days; effects persist after the ligand has been cleared, because the altered programme outlives the signal [S1, high] [S2, high]. Thyroid hormone effects on cardiac gene expression develop over days to weeks [S1, high]. This latency is the clinically decisive property: hydrocortisone in shock is not a rescue drug on the time scale of a pressor bolus [authoring judgment].

## 12. Clinical reasoning use
Question: is the intervention I have chosen acting through a fast boundary receptor or through a slow genomic receptor, and have I allowed the right time before judging response? The error from ignoring the class is twofold: giving hydrocortisone and expecting the pressure to rise in minutes, and the mirror error of stopping it as ineffective before the genomic latency has elapsed [S6, high] [S7, high]. A second use is in interpreting durability: effects initiated through an intracellular receptor persist after the drug is cleared, so withdrawal reasoning cannot rely on half-life alone [S2, high].

## 13. Intervention and pharmacological evidence
- Intravenous hydrocortisone is suggested for adults with septic shock and an ongoing vasopressor requirement, at a typical dose of 200 mg per day by infusion or in divided doses [Evidence: guideline] [S6, high].
- In the ADRENAL trial, a continuous infusion of hydrocortisone 200 mg per day in patients with septic shock receiving mechanical ventilation did not reduce 90-day mortality but shortened the time to resolution of shock [Evidence: RCT] [S7, high].
- The mechanistic rationale is receptor-mediated restoration of vascular responsiveness to catecholamines plus suppression of inflammatory transcription, both genomic actions with a latency of hours [Evidence: mechanistic] [S2, high].
- Mineralocorticoid receptor antagonists act at an intracellular receptor and their clinical effect likewise develops over days, which is why they are not titrated like loop diuretics [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
A configuration or weight update rather than an event handler: a message that is admitted into the process, validated, and then rewrites stored parameters or a configuration file, so the behaviour change appears after a reload and persists after the message is gone [authoring judgment]. Mapping kind: functional; TM0. The mapping carries latency, durability and the fact that the change outlives the trigger; it does not carry ligand lipophilicity or the chaperone step, which have no counterpart.

## 15. Mathematical representation
Occupancy follows the same equilibrium relation as at any receptor, occ = [L_in]/([L_in] + K_d), with L_in the intracellular free ligand, itself the product of the extracellular free concentration and the entry and pre-receptor conversion steps. The transduced output is modelled as an indirect response: dP/dt = k_in·(1 + E_max·occ/(EC50 + occ)) − k_out·P for a stimulated programme, so the effect reaches steady state with a time constant 1/k_out and lags the exposure. Latency is therefore a property of k_out and of transcription-translation delay tau, not of affinity.

## 16. Parameters and ranges
- latency to first measurable transcriptional response | t_lat_genomic | about 30 to 120 | min | [S2, moderate]
- latency to clinical effect of hydrocortisone on vasopressor requirement | t_lat_HC | hours | h | [S7, moderate]
- hydrocortisone dose used in vasopressor-dependent septic shock | D_HC | 200 | mg per day | [S6, high]
- glucocorticoid receptor nuclear translocation time after ligand binding | t_translocation | minutes to tens of minutes | min | [S2, moderate]
- persistence of the altered programme after ligand clearance | t_persist | hours to days | h | [S2, moderate]

## 17. Computational realization
An `IntracellularReceptor` record `{type, bearer, location, K_d, ligands[], latency, persistence, programme_targets[]}` plus an indirect-response model object. RT03 resolves the receptor against the profile's nuclear receptor vocabulary; RT04 refuses an affinity or dose without a unit; RT05 refuses an onset expectation shorter than the declared genomic latency and refuses a nonresponse verdict evaluated inside that latency (A20); RT07 writes the expected-response horizon from `latency`; RT11 monitors on the genomic time scale rather than the infusion time scale. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. The class constrains P017 ReassessmentRequired: "adequate intervention exposure" for a genomic agent means exposure for longer than the transcriptional latency, so a nonresponse verdict inside that window is premature. It supports P018 MechanismMatched for glucocorticoid use in vasopressor-dependent shock, where the target is this receptor and the maintained mechanism is loss of vascular responsiveness.

## 19. Executable check
`validate_intracellular_receptor(r, claim)` checks for a declared bearer, location inside the boundary, a transcriptional transduction step, and an affinity with a unit. It refuses a receptor declared at the cell surface, refuses an instance whose transduction is a second messenger with no transcriptional step (that is a surface receptor), refuses an expected-response time shorter than the declared latency, and refuses a nonresponse classification whose assessment time is inside the latency window.

## 20. Falsifier
If a selective antagonist at the declared intracellular receptor, at an exposure verified to occupy it, left the downstream transcriptional programme and the clinical effect unchanged, the assignment of the effect to this receptor would be wrong. If the effect appeared within one or two minutes of ligand exposure and disappeared immediately on washout, it was membrane-initiated and not an instance of this class.

## 21. Competency questions
- Does this messenger act at the boundary or inside the receiver, and how long before an effect is expected?
- Is an apparent nonresponse real, or has the genomic latency not yet elapsed?
- Will the effect persist after the agent is cleared, and for how long?

## 22. Axiom bindings
- A01 Contextualized identity: the receptor is declared with its bearer and subcellular location.
- A02 State-time binding: latency, persistence and programme state are indexed to time.
- A34 Semantic determinacy: receptor type, ligand set and the units of affinity and latency are declared.
- A42 Measurement determinacy: affinity and dose carry quantity kind, value and unit.
- A53 Scale binding: the transcriptional claim is made at the cell or tissue scale and only aggregated upward explicitly.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; adrenocortical and thyroid hormone chapters; edition and page to confirm.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenocorticosteroids, thyroid and antithyroid drugs, and pharmacodynamics chapters; edition and page to confirm.
- S3: Funder JW, 1997, Glucocorticoid and mineralocorticoid receptors: biology and clinical relevance, Annual Review of Medicine 48:231 to 240.
- S4: IUPHAR/BPS Guide to Pharmacology, nuclear hormone receptor family entries, https://www.guidetopharmacology.org.
- S5: Annane D et al., 2017, Guidelines for the diagnosis and management of critical illness-related corticosteroid insufficiency (CIRCI) in critically ill patients (part I), Critical Care Medicine 45(12):2078 to 2088.
- S6: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S7: Venkatesh B et al., 2018, Adjunctive glucocorticoid therapy in patients with septic shock (ADRENAL), New England Journal of Medicine 378(9):797 to 808.

## 24. Known gaps and limitations
The definition says the receptor "directly regulates the receiver's stored programme (gene transcription)", which excludes by construction the membrane-initiated actions of the same hormones and the non-transcriptional actions of nuclear receptors; this is defensible but means a steroid's full action is split across this class and BCSO:0667, with no class for the ligand-level fact that one molecule uses both routes. Parent BCSO:0635 Receptor inherits the Sensor reading flagged in that record's field 24, which fits a transcription-regulating receptor even less well than a surface one. Release finding: the modulation-chain relation BCSOR:121 modulates was used to reach Expression regulation BCSO:0731 because the release has no relation for "regulates transcription of"; BCSOR:121's semantics (changes gain, sensitivity, threshold or set point without supplying the function) is a loose fit for a receptor that is itself the transcription factor. A relation "acts as / acted as" (entity to functional role in another process) would be cleaner.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
