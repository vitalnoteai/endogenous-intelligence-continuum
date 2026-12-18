---
id: BCSO:0650
label: Second messenger
module: M22
parent: BCSO:0637
constraints: A01, A02, A37
predicates: none
links:
  - BCSOR:001 BCSO:0636 | part of: second messenger production and decay is a stage within signal transduction
  - BCSOR:105 BCSO:0519 | triggered by: receptor binding initiates production of the second messenger
  - BCSOR:025 BCSO:0651 | second messenger production contributes to amplification across transduction stages
  - BCSOR:121 BCSO:0032 | modulates: second messengers act by changing the activity of the receiver's effector machinery
---
# BCSO:0650 Second messenger

## 1. Identity
ID BCSO:0650, label Second messenger, module M22 Signalling & Neuromodulation, parent BCSO:0637 Signalling messenger (RC-3.0 draft addition, Tier 2).
Definition: "An internal signalling entity whose level changes in response to target activation and relays the signal to downstream effectors."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A material entity (small molecule or ion) bearing a messenger role inside the receiver. Parent Signalling messenger BCSO:0637 fits, with the qualification that the parent's definition speaks of release by an emitter to receivers, while a second messenger acts within one unit. [authoring judgment]

## 3. Scope and distinctions
Instances: cyclic AMP, cyclic GMP, inositol trisphosphate, diacylglycerol, intracellular calcium.
- Signalling messenger BCSO:0637 (parent), used as first messenger: crosses between units.
- Receptor BCSO:0635: the entity that recognises the first messenger; the second messenger is produced downstream of it.
- Signal transduction BCSO:0636: the process; the second messenger is an entity within it.

## 4. Necessary conditions
- Its level changes as a consequence of target activation.
- It acts on downstream effectors within the same unit.
- It is removed or degraded, so the signal can end.

## 5. Required attributes
- `molecule`, `upstream target_ref`, `effectors`, `concentration` with unit, `production and degradation enzymes`, `time` (A02), `scale` (A37, within-unit).

## 6. Connections
- is_a BCSO:0637 Signalling messenger (parent).
- part of (BCSOR:001) BCSO:0636 Signal transduction: the second messenger stage of the cascade.
- triggered by (BCSOR:105) BCSO:0519 Binding: agonist binding to the receptor starts production.
- contributes to (BCSOR:025) BCSO:0651 Signal amplification: one activated receptor yields many second messenger molecules.
- modulates (BCSOR:121) BCSO:0032 Effector: cyclic AMP acting through protein kinase A changes effector activity.

## 7. Domain profile bindings
Second messengers are coded as chemical entities in ChEBI and their pathways in Gene Ontology; a molecular-biology profile reuses those identifiers rather than minting BCSO children (A27) [S3, moderate].

## 8. Physiological exemplar
Beta-1 adrenoceptor activation in cardiac myocytes couples through Gs to adenylyl cyclase, raising cyclic AMP, which activates protein kinase A and increases calcium entry and contractility; alpha-1 activation in vascular smooth muscle couples through Gq to phospholipase C, raising inositol trisphosphate and releasing stored calcium, producing contraction [S1, high] [S2, high]. In haemorrhagic shock these two cascades carry the inotropic and vasoconstrictor arms of the sympathetic response and of infused noradrenaline [S1, high].

## 9. Failure and pathophysiology
Receptor uncoupling reduces second messenger production despite occupancy; depleted substrate or acidosis impairs the cascade; excessive phosphodiesterase activity shortens the signal [S2, high]. Reasoning fails when non-response downstream of an intact receptor is attributed to the receptor rather than to transduction [authoring judgment].

## 10. Observables and measurement
Not measured clinically; in research, cyclic nucleotide concentrations by immunoassay or mass spectrometry, and intracellular calcium by fluorescent indicators (nanomolar range) [S2, moderate]. Clinically, only the downstream response is observable, which is why transduction failures are inferred rather than measured (A03) [authoring judgment].

## 11. Temporal behaviour
Cyclic nucleotide and calcium transients rise and fall within seconds; the removal enzymes (phosphodiesterases, pumps) set the duration and the ability to encode fast events [S2, high].

## 12. Clinical reasoning use
Question: can the response be produced downstream of a blocked or desensitized receptor? This is the rationale for using a phosphodiesterase inhibitor or calcium sensitiser when beta-receptors are blocked or uncoupled [S2, high].

## 13. Intervention and pharmacological evidence
Phosphodiesterase-3 inhibitors such as milrinone raise cyclic AMP downstream of the beta-adrenoceptor and so produce inotropy in the presence of beta-blockade, at the cost of vasodilatation [Evidence: mechanistic] [S2, high]. Glucagon acts through its own Gs-coupled receptor and is used in beta-blocker poisoning as recommended by poisoning management guidance [Evidence: expert consensus] [S4, moderate].

## 14. Non-biological realization
An internal bus variable written by a handler and read by several downstream modules, with a decay or reset that bounds its lifetime [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
d[M2]/dt = k_prod·occ(c) − k_deg·[M2], with downstream effect E = f([M2]); amplification per stage is the ratio of molecules produced to targets activated, k_prod/k_deg per activated target at steady state. [authoring judgment]

## 16. Parameters and ranges
- resting cytosolic free calcium concentration | Ca_rest | about 100 | nmol/L | [S1, high]
- time scale of cyclic nucleotide and calcium transients | tau_M2 | seconds | s | [S2, moderate]

## 17. Computational realization
An internal state variable per receiver `{molecule, level, producers, degraders}` between the receptor and the effector. RT05 refuses attributing non-response to the receptor when a transduction-level block is declared, and refuses a cascade with no removal mechanism; RT07 uses the cascade to find a bypass target downstream of a blocked receptor. [authoring judgment]

## 18. Predicate roles
No predicate names Second messenger in its source basis. A bypass acting downstream of a blocked receptor is how P018 MechanismMatched can hold when the primary receptor is occupied by an antagonist [S5, high]. [authoring judgment]

## 19. Executable check
`validate_second_messenger(m)` refuses an entity with no upstream target or no downstream effector, refuses one with no removal mechanism, and refuses a claim that it crosses between units (that would make it a first messenger).

## 20. Falsifier
If blocking production of the declared second messenger left the receiver's response to the first messenger intact, the response is not relayed by that second messenger.

## 21. Competency questions
- Which internal messenger relays this receptor's signal, and what removes it?
- Is there a target downstream of a blocked receptor that produces the same response?

## 22. Axiom bindings
- A01 Contextualized identity: the messenger is declared with its receiver and cascade.
- A02 State-time binding: levels are transient and time indexed.
- A37 Multi-scale consistency: a molecular cascade claim is linked to the organ-level response through an explicit chain.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; cell signalling, cardiac muscle and smooth muscle chapters; edition and page to confirm.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and therapy of heart failure chapters; edition and page to confirm.
- S3: ChEBI, EMBL-EBI, https://www.ebi.ac.uk/chebi, and Gene Ontology, http://geneontology.org; specific identifiers to confirm per profile.
- S4: Graudins A, Lee HM, Druda D, 2016, Calcium channel antagonist and beta-blocker overdose: antidotes and adjunct therapies, British Journal of Clinical Pharmacology 81(3):453 to 461.
- S5: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P018.

## 24. Known gaps and limitations
The parent Signalling messenger is defined by release from an emitter to receivers bearing a matching receptor, which a within-unit second messenger does not satisfy; the subsumption works only if "emitter" and "receiver" are read at sub-unit scale. Calcium is both a second messenger and a carrier of other functions, so class membership is per role.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
