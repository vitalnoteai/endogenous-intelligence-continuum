---
id: BCSO:0565
label: Intrinsic efficacy
module: M20
parent: BCSO:0521
constraints: A01, A34, A50, A53
predicates: none
links:
  - BCSOR:018 BCSO:0548 | constrained by: the quantity is stimulus per occupied target, so it is defined only against a measured occupancy
  - BCSOR:025 BCSO:0564 | contributes to: together with receptor density and amplification it produces the system-bound intrinsic activity
  - BCSOR:097 BCSO:0571 | coupled to: the transducer ratio is this quantity multiplied by receptor density and divided by the coupling constant
  - BCSOR:005 BCSO:0636 | realized in signal transduction, where the stimulus per occupied target becomes a state change
  - BCSOR:112 BCSO:0542 | tested by: partial irreversible inactivation of targets is the classical method that isolates it from affinity
---
# BCSO:0565 Intrinsic efficacy

## 1. Identity
ID BCSO:0565, label Intrinsic efficacy, module M20 Pharmacodynamics & Modulation, release parent BCSO:0521 Efficacy.
Release definition (RC-3.0 draft, Tier 3): "Efficacy as a system-independent property of a ligand-target pair: the stimulus generated per occupied target (Furchgott)."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A disposition of a ligand-target pair, inherited from Efficacy BCSO:0521, with the system term divided out: it is the per-target quantity that remains when receptor number and downstream gain are removed. The parent fits, and the subclass relation is the whole point of the class. [authoring judgment]

## 3. Scope and distinctions
An instance is one ligand at one target on one pathway, with a value independent of the preparation it was measured in: the per-receptor stimulus of noradrenaline at alpha-1 adrenoceptors, or of a partial agonist at beta-1 [S1, high] [S2, high].
- Efficacy BCSO:0521: the genus, which is observable only through a response and therefore partly a property of the measuring system. This class is the quotient that removes that dependence.
- Intrinsic activity BCSO:0564: the system-bound ratio alpha. The relation is quantitative, not terminological: alpha rises towards 1 with receptor density while intrinsic efficacy stays fixed, so the two separate exactly where transport matters.
- Stimulus-response coupling efficiency BCSO:0571: the system term tau = R_total·epsilon/K_E. Intrinsic efficacy is epsilon; tau is epsilon with the system multiplied back in.
- Affinity BCSO:0516: how much binds. Intrinsic efficacy is what each bound complex does, and the Furchgott method exists precisely because the two cannot be separated from a response curve alone.
- Receptor reserve BCSO:0557: a system quality that high intrinsic efficacy helps create, not a property of the pair.
- Potency BCSO:0530: a composite of affinity, this quantity and amplification; reading potency back as intrinsic efficacy is the error the class prevents.
- The names in the literature differ: Stephenson's e, Furchgott's epsilon, and the "intrinsic efficacy" of later usage are the same idea with different normalisations, and a record must say which it holds [S3, high] [S4, moderate].

## 4. Necessary conditions
- A measured or model-identified occupancy, since the quantity is a ratio to it. Remove occupancy and only a response remains, which is not this class.
- A method that removes the system term: irreversible partial inactivation, comparison across systems of known receptor density, or an operational model fit with tau and K_D separated.
- A single declared pathway, because a biased ligand has different per-target stimulus on different pathways at the same target.
- A declared transport claim whenever the value is used in a system other than the one it was measured in (A50).

## 5. Required attributes
- `ligand_ref`, `target_ref`, `pathway`, `epsilon` or `e` with the normalisation named, `method`, `reference_system_ref` where measured, `K_D` used in the separation, `uncertainty`, `transport_assumption` where applied elsewhere, `source_ref`.

## 6. Connections
- is_a BCSO:0521 Efficacy (release parent).
- constrained by (BCSOR:018) BCSO:0548 Occupancy: the quantity is stimulus per occupied target, so an occupancy estimate bounds what can be said about it.
- contributes to (BCSOR:025) BCSO:0564 Intrinsic activity: alpha is this quantity filtered through receptor density and coupling, which is why alpha varies while this does not.
- coupled to (BCSOR:097) BCSO:0571 Stimulus-response coupling efficiency: tau = R_total·epsilon/K_E, so the two classes are the ligand side and the system side of one product.
- realized in (BCSOR:005) BCSO:0636 Signal transduction: the stimulus per occupied target is realised as the state change transduction carries.
- tested by (BCSOR:112) BCSO:0542 Irreversible antagonism: the Furchgott method uses partial irreversible inactivation to separate this quantity from affinity, so an antagonism class is the test instrument for an efficacy class.
- Incoming: Efficacy BCSO:0521 and Receptor reserve BCSO:0557 name this class as a wanted link in their field 24; Modulation BCSO:0525 and Partial agonist BCSO:0528 depend on the distinction it draws.

## 7. Domain profile bindings
Not warranted: no clinical or standards vocabulary carries a code for a per-target stimulus constant of a ligand-target pair. [authoring judgment]

## 8. Physiological exemplar
Alpha-1 adrenoceptor agonism in vascular smooth muscle. The classical experiment partially and irreversibly inactivates the receptor population with a haloalkylamine and compares the concentrations of agonist producing equal responses before and after; the double-reciprocal plot of those paired concentrations yields the agonist's dissociation constant and, with it, the per-receptor stimulus, which is the quantity the response curve alone cannot give [S4, moderate] [S1, high]. The clinical use in the shock exemplar is transport: a per-receptor stimulus measured in one vascular preparation can be carried, with an explicit assumption, to a bed with a different receptor density, whereas an intrinsic activity measured there cannot; this is what allows a prediction that the same agent will behave differently in a high-reserve and a low-reserve bed while remaining the same agent [S1, high] [S5, high] [authoring judgment].

## 9. Failure and pathophysiology
Separation failure: without an independent occupancy or an inactivation experiment, tau and K_D are not individually identifiable from a single response curve, so a reported intrinsic efficacy may be a model artefact of a fit that had no information about either [S5, high]. Normalisation failure: Stephenson's e, Furchgott's epsilon and relative measures are not interchangeable, and values from different normalisations cannot be compared or pooled [S3, high]. Transport failure: the class is defined as system-independent, but that independence holds only for the transduction step it was derived under; a target that signals through more than one pathway with different coupling returns a different per-target stimulus on each, so transport across pathways is not licensed even where transport across tissues is (A50) [S6, moderate]. Biologically, the quantity changes when the target itself changes: receptor mutation, splice variation or subunit composition make it a property of a pair, and a changed target is a different pair.

## 10. Observables and measurement
Not measured directly. Estimated by the Furchgott irreversible-inactivation method, which returns K_D and from it the per-receptor stimulus; by fitting the operational model to data rich enough to separate tau from K_D; or by comparing one ligand across systems of known receptor density. Units are system-normalised and dimensionless under most conventions, which is itself a source of confusion [S4, moderate] [S5, high] [S3, high]. Limits: every method is model-dependent; the inactivation method assumes the inactivation is random with respect to the agonist's binding and that coupling is unchanged by it; and no method gives an absolute value, only one on a declared scale [S4, moderate].

## 11. Temporal behaviour
As a disposition of a pair, it has no time course; what varies with time is the system term it is multiplied by. Receptor regulation over minutes to days changes R_total and so tau, while the per-target stimulus is unchanged, and that difference in temporal behaviour is the practical signature separating this class from Intrinsic activity BCSO:0564 [S1, high].

## 12. Clinical reasoning use
Question: can what is known about this agent at this target be carried to another tissue, patient or preparation? Only the system-independent part transports, and this class is that part. The error from ignoring it is to transport the wrong quantity: to carry a cell-line intrinsic activity or an EC50 into a patient's vascular bed as though either were a property of the drug, and so to predict the wrong ceiling and the wrong operating concentration [S1, high] [S5, high].

## 13. Intervention and pharmacological evidence
The operational separation of ligand-side from system-side parameters is the basis for predicting that one agent behaves as a full agonist in a high-reserve tissue and as an antagonist in a low-reserve one, which is the standard account used when selecting between agents at a shared target [Evidence: mechanistic] [S5, high] [S1, high]. The Furchgott inactivation method remains the reference experimental basis for the quantity and is mechanistic rather than clinical evidence [Evidence: mechanistic] [S4, moderate].

## 14. Non-biological realization
The per-unit signal strength of a steering input, independent of the host model's amplification: the effect one unit of a control vector or adapter has per unit of its application, measured so that it can be carried between deployments with different gains, as against the end-to-end effect measured on one deployment. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Stephenson: stimulus S = e·f_occ with f_occ = [A]/(K_D + [A]), and response E = f(S) with f unknown and monotone, so e is the stimulus per unit occupancy. Furchgott: epsilon = e/R_total, separating the per-receptor quantity from receptor number. Operational model: tau = R_total·epsilon/K_E, where K_E is the concentration of occupied-target complexes giving half-maximal response, so E = E_max·tau·[A]/(K_D + [A](1 + tau)); here epsilon is the ligand-side factor and R_total/K_E is the system-side factor. The Furchgott method solves for K_D from paired equi-effective concentrations before and after partial irreversible inactivation, 1/[A] = (1/[A']) ·(1/q) + (1 - q)/(q·K_D), where q is the fraction of receptors remaining active, and the per-receptor stimulus follows [S3, high] [S4, moderate] [S5, high].

## 16. Parameters and ranges
- intrinsic efficacy, the per-occupied-target stimulus of the ligand-target pair | epsilon | pair-specific on the declared normalisation; large for a full agonist, small and non-zero for a partial agonist, zero for a neutral antagonist, negative for an inverse agonist in a constitutively active system | dimensionless | [S3, high]
- transducer ratio into which it enters with receptor density | tau | R_total·epsilon/K_E | dimensionless | [S5, high]
- agonist dissociation constant recovered alongside it by the inactivation method | K_D | per ligand-target pair, in concentration units | mol/L | [S4, moderate]
- fraction of functional targets remaining after partial irreversible inactivation, the experimental variable of that method | q | 0 to 1 | dimensionless | [S4, moderate]
- intrinsic activity it produces once the system is multiplied back in | alpha | rises towards 1 as receptor density rises with epsilon unchanged | dimensionless | [S5, high]
- half-maximal effective concentration implied by the pair in a system with reserve | EC50 | K_D/(1 + tau) | mol/L | [S5, high]

## 17. Computational realization
An `IntrinsicEfficacy` record `{ligand_ref, target_ref, pathway, epsilon, normalisation, method, K_D, uncertainty, reference_system_ref}` attached to the pair and marked transportable with conditions. RT04 (type and unit checker) enforces the declared normalisation and dimensionless status (A34); RT05 (semantic validator) refuses a value whose derivation did not separate it from affinity, refuses to pool values across normalisations, and requires a transport assumption record whenever the value is used outside its reference system (A50, A53); RT07 (plan composer) multiplies it by the target system's receptor density estimate to predict tau rather than reusing a stored alpha; RT11 (monitor) attributes a changed response at constant exposure to the system term and not to this quantity unless the target itself is believed to have changed. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class is the quantity P012 MappingEntitled needs when pharmacodynamic knowledge is carried between systems or domains, since it is the part that transports; and it supports P018 MechanismMatched, where the sign of the per-target stimulus distinguishes activation, blockade and inverse agonism independently of the system the match is made in [S7, high].

## 19. Executable check
`intrinsic_efficacy_valid(record)` requires the pair, the pathway, the value with its normalisation and uncertainty, and a method that separates it from affinity. It refuses a value derived from a single response curve with no occupancy information or inactivation step; refuses to compare or pool values across different normalisations; refuses use outside the reference system without a declared transport assumption; and refuses transport across pathways at the same target.

## 20. Falsifier
If a ligand's per-target stimulus, derived by the inactivation method in several preparations with very different receptor densities, varied systematically with density, the system-independence the definition claims would be false for that pair. At class level: if partial irreversible inactivation never yielded a dissociation constant consistent with an independently measured binding constant, the method underlying the class would not support it.

## 21. Competency questions
- Which part of what is known about this agent at this target can be carried to another tissue or patient?
- Is a changed response at constant exposure due to the ligand or to the system?
- Does this agent generate a positive, zero or negative stimulus per occupied target on the pathway in question?

## 22. Axiom bindings
- A01 Contextualized identity: even a transportable quantity inherits the pathway and normalisation it was defined under.
- A34 Semantic determinacy: the normalisation and value domain must be declared, since several incompatible conventions share the name.
- A50 Transportability burden: using the value in another system is a transport claim and must declare its assumptions.
- A53 Scale binding: system-independence holds for the transduction step it was derived under, not across scales or pathways.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act and on receptor theory (chapter and page to confirm); not opened in this session.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter (edition and page to confirm); not opened in this session.
- S3: Stephenson RP, 1956, A modification of receptor theory, British Journal of Pharmacology and Chemotherapy 11(4):379 to 393.
- S4: Furchgott RF, 1966, The use of beta-haloalkylamines in the differentiation of receptors and in the determination of dissociation constants of receptor-agonist complexes, Advances in Drug Research 3:21 to 55; page range not independently verified, graded moderate.
- S5: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S6: Kenakin T, 2011, Functional selectivity and biased receptor signaling, Journal of Pharmacology and Experimental Therapeutics 336(2):296 to 302; cited for pathway-dependence of per-target stimulus; pages not independently verified.
- S7: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P012 and P018.

## 24. Known gaps and limitations
Release finding: the definition calls the quantity "system-independent" without qualification, but independence holds only within the transduction step and pathway it was derived under; a biased ligand has a different per-target stimulus on each pathway at one target, so the definition overstates transportability and this record restricts it in field 9 and in the executable check. Second finding: the definition attributes the concept to Furchgott but the literature carries at least three incompatible normalisations (Stephenson's e, Furchgott's epsilon, relative measures), and nothing in the release obliges a record to say which it holds; A34 and the required attributes do that work here. Third: the class is Tier 3 while Efficacy BCSO:0521, its parent, is Tier 1, so the Tier 1 record had to state the transportable version as a wanted link and cannot link to it; the lead will add BCSOR:001 from BCSO:0521 afterwards. Fourth: BCSOR:112 tests / tested by is used for the Furchgott method with Irreversible antagonism BCSO:0542 as the instrument, which stretches a relation whose declared domain is planned processes and diagnostic tests; a relation "measured by method" would be cleaner, and no such relation exists in this release.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
