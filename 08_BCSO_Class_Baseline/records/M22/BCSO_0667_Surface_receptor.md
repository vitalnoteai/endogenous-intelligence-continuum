---
id: BCSO:0667
label: Surface receptor
module: M22
parent: BCSO:0635
constraints: A01, A02, A34, A42
predicates: none
links:
  - BCSOR:120 BCSO:0523 | bound by: a surface receptor is bound by a ligand that stays outside the receiver boundary
  - BCSOR:005 BCSO:0636 | ligand recognition at the boundary is realized in intracellular signal transduction
  - BCSOR:024 BCSO:0650 | occupancy of a G-protein-coupled surface receptor causes production of a second messenger
  - BCSOR:019 BCSO:0328 | perturbed by: continuous agonist occupancy uncouples and internalizes the receptor within minutes
  - BCSOR:122 BCSO:0529 | site of action of: the alpha-1 and beta-1 adrenoceptors are the sites at which noradrenaline given in shock acts
  - BCSOR:126 BCSO:0114 | counteracts: alpha-1 agonism at this receptor is chosen to oppose the diagnosed mechanism of inadequate vascular tone
  - BCSOR:071 BCSO:0227 | the boundary route gives a latency of seconds, which is what makes titration possible
---
# BCSO:0667 Surface receptor

## 1. Identity
ID BCSO:0667, label Surface receptor, module M22 Signalling & Neuromodulation, parent BCSO:0635 Receptor (RC-3.0 draft addition, Tier 3).
Definition: "Receptor located at the receiver boundary that transduces messenger binding into rapid, usually reversible internal signals without the messenger entering the receiver."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A material entity (a membrane protein) with a sensing function, located at the receiver boundary. Parent Receptor BCSO:0635 fits exactly; the differentia are boundary location and transduction without messenger entry. [authoring judgment]

## 3. Scope and distinctions
An instance is a named membrane receptor on a named receiver: the alpha-1A adrenoceptor on arteriolar smooth muscle, the beta-1 adrenoceptor on cardiac myocytes, the V1a vasopressin receptor on vascular smooth muscle, the nicotinic acetylcholine receptor at the neuromuscular junction, the insulin receptor.
- Intracellular receptor BCSO:0662 (sibling): inside the boundary, genomic transduction, slow and durable. Test: must the messenger cross the membrane?
- Receptor BCSO:0635 (parent): either location.
- Second messenger BCSO:0650: the product of transduction, not the receptor.
- Binding site BCSO:0536 and Allosteric site BCSO:0534: parts of the receptor.
- Interface BCSO:0006: the general boundary-crossing construct; a surface receptor is a selective, transducing element within it.
- The class covers the three functional families (G-protein-coupled receptors, ligand-gated ion channels, enzyme-linked receptors), which differ in speed by orders of magnitude but share boundary location and non-entry of the messenger.

## 4. Necessary conditions
- Location at the receiver boundary with an extracellular recognition site.
- Transduction without messenger entry: the ligand acts from outside. Remove this and the entity is an intracellular receptor or a transporter.
- Selective recognition of a messenger class.
- Reversibility in the ordinary case, so that the effect decays as the ligand leaves; irreversible (covalent) antagonism is an exception that must be declared.

## 5. Required attributes
- `receptor_type` and family (G-protein-coupled, ion channel, enzyme-linked), `bearer_ref`, `coupling` (which G protein or pathway).
- `affinity` (K_d or pK_i) with unit, `density` (B_max) (A42), `regulation_state` (desensitized, downregulated, blocked).
- `onset` and `offset` time constants with time index (A02), declared units for all of these (A34).

## 6. Connections
- is_a BCSO:0635 Receptor (parent).
- bound by (BCSOR:120) BCSO:0523 Ligand: the ligand binds from outside the boundary.
- realized in (BCSOR:005) BCSO:0636 Signal transduction: recognition is realized in an intracellular cascade.
- causes (BCSOR:024) BCSO:0650 Second messenger: occupancy of a G-protein-coupled receptor generates inositol trisphosphate, calcium or cyclic AMP.
- perturbed by (BCSOR:019) BCSO:0328 Desensitization: continuous occupancy uncouples and internalizes it.
- site of action of (BCSOR:122) BCSO:0529 Pharmacological target: the adrenoceptors at which noradrenaline acts in shock.
- counteracts (BCSOR:126) BCSO:0114 Mechanism hypothesis: engaging this receptor is how a diagnosed mechanism of inadequate vascular tone is opposed.
- has latency (BCSOR:071) BCSO:0227 Latency: seconds, which is what makes titration possible.

## 7. Domain profile bindings
Surface receptors have authoritative identifiers in the IUPHAR/BPS Guide to Pharmacology (ADRA1A, ADRB1, AVPR1A and their target entries) and in HGNC gene symbols; a clinical profile reuses those rather than minting BCSO children per receptor (A27) [S4, high].

## 8. Physiological exemplar
In haemorrhagic and septic shock, noradrenaline acts at alpha-1 adrenoceptors on arteriolar and venous smooth muscle, coupled through Gq to phospholipase C, inositol trisphosphate and a rise in cytosolic calcium that produces vasoconstriction within seconds, and at beta-1 adrenoceptors in the heart, coupled through Gs to cyclic AMP, adding inotropy; the ligand never enters the myocyte [S1, high] [S2, high]. Because binding is reversible and the plasma half-life of noradrenaline is only about 2 to 3 minutes, the effect can be titrated minute by minute, which is the practical reason vasopressors are given by infusion against a mean arterial pressure target of 65 mmHg in septic shock [S2, high] [S3, high]. Vasopressin acts at V1a receptors on the same cells through a parallel Gq pathway, which is why it still raises tone when adrenergic responsiveness has fallen [S3, moderate].

## 9. Failure and pathophysiology
The characteristic failures are fast and receiver-local: homologous desensitization through G-protein-coupled receptor kinase phosphorylation and arrestin binding within minutes of continuous agonist exposure, internalization and downregulation over hours, and competitive blockade [S2, high]. In a patient on chronic beta-blockade, the blunted heart-rate rise during haemorrhage is receptor blockade and not an absence of compensation, so shock index and tachycardia understate blood loss [S1, high] [S2, high]. Prolonged high catecholamine exposure in shock reduces adrenergic responsiveness, which presents as vasopressor resistance distinct from inadequate dose [S2, moderate]. Abrupt withdrawal after chronic blockade produces rebound supersensitivity, the mirror failure, because receptor number has risen [S2, high].

## 10. Observables and measurement
Receptor state is not measured clinically; it is inferred from the concentration-response relationship, where a rightward shift suggests competition or reduced affinity and a lower maximum suggests fewer or uncoupled receptors [S2, high]. The bedside observable is the dose required for a given pressure effect over time: a rising requirement at a stable disease state is the clinical signature of desensitization [authoring judgment]. Research measurement uses radioligand binding for density and affinity [S2, moderate]. Response is not receptor state (A03).

## 11. Temporal behaviour
Binding reaches equilibrium in seconds; ion-channel receptors act in milliseconds, G-protein-coupled receptors in seconds, enzyme-linked receptors in minutes [S2, high]. Offset tracks ligand clearance, so with noradrenaline's 2 to 3 minute half-life the effect fades within minutes of stopping the infusion [S2, high]. Desensitization develops over minutes of continuous exposure, downregulation over hours to days, and recovery after withdrawal over hours to days [S2, high]. This ordering, seconds for effect and minutes to hours for adaptation, is the class's operational signature.

## 12. Clinical reasoning use
Question: can this effect be titrated, and on what time scale will it appear and disappear? The error from ignoring the class is mixing up time scales: expecting a boundary-receptor agonist to need hours, or expecting a genomic agent to work in minutes (BCSO:0662 is the mirror case) [authoring judgment]. The second error is reading a rising vasopressor requirement as worsening disease only, when receptor desensitization is an alternative mechanism that argues for adding a different receptor pathway rather than escalating the same one [S2, moderate] [S3, high]. The third is treating an absent tachycardia in a beta-blocked patient as reassurance [S1, high].

## 13. Intervention and pharmacological evidence
- Noradrenaline is the recommended first-line vasopressor in septic shock, titrated to an initial mean arterial pressure target of 65 mmHg [Evidence: guideline] [S3, high].
- The US prescribing information for noradrenaline (norepinephrine bitartrate) states an initial infusion of 8 to 12 micrograms per minute with maintenance of 2 to 4 micrograms per minute, titrated to blood pressure; the weight-based range of 0.01 to 1 microgram per kg per minute in common critical-care use is not the labelled expression of the dose [Evidence: guideline] [S5, high] [authoring judgment].
- Adding vasopressin, which acts at a different surface receptor, reduces the noradrenaline requirement and is suggested rather than escalating noradrenaline alone [Evidence: guideline] [S3, high].
- Beta-blockers occupy beta-1 adrenoceptors competitively and blunt the heart-rate response to endogenous catecholamines, which is why compensation is masked in beta-blocked patients [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
An event handler registered on an interface: the message is matched at the boundary and converted into a transient internal state change, the payload itself never entering the process's stored configuration, and the effect decays when messages stop [authoring judgment]. Mapping kind: functional; TM0. The mapping carries boundary location, transience and reversibility; occupancy, saturation and desensitization have counterparts only where the handler has finite capacity or rate-limits repeated messages, which a profile must declare.

## 15. Mathematical representation
Occupancy at equilibrium is occ = [L]^n/([L]^n + K_d^n) with the ligand concentration taken outside the boundary; response is E = E_max·occ/(occ + occ_50) where amplification can make E maximal at submaximal occupancy (receptor reserve, BCSO:0557). Competitive antagonism shifts the agonist curve rightward by the dose ratio DR = 1 + [B]/K_B without lowering E_max. Desensitization is a time-dependent scaling of E_max: E_max(t) = E_max,0·(1 − d·(1 − exp(−t_exposure/tau_desens))). The offset of effect after stopping an infusion follows the ligand's elimination, C(t) = C_0·exp(−t/tau_el).

## 16. Parameters and ranges
- plasma half-life of infused noradrenaline | t_half_NE | about 2 to 3 | min | [S2, high]
- labelled initial infusion rate of noradrenaline (US prescribing information) | R_NE_label_init | 8 to 12 | microgram per minute | [S5, high]
- labelled maintenance infusion rate of noradrenaline (US prescribing information) | R_NE_label_maint | 2 to 4 | microgram per minute | [S5, high]
- weight-based noradrenaline infusion range in common critical-care practice (not the label) | R_NE_weight | 0.01 to 1 | microgram per kg per minute | [authoring judgment]
- initial mean arterial pressure target for vasopressor titration in septic shock | MAP_target | 65 | mmHg | [S3, high]
- time constant of homologous G-protein-coupled receptor desensitization under continuous agonist | tau_desens | minutes | min | [S2, high]
- Hill coefficient for a simple one-site surface receptor | n_H | 1 | dimensionless | [S2, high]
- competitive antagonist dose-ratio shift | DR | 1 + [B]/K_B | dimensionless | [S2, high]

## 17. Computational realization
A `SurfaceReceptor` record `{type, family, bearer, K_d, density, coupling, regulation_state, onset, offset}` with an occupancy-to-effect function and a desensitization state variable. RT03 resolves the receptor against the profile vocabulary; RT04 refuses an affinity, dose or rate without a unit (A42) and refuses to mix a weight-based rate with a fixed rate without the weight; RT05 refuses an action claim where the receiver does not express the receptor, and refuses attributing nonresponse to dose when a declared antagonist occupies the same receptor; RT07 writes the titration interval from `onset`; RT11 tracks cumulative agonist exposure so a rising requirement can be flagged as possible desensitization rather than only as deterioration. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. The class is where target engagement is judged, so it supplies evidence for P018 MechanismMatched: the BCSOR:126 link to Mechanism hypothesis BCSO:0114 is the explicit path from a diagnosed mechanism (inadequate vascular tone) to an action (alpha-1 agonism). It also triggers P017 ReassessmentRequired, since nonresponse at an adequate exposure points to receptor blockade or desensitization rather than to underdosing.

## 19. Executable check
`validate_surface_receptor(r, agent, claim)` checks boundary location, a declared coupling pathway, an affinity with a unit, and that the receiver expresses the receptor. It refuses a receptor whose transduction is declared as transcriptional (that is BCSO:0662), refuses an action claim at a receptor the declared receiver does not express, refuses a nonresponse-to-dose attribution when a competitive antagonist at the same receptor is declared, refuses an infusion rate without a unit or without the weight when the unit is weight-based, and refuses an expected onset of hours for a receptor whose declared onset is seconds.

## 20. Falsifier
If a selective antagonist at the declared receptor, at a concentration verified to produce near-complete occupancy, did not shift the agonist's concentration-response curve, the response was not mediated by that receptor. If the effect of a declared surface-receptor agonist persisted for hours after the ligand was cleared, with no transcriptional step, the reversibility clause of the definition would be wrong for that receptor.

## 21. Competency questions
- Is this effect titratable, and how fast does it appear and disappear?
- Is an inadequate response explained by dose, by blockade or by desensitization of this receptor?
- Does this receiver express the receptor the plan assumes?

## 22. Axiom bindings
- A01 Contextualized identity: the receptor is declared with its bearer and coupling.
- A02 State-time binding: occupancy, desensitization and regulation state are time-indexed.
- A34 Semantic determinacy: receptor family, coupling and the units of affinity, density and rate are declared.
- A42 Measurement determinacy: affinity, density, dose and infusion rate carry quantity kind, value and unit.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; autonomic nervous system and circulatory shock chapters; edition and page to confirm.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics, adrenergic agonists and adrenergic antagonists chapters; edition and page to confirm.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: IUPHAR/BPS Guide to Pharmacology, adrenoceptor and vasopressin receptor family entries, https://www.guidetopharmacology.org.
- S5: Norepinephrine bitartrate injection, US prescribing information, dosage and administration section, DailyMed, https://dailymed.nlm.nih.gov (label version to confirm).

## 24. Known gaps and limitations
The definition's "rapid" covers three families whose speeds differ by three orders of magnitude (milliseconds for ligand-gated ion channels, seconds for G-protein-coupled receptors, minutes for enzyme-linked receptors such as the insulin receptor), so onset must be declared per instance rather than inherited; "usually reversible" likewise needs the irreversible-antagonism exception declared. The split from BCSO:0662 Intracellular receptor is by location, but a molecule such as cortisol acts at both, and the release has no class for that fact at the ligand level. The parent BCSO:0635 Receptor inherits the Sensor reading its own record flags. Release finding on relations: BCSOR:126 counteracts was used toward Mechanism hypothesis BCSO:0114 as the Tier 1 gate instructs, but its stated domain is "mechanism of action, intervention or agent", and a receptor is none of those; the honest subject of the counteraction is the agonism at this receptor (a mechanism of action, BCSO:0524), so the link here is one step loose and the lead may prefer it on BCSO:0524 instead. Dose finding, as the gate asked: the weight-based noradrenaline range is marked [authoring judgment] and the labelled fixed rates are given separately, with distinct symbols, so a case test cannot silently mix them.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
