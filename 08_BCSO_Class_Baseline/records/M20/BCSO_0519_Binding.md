---
id: BCSO:0519
label: Binding
module: M20
parent: BCSO:0014
constraints: A02, A03, A34, A43
predicates: none
links:
  - BCSOR:018 BCSO:0516 | constrained by: affinity sets the equilibrium position of the association
  - BCSOR:044 BCSO:0636 | precedes: binding precedes signal transduction when the ligand has efficacy
  - BCSOR:003 BCSO:0638 | binding participates in the signalling process as its recognition step
  - BCSOR:029 BCSO:0438 | measured binding is evidence for target engagement
---
# BCSO:0519 Binding

## 1. Identity
ID BCSO:0519, label Binding, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0014 Process.
Frozen definition: "Reversible or irreversible association of two entities at a defined site, governed by affinity and producing a complex whose fraction is occupancy."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A process: a temporally extended occurrence with two participants and a product (the complex). Parent Process BCSO:0014 fits. The state it leaves behind, occupancy, is a quality and is a separate class. [authoring judgment]

## 3. Scope and distinctions
An instance is the association of a named ligand with a named site on a named target in a declared system over a declared interval: noradrenaline associating with vascular alpha-1 adrenoceptors during an infusion, metoprolol associating with cardiac beta-1 adrenoceptors, an antibody associating with its epitope.
- Affinity BCSO:0516: the disposition that governs the process, not the process.
- Signal transduction BCSO:0636: what follows binding in the receiver; binding alone produces no state change in the target's downstream machinery unless the ligand has efficacy [S1, high].
- Modulation BCSO:0525: binding is usually its first step, but a modulation claim is about a function's gain or threshold, not about an association.
- Chemical reaction (not a BCSO class here): binding does not change covalent structure of either partner, except in the irreversible covalent case, which the definition admits and which is better treated with rate constants than with KD.
- Non-specific partition into lipid: not saturable, not site-defined, excluded.

## 4. Necessary conditions
- Two participants, one of which bears a defined site. Remove the site and the process is not binding in this sense.
- Saturability: a finite number of sites, so occupancy has a ceiling.
- A governing affinity or, for irreversible association, declared rate constants.
- A declared interval, because association and dissociation take time (A02).

## 5. Required attributes
- `ligand_ref`, `target_ref`, `site_ref`, `affinity_ref` or `k_on`/`k_off`, `occupancy` with its time index, `reversibility`, `system_ref` (which preparation or patient), `competitors[]` naming other ligands at the same site.

## 6. Connections
- is_a BCSO:0014 Process (frozen parent).
- constrained by (BCSOR:018) BCSO:0516 Affinity: KD fixes the concentration at which half the sites are occupied.
- precedes (BCSOR:044) BCSO:0636 Signal transduction: in receptor systems the association step comes before the conversion of recognition into an internal state change.
- participates in (BCSOR:003) BCSO:0638 Signalling process: binding is the recognition step of emitter-messenger-receiver signalling.
- evidence for (BCSOR:029) BCSO:0438 Target engagement: occupancy measurement is the direct evidence that an agent reached and acted on its target.
- Incoming: Ligand BCSO:0523 participates in it; Mechanism of action BCSO:0524 has it as a part; Modulation BCSO:0525 is mediated by it.

## 7. Domain profile bindings
Not warranted: binding is a molecular-scale process with no clean code in clinical terminologies; GO molecular function terms describe binding activities of gene products, not instances of this process in a patient. [authoring judgment]

## 8. Physiological exemplar
A patient in septic shock on a noradrenaline infusion titrated to a mean arterial pressure of 65 mmHg [S2, high]: at vascular alpha-1 adrenoceptors, infused and endogenous noradrenaline associate with the same sites, and the occupied fraction at any moment follows the local concentration relative to KD [S1, high] [S3, high]. If the same patient takes chronic metoprolol, cardiac beta-1 sites are partly occupied by the antagonist, so the beta-1 component of the infusion's action is competitively reduced and the heart-rate response is blunted [S1, high] [S4, moderate].

## 9. Failure and pathophysiology
Binding fails as a step when sites are absent or altered: receptor downregulation and uncoupling after sustained agonist exposure reduce the number of productive complexes, one mechanism of vasopressor tachyphylaxis [S1, high]. It fails pathologically when it is too persistent: irreversible or very slowly dissociating association removes functional targets until resynthesis, so the effect outlasts measurable exposure [S1, high]. The reasoning failure is to treat occupancy as effect; in systems with receptor reserve a maximal response occurs at well under full occupancy, and in systems with spare capacity removed, full occupancy may give little response [S3, high].

## 10. Observables and measurement
Observable: occupied fraction, or bound concentration. Unit: dimensionless 0 to 1, or mol/L. Procedures: saturation and competition radioligand binding in vitro, surface plasmon resonance for kinetics, receptor occupancy imaging in accessible organs. Limits: in a shocked patient at the bedside none of these is available, so occupancy is inferred from a measured or modelled concentration plus a published KD, and the inference carries both exposure and affinity uncertainty [S3, high] [authoring judgment].

## 11. Temporal behaviour
Approach to equilibrium has a time constant 1/(k_on[L] + k_off); for small-molecule binding at the concentrations used clinically this is typically seconds or less, so binding is fast relative to infusion titration and to the minutes-scale haemodynamic response [S3, high]. Dissociation half-time governs offset: for a reversible agent, offset follows exposure; for a slowly dissociating or covalent agent, offset follows target resynthesis, which takes hours to days [S1, high].

## 12. Clinical reasoning use
Question: did the agent reach and occupy its target, and is the target still there to be occupied? This separates three different reasons for a failed intervention: it never arrived (exposure), it arrived and bound but produced nothing (efficacy or downstream block), or the target population has changed (downregulation, irreversible loss). Failure attribution BCSO:0436 depends on being able to ask them separately [S1, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Competition at a shared site is the basis of competitive antagonism and of its reversal by raising agonist concentration, which is why vasopressor requirements can be higher in a beta-blocked or alpha-blocked patient [Evidence: mechanistic] [S1, high] [S4, moderate]. Target engagement evidence is used in drug development to decide whether a negative outcome refutes the mechanism or only the exposure achieved [Evidence: expert consensus] [S5, moderate].

## 14. Non-biological realization
Key-query matching in an attention layer, or content-addressable lookup that claims a slot: the association makes the pairing, and a separate value path decides what the pairing produces. Mapping kind: heuristic; TM0. [authoring judgment]

## 15. Mathematical representation
L + R ⇌ LR with rate d[LR]/dt = k_on[L][R] - k_off[LR]. At equilibrium, occupancy f_occ = [L]/([L] + KD) with KD = k_off/k_on. With a competitor B at the same site, f_occ,L = ([L]/KD)/(1 + [L]/KD + [B]/KB). For irreversible association, d[R_free]/dt = -k_inact[B][R_free]/(KB + [B]) and recovery depends on target resynthesis rate rather than on dissociation [S3, high] [S6, high].

## 16. Parameters and ranges
- occupied fraction | f_occ | 0 to 1 | dimensionless | [S3, high]
- association rate constant | k_on | ligand-specific, commonly 10^4 to 10^9 | L/(mol·s) | [S3, high]
- dissociation rate constant | k_off | ligand-specific; k_off/k_on = K_D | 1/s | [S3, high]
- equilibrium dissociation constant governing the process | K_D | per ligand-target pair, in concentration units | mol/L | [S3, high]
- competitor dissociation constant used in the competitive-occupancy equation | K_B | per antagonist-target pair | mol/L | [S6, high]
- noradrenaline infusion rate range over which occupancy is titrated in shock (weight-based bedside range from common practice, not stated on the US label, which doses 8 to 12 then 2 to 4 microgram/min) | D_NA | 0.01 to 1 | microgram/kg/min | [authoring judgment]

## 17. Computational realization
A `Binding` process instance `{ligand_ref, target_ref, site_ref, system_ref, t_start, t_end, occupancy_series, competitors[]}`, computed by the occupancy block from exposure and affinity rather than observed. RT04 (type and unit checker) enforces that concentration and KD share units before the ratio is formed (A43); RT05 (semantic validator) refuses an occupancy value with no time index (A02) and refuses to treat computed occupancy as an observation (A03); RT06 (event-sourced state store) keeps the occupancy series alongside the exposure series so the two can be replayed together; RT11 (monitor) compares predicted occupancy with observed response and raises the attribution question when they diverge. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. Binding supplies the target-engagement term that P018 MechanismMatched relies on when the maintained mechanism is a molecular one, and a computed, never-observed occupancy must be labelled as such so that P006 EvidenceSufficient does not treat a model output as measurement [S8, high].

## 19. Executable check
`occupancy(concentration, K_D, competitors)` returns a fraction with its provenance (measured or computed). It refuses to return a value when KD or the concentration is missing, returning UNKNOWN; refuses to combine a concentration in ng/mL with a KD in nmol/L without a declared molar-mass conversion; refuses to report occupancy above 1; and refuses to label a computed occupancy as target engagement evidence without a declared model and its uncertainty.

## 20. Falsifier
If a labelled competitor showed no displaceable binding at the named site under the declared conditions, no binding process is occurring there. A system-level falsifier: if removing the named site (genetic knockout or irreversible blockade) left the attributed effect unchanged, the effect does not begin with binding at that site.

## 21. Competency questions
- What fraction of this target is occupied at the current exposure, and by which ligands?
- Is a failed response explained by absent binding, absent efficacy, or a changed target population?
- How fast will occupancy fall when the infusion stops, and does that match the observed offset?

## 22. Axiom bindings
- A02 State-time binding: occupancy is a time-indexed quantity; an untimed occupancy claim is incomplete.
- A03 Observation-state separation: a binding assay or an occupancy model output is not the occupancy in the patient.
- A34 Semantic determinacy: the process needs declared participants, cardinality and value domains to be validated.
- A43 Unit compatibility: concentration and KD must be in compatible units before occupancy is computed.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, drug-receptor interactions and desensitization (chapter and page to confirm); not verified online in this pass.
- S2: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S4: Baker JG, 2005, The selectivity of beta-adrenoceptor antagonists at the human beta1, beta2 and beta3 adrenoceptors, British Journal of Pharmacology 144(3):317 to 322; individual constants not independently re-verified for this record.
- S5: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter (edition and page to confirm); not verified online in this pass.
- S6: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.
- S8: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P006 and P018.

## 24. Known gaps and limitations
Release finding: the definition builds occupancy into Binding ("a complex whose fraction is occupancy") while Occupancy is a separate class, BCSO:0548, placed in Tier 2; a Tier 1 record therefore has to describe occupancy without being able to link to it. Either Occupancy should be Tier 1 or the Binding definition should stop at "complex". The front matter link list in this record should also point at Binding site BCSO:0536 rather than the whole target, but that class is Tier 2. Wanted links: BCSOR:117 BCSO:0548 Occupancy, Tier 2; BCSOR:018 BCSO:0536 Binding site, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
