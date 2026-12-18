---
id: BCSO:0635
label: Receptor
module: M22
parent: BCSO:0029
constraints: A01, A03, A34, A42
predicates: none
links:
  - BCSOR:120 BCSO:0637 | bound by: a receptor is bound by the messenger it recognises
  - BCSOR:005 BCSO:0636 | recognition at a receptor is realized in signal transduction
  - BCSOR:110 BCSO:0529 | role of: a receptor bears the pharmacological target role when a drug acts at it
  - BCSOR:117 BCSO:0516 | has quality: a receptor-ligand pair has an affinity
  - BCSOR:111 BCSO:0518 | inhibited by: an antagonist occupies the receptor without activating it
  - BCSOR:019 BCSO:0328 | perturbed by: continuous agonist exposure desensitizes the receptor
---
# BCSO:0635 Receptor

## 1. Identity
ID BCSO:0635, label Receptor, module M22 Signalling & Neuromodulation, parent BCSO:0029 Sensor (RC-3.0 draft addition, Tier 1).
Definition: "Sensor that selectively binds or recognises a specific messenger and transduces that recognition into a receiver-internal signal; determines specificity and form of response."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A material entity (usually a protein) with a sensing function; its identity in this ontology is functional, not structural. Parent Sensor BCSO:0029 fits because a receptor acquires information about the messenger environment; the added content is selectivity and transduction. [authoring judgment]

## 3. Scope and distinctions
An instance is a specific receptor type at a specific receiver: the alpha-1A adrenoceptor on arteriolar smooth muscle, the beta-1 adrenoceptor on cardiac myocytes, the V1a vasopressin receptor, the glucocorticoid receptor.
- Sensor BCSO:0029 (parent): any information-acquiring entity, including a pressure transducer, with no requirement of molecular selectivity.
- Pharmacological target BCSO:0529: the role a receptor takes when a drug acts there. Test: is an exogenous agent involved?
- Binding site: a part of the receptor, not a separate in-scope class.
- Signal transduction BCSO:0636: the process the receptor starts; the receptor is the entity.
- Ligand BCSO:0523: the counterpart role on the other side of binding.

## 4. Necessary conditions
- Selective recognition: it responds to one messenger class and not to others at physiological concentrations. Remove selectivity and it is a nonspecific sensor.
- Transduction: recognition produces a receiver-internal change. Remove it and the entity is a binding protein or a carrier, not a receptor.
- A bearer: it belongs to a declared receiver (cell, tissue, module).

## 5. Required attributes
- `receptor_type` and family (for example GPCR, ion channel, nuclear receptor), `bearer_ref`, `location` (surface or intracellular).
- `affinity` (K_d or pK_i) with unit (A42), `density` (receptor number or B_max), `coupling` (which transduction pathway), `regulation_state` (desensitized, downregulated), `time` (A02).

## 6. Connections
- is_a BCSO:0029 Sensor (parent).
- bound by (BCSOR:120) BCSO:0637 Signalling messenger: noradrenaline and adrenaline bind adrenoceptors.
- realized in (BCSOR:005) BCSO:0636 Signal transduction: alpha-1 recognition is realized in Gq-PLC-IP3-calcium signalling.
- role of (BCSOR:110) BCSO:0529 Pharmacological target: the beta-1 adrenoceptor is the target of metoprolol.
- has quality (BCSOR:117) BCSO:0516 Affinity: each receptor-ligand pair has a dissociation constant.
- inhibited by (BCSOR:111) BCSO:0518 Antagonist: beta-blockade occupies beta-1 without activating it.
- perturbed by (BCSOR:019) BCSO:0328 Desensitization: sustained catecholamine exposure uncouples and internalizes adrenoceptors.

## 7. Domain profile bindings
Receptor families and individual receptors have authoritative identifiers in the IUPHAR/BPS Guide to Pharmacology and in gene and protein resources (HGNC, UniProt); a clinical profile reuses those rather than minting BCSO children per receptor (A27) [S4, high].

## 8. Physiological exemplar
In haemorrhagic shock, alpha-1 adrenoceptors on arteriolar and venous smooth muscle mediate vasoconstriction and venoconstriction, and beta-1 adrenoceptors in the heart mediate the rise in rate and contractility; noradrenaline is a potent alpha-1 and beta-1 agonist with comparatively weak beta-2 activity, which is why it raises vascular tone with modest vasodilatation [S1, high] [S2, high]. Vasopressin acts at V1a receptors on vascular smooth muscle, a pathway independent of adrenoceptors, which is why it still works when adrenergic responsiveness falls [S2, moderate] [S3, high].

## 9. Failure and pathophysiology
Receptor-level failures are loss of number (downregulation), loss of coupling (desensitization through GRK phosphorylation and arrestin binding), blockade, and mutation [S2, high]. In prolonged shock with high catecholamine exposure, adrenergic responsiveness falls, which is a receiver-level cause of apparent vasopressor resistance distinct from inadequate dose [S2, moderate]. Cortisol deficiency reduces the response without changing receptor number, a permissive failure often misread as receptor failure [S1, moderate].

## 10. Observables and measurement
Receptors are not routinely measured in clinical care; their state is inferred from the concentration-response relationship (a rightward shift suggests reduced affinity or competition, a lowered maximum suggests fewer or uncoupled receptors) [S2, high]. In research, density (B_max, fmol per mg protein) and affinity (K_d, nmol/L) come from radioligand binding [S2, moderate]. Inferring receptor state from response alone conflates receptor, transduction and effector (A03). [authoring judgment]

## 11. Temporal behaviour
Binding equilibrium is reached in seconds; homologous desensitization of G-protein-coupled receptors develops within minutes of continuous agonist exposure; downregulation by internalization and reduced synthesis takes hours to days; recovery after agonist withdrawal takes hours to days, which is the basis of withdrawal supersensitivity after chronic beta-blockade [S2, high].

## 12. Clinical reasoning use
Question: is an inadequate response caused by too little messenger, by the receptor (blocked, desensitized, downregulated), or by downstream transduction? The error from ignoring the class is escalating dose into a desensitized or blocked receptor rather than switching to a different receptor pathway; in a patient on chronic beta-blockade, the blunted heart-rate rise is receptor blockade, not an absence of shock [S1, high] [S2, high].

## 13. Intervention and pharmacological evidence
Beta-blockers occupy beta-1 adrenoceptors competitively and blunt the heart-rate response to endogenous catecholamines, so tachycardia and shock index underestimate blood loss in a beta-blocked patient [Evidence: mechanistic] [S2, high]. Adding vasopressin, which acts at V1a rather than adrenoceptors, reduces noradrenaline requirement in septic shock and is recommended as a second-line vasopressor [Evidence: guideline] [S3, high]. Low-dose hydrocortisone is suggested in septic shock with ongoing vasopressor requirement, consistent with a permissive role of glucocorticoid signalling in adrenergic vasoconstriction [Evidence: guideline] [S3, high].

## 14. Non-biological realization
A subscription filter with a handler: the component that matches a message type and converts it into an internal parameter change, where selectivity is the subscription predicate and transduction is the handler [authoring judgment]. Mapping kind: functional; TM0. Occupancy, saturation and desensitization have counterparts only where the handler has finite capacity or rate-limits repeat messages, which a profile must state.

## 15. Mathematical representation
Occupancy at equilibrium follows the Hill-Langmuir relation occ = [L]^n / ([L]^n + K_d^n), with n the Hill coefficient; the receiver response is E = E_max·f(occ) where f may be steeply amplifying, so a maximal response can occur at submaximal occupancy (receptor reserve). Competitive antagonism shifts the agonist curve rightward by a factor (1 + [B]/K_B) without reducing E_max (Schild relation) [S2, high].

## 16. Parameters and ranges
- Hill coefficient for a simple one-site receptor | n_H | 1 | dimensionless | [S2, high]
- competitive antagonist dose-ratio shift | DR | 1 + [B]/K_B | dimensionless | [S2, high]
- time to homologous GPCR desensitization under continuous agonist | t_desens | minutes | min | [S2, high]
- time to receptor downregulation by internalization | t_downreg | hours to days | h | [S2, moderate]
- typical radioligand affinity range for adrenoceptors | K_d | about 0.1 to 10 | nmol/L | [S2, low]

## 17. Computational realization
A `Receptor` record `{id, type, bearer, location, K_d, density, coupling, regulation_state}` plus an occupancy function. RT03 resolves the receptor type against the profile's receptor vocabulary; RT04 refuses an affinity without a unit; RT05 refuses a claim that an agent acts at a receptor the declared receiver does not express, and refuses attributing nonresponse to dose when a blockade or desensitization state is declared; RT11 tracks cumulative agonist exposure so desensitization can be flagged. [authoring judgment]

## 18. Predicate roles
No predicate names Receptor in its source basis. The receptor is where target engagement is judged, so it supplies evidence for P018 MechanismMatched (the intervention target must be linked to a maintained mechanism) and for P017 ReassessmentRequired when the receptor state explains nonresponse [S5, high]. [authoring judgment]

## 19. Executable check
`validate_receptor(r, agent)` refuses a receptor with no declared selectivity or no transduction coupling, refuses an affinity without a unit, refuses an action claim where the receiver does not express the receptor, and refuses to attribute nonresponse to inadequate dose when a declared antagonist occupies the same receptor.

## 20. Falsifier
If a selective antagonist at the declared receptor, at a concentration producing near-complete occupancy, did not shift the messenger's concentration-response curve, then the response was not mediated by that receptor and the record's assignment is wrong.

## 21. Competency questions
- Which receptor mediates this response, and does the receiver express it?
- Is the inadequate response at the level of messenger, receptor or transduction?
- Does the patient's chronic medication occupy the receptor the acute compensation needs?

## 22. Axiom bindings
- A01 Contextualized identity: a receptor is declared with its bearer and location.
- A03 Observation-state separation: receptor state is inferred from response, never identified with it.
- A34 Semantic determinacy: receptor type, affinity unit and density domain are declared for validation.
- A42 Measurement determinacy: affinity and density carry quantity kind, value and unit.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; autonomic nervous system and circulatory shock chapters; edition and page to confirm.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics, adrenergic agonists and adrenergic antagonists chapters; edition and page to confirm.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: IUPHAR/BPS Guide to Pharmacology, adrenoceptor and vasopressin receptor family entries, https://www.guidetopharmacology.org.
- S5: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P017 and P018.

## 24. Known gaps and limitations
Parent Sensor BCSO:0029 is defined as acquiring information "for regulation or decision-making", which fits a baroreceptor better than a glucocorticoid receptor that rewrites transcription; the fit is functional rather than exact. The class covers both surface and intracellular receptors whose time scales differ by orders of magnitude, which Tier 3 splits (BCSO:0662, BCSO:0667). Wanted links (Tier 2 and 3): BCSOR:001 has part a binding site class, and BCSOR:111 inhibited by BCSO:0654 Signal termination for receptor internalization. A relation "expressed by" (receptor to bearer) would be clearer than has part in the reverse direction.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
