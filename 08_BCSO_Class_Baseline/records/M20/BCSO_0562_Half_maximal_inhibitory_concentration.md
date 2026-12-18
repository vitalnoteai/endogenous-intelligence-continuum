---
id: BCSO:0562
label: Half-maximal inhibitory concentration
module: M20
parent: Information content entity
constraints: A01, A34, A42, A45
predicates: none
links:
  - BCSOR:101 BCSO:0520 | derived from: the value is read off a fitted inhibition curve, so it inherits that curve's conditions
  - BCSOR:103 BCSO:0540 | is about: the value describes one inhibitor at one target or activity under stated conditions
  - BCSOR:102 BCSO:0530 | indicator of: it is the quantity that stands in for inhibitory potency in practice
  - BCSOR:018 BCSO:0516 | constrained by: the Cheng-Prusoff relation ties the value to affinity and to the competing ligand's concentration
  - BCSOR:025 BCSO:0531 | contributes to: ratios of this value across targets are how selectivity is usually expressed
  - BCSOR:066 BCSO:0213 | the value holds only under the substrate, radioligand, assay and time conditions from which it came
---
# BCSO:0562 Half-maximal inhibitory concentration

## 1. Identity
ID BCSO:0562, label Half-maximal inhibitory concentration, module M20 Pharmacodynamics & Modulation, release parent Information content entity.
Release definition (RC-3.0 draft, Tier 3): "The concentration of an inhibitor reducing a specified response or activity by 50% under stated conditions (IC50)."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
An information content entity: a fitted parameter of a curve, not a property of a molecule. The parent fits, and the definition's "under stated conditions" is the clause that makes it one, since the same inhibitor has many IC50 values. [authoring judgment]

## 3. Scope and distinctions
An instance is one inhibitor, one measured activity or response, one assay condition and one fitted midpoint: an enzyme inhibitor's IC50 at a stated substrate concentration, or an antagonist's IC50 against a stated agonist concentration in a functional assay [S1, high] [S2, high].
- Half-maximal effective concentration BCSO:0539 (EC50): the same statistic for a stimulatory curve. The two are mirror images, with the same condition-dependence.
- Affinity BCSO:0516 and the inhibition constant Ki: the condition-independent quantity. IC50 converges on Ki only when the competing ligand's concentration is far below its own dissociation constant, which is the content of the Cheng-Prusoff correction and the single most frequent error in use of this class [S3, high].
- Potency BCSO:0530: the concept. IC50 is one operationalization of it, for inhibition.
- Antagonist BCSO:0518 and Inhibitor BCSO:0540: the entity roles the value describes.
- Competitive antagonism BCSO:0537: where the mechanism is competitive, K_B from Schild analysis is the transportable quantity and IC50 is not, because IC50 moves with agonist concentration while K_B does not.
- Median effective dose BCSO:0566 and Median toxic dose BCSO:0567: population dose statistics from quantal curves, not concentration statistics from graded curves; the "50%" means a different thing in each, and conflating them is a category error.

## 4. Necessary conditions
- A graded inhibition curve with an attained or well-constrained upper and lower plateau; without both, the midpoint is an extrapolation (A42).
- A stated competing ligand, substrate or agonist concentration, since the value scales with it. Remove it and the number is uninterpretable.
- A stated response or activity, assay system and incubation time, because slow-binding inhibitors give time-dependent values.
- A declared pre-incubation and equilibrium status (A45).

## 5. Required attributes
- `inhibitor_ref`, `target_or_activity_ref`, `IC50` with units and uncertainty, `competing_ligand_ref` and its concentration, `K_M` or `K_D` of the competing ligand, `nH`, `assay_ref`, `incubation_time`, `pre_incubation`, `mechanism` where known, `source_ref`.

## 6. Connections
- is_a Information content entity (upper level, not one of the 300).
- derived from (BCSOR:101) BCSO:0520 Concentration-response relationship: the value is a fitted parameter of that curve, and it carries the curve's conditions with it.
- is about (BCSOR:103) BCSO:0540 Inhibitor: the subject of the value is the inhibitor and the activity it reduces.
- indicator of (BCSOR:102) BCSO:0530 Potency: in practice IC50 is the reported stand-in for inhibitory potency, with all of the condition-dependence that implies.
- constrained by (BCSOR:018) BCSO:0516 Affinity: the Cheng-Prusoff relation makes IC50 a function of the inhibitor's affinity and the competing ligand's occupancy, which bounds what the value can be read back as.
- contributes to (BCSOR:025) BCSO:0531 Selectivity: selectivity is usually stated as a ratio of IC50 values, and the ratio inherits both assays' conditions.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the validity limit is the assay condition set, and outside it the value does not transport.
- Incoming: Inhibitor BCSO:0540 and Half-maximal effective concentration BCSO:0539 name this class as a wanted link in their field 24.

## 7. Domain profile bindings
Not warranted: no clinical terminology codes a fitted assay parameter, and laboratory standards code the assay rather than the constant derived from it. [authoring judgment]

## 8. Physiological exemplar
Inhibition of a metabolising enzyme by a co-administered drug, measured in human liver microsomes: the inhibitor's IC50 for a probe reaction is fitted at a stated probe substrate concentration, and the derived K_i is what is carried into an interaction prediction, because the substrate concentration in vivo differs from the assay's [S2, high] [S3, high]. In the shock exemplar the class enters on the pharmacokinetic side rather than at the adrenoceptor: catecholamine action is described with EC50 and tau, while an IC50 appears when a co-administered agent inhibits a clearance pathway and so raises exposure to an agent the patient is already receiving [S4, moderate] [authoring judgment]. On the pharmacodynamic side, a functional antagonist assay against a fixed agonist concentration yields an IC50 that falls as that agonist concentration falls, which is exactly the behaviour a bedside reader must not forget when endogenous catecholamines are rising [S1, high].

## 9. Failure and pathophysiology
Three standard failures. Uncorrected transport: an IC50 obtained at a high substrate or agonist concentration is quoted as an affinity, understating potency, sometimes by an order of magnitude; the correction exists and is not optional [S3, high]. Time dependence: for a slow-binding or covalent inhibitor, IC50 falls with pre-incubation time, so a single value without an incubation time is not a quantity at all [S5, high]. Plateau failure: where the maximum inhibition is below 100%, as with a negative allosteric modulator whose effect saturates, the fitted midpoint is of a partial curve and the value describes the saturable ceiling rather than potency [S6, high]. The reasoning failure that follows is comparing IC50 values across papers, which differ in substrate, assay and time, as though they were comparing molecules.

## 10. Observables and measurement
Observable: the inhibitor concentration at which the measured activity falls to the midpoint between the uninhibited and fully inhibited plateaus, in mol/L. Procedure: a concentration series at a fixed competing ligand concentration, four-parameter logistic fit with the Hill coefficient free, plateaus attained, then the Cheng-Prusoff correction to K_i where the mechanism is competitive [S3, high] [S7, high]. Limits: the value is assay-specific; the Hill coefficient must be reported with it, because a steep fit often signals a non-equilibrium or aggregation artefact rather than cooperativity; and for a non-competitive mechanism the standard correction does not apply [S3, high] [S6, high].

## 11. Temporal behaviour
The value is a static parameter of a fitted curve, but it is time-dependent in two ways: with pre-incubation, for inhibitors whose binding is slow or effectively irreversible, and with assay duration, where turnover of the target competes with inhibition. Both must be stated for the value to be reproducible, and a drifting IC50 across incubation times is the fingerprint of long target residence time BCSO:0572 rather than of imprecision [S5, high].

## 12. Clinical reasoning use
Question: at what exposure does this agent halve the activity I am trying to suppress, under conditions like the patient's? The class forces the second half of that question to be asked, since the number alone answers only the first. The error from ignoring it is to carry a laboratory IC50 into a dosing decision as though it were an in vivo threshold, ignoring protein binding, substrate concentration and the assay's own conditions [S2, high] [S3, high].

## 13. Intervention and pharmacological evidence
Regulatory drug-interaction assessment is built on this class: an inhibitor's K_i, derived from IC50 with the Cheng-Prusoff correction, is compared with expected unbound exposure to decide whether a clinical interaction study is needed, which is the standard mechanistic-to-clinical bridge in current guidance [Evidence: guideline] [S8, moderate]. The correction itself, and the requirement to state substrate concentration with any IC50, are mechanistic results rather than clinical ones [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
The intensity of a suppressing intervention that halves a target behaviour: the strength of a filter, penalty or negative prompt at which a measured behaviour falls to half its unsuppressed rate, stated together with the workload it was measured against, since the same filter strength halves one traffic mix and barely touches another. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Fitted model: A([I]) = A_min + (A_max - A_min)/(1 + ([I]/IC50)^nH), so IC50 is the inhibitor concentration giving the midpoint of the attained plateaus. For a competitive mechanism against a ligand L at concentration [L] with dissociation constant K_L, the Cheng-Prusoff relation gives K_i = IC50/(1 + [L]/K_L), so IC50 approaches K_i only when [L] << K_L; for a non-competitive mechanism IC50 equals K_i independently of [L]; for an allosteric mechanism neither holds and the maximum inhibition is bounded by the cooperativity factors alpha and beta. In a functional assay against an agonist, IC50 depends on the agonist concentration and on the system's transducer ratio tau, so the same antagonist yields a larger IC50 in a high-reserve preparation [S3, high] [S6, high] [S7, high].

## 16. Parameters and ranges
- half-maximal inhibitory concentration fitted from the inhibition curve | IC50 | assay-specific; reported with the competing ligand concentration or it is uninterpretable | mol/L | [S3, high]
- inhibition constant recovered from it under a competitive mechanism | K_i | IC50/(1 + [L]/K_L) | mol/L | [S3, high]
- dissociation constant of the competing ligand used in that correction | K_D | per ligand-target pair, in concentration units | mol/L | [S3, high]
- Hill coefficient of the fitted inhibition curve, reported with the midpoint | nH | commonly near 1; values far from 1 point to artefact or cooperativity before they point to biology | dimensionless | [S7, high]
- maximal inhibition attained, which bounds interpretation of the midpoint | E_max | 100% for orthosteric block; saturating below it for allosteric modulation | percent of control activity | [S6, high]
- transducer ratio, which raises the apparent value in a functional assay with reserve | tau | system-specific | dimensionless | [S9, high]

## 17. Computational realization
An `IC50` measurement record `{inhibitor_ref, activity_ref, value, unit, uncertainty, competing_ligand_ref, competing_conc, K_L, nH, assay_ref, incubation_time, mechanism}` with a derived `K_i` computed only when the mechanism permits. RT04 (type and unit checker) enforces concentration units and dimensionless nH (A34, A42); RT05 (semantic validator) refuses an IC50 with no competing ligand concentration, refuses to apply the Cheng-Prusoff correction to a non-competitive record, and refuses to compare two IC50 values obtained under different conditions; RT07 (plan composer) uses the derived K_i, never the raw IC50, against expected unbound exposure; RT11 (monitor) flags IC50 drift with incubation time as evidence of slow binding rather than noise. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class supplies evidence to P006 EvidenceSufficient, where an interaction or inhibition claim must rest on a value whose conditions are recorded, and to P018 MechanismMatched, where the quantitative grounds for asserting that an agent inhibits a named target are this value and its correction [S10, high]. It also feeds P012 MappingEntitled when an assay value is carried into another domain profile, since the boundary conditions travel with it.

## 19. Executable check
`ic50_valid(record)` requires the inhibitor, the activity, a value with units and uncertainty, the competing ligand and its concentration, the Hill coefficient, the assay and the incubation time. It refuses a value whose curve plateaus were not attained; refuses to return K_i when the mechanism is not competitive and no alternative correction is declared; refuses to compare values across assays with different competing ligand concentrations; and refuses a record with no incubation time for an inhibitor flagged as slow-binding or covalent.

## 20. Falsifier
If an inhibitor's IC50 in a competitive assay were shown to be independent of the competing ligand's concentration across a wide range, the Cheng-Prusoff account would be wrong for that pair and the mechanism would not be competitive. At class level: if IC50 values measured in different laboratories under declared-identical conditions diverged systematically beyond their stated uncertainties, the claim that the condition set determines the value would be unsupported.

## 21. Competency questions
- What inhibitor exposure halves this activity under conditions resembling the patient's?
- Can this reported value be read back as an affinity, and what correction does that require?
- Are two reported potencies comparable, or were they measured under different conditions?

## 22. Axiom bindings
- A01 Contextualized identity: the value inherits the assay context in which it was obtained.
- A34 Semantic determinacy: the record needs declared units, value domain and the condition fields, or no validator can use it.
- A42 Measurement determinacy: a fitted midpoint is a measurement record and must carry quantity kind, value, unit and uncertainty.
- A45 Reference contextuality: the competing ligand concentration and assay are the reference context the value is defined against.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act and on drug antagonism (chapter and page to confirm); not opened in this session.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and drug metabolism chapters (edition and page to confirm); not opened in this session.
- S3: Cheng Y and Prusoff WH, 1973, Relationship between the inhibition constant (K1) and the concentration of inhibitor which causes 50 per cent inhibition (I50) of an enzymatic reaction, Biochemical Pharmacology 22(23):3099 to 3108.
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams and Wilkins; metabolism and interaction chapters (edition and page to confirm); not opened in this session, graded moderate.
- S5: Copeland RA, Pompliano DL and Meek TD, 2006, Drug-target residence time and its implications for lead optimization, Nature Reviews Drug Discovery 5(9):730 to 739; cited for time dependence of apparent potency.
- S6: Christopoulos A, Changeux JP, Catterall WA, Fabbro D, Burris TP, Cidlowski JA, Olsen RW, Peters JA, Neubig RR, Pin JP, Sexton PM, Kenakin TP, Ehlert FJ, Spedding M and Langmead CJ, 2014, International Union of Basic and Clinical Pharmacology. XC. Multisite pharmacology: recommendations for the nomenclature of receptor allosterism and allosteric ligands, Pharmacological Reviews 66(4):918 to 947; not opened in this session.
- S7: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S8: United States Food and Drug Administration, 2020, In Vitro Drug Interaction Studies: Cytochrome P450 Enzyme- and Transporter-Mediated Drug Interactions, guidance for industry; cited for the K_i-to-exposure comparison that triggers a clinical study; guidance not opened in this session, graded moderate.
- S9: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162; cited for the transducer ratio that raises an apparent functional IC50.
- S10: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006, P012 and P018.

## 24. Known gaps and limitations
Release finding: the definition's "under stated conditions" is the whole content of the class, but the release does not oblige a record to carry the competing ligand concentration, which is the condition that matters most; A45 and the BCSOR:018 link to Affinity BCSO:0516 carry that obligation here. Second finding: the parent Information content entity is right, but the class sits in M20 while its commonest use is in M21 pharmacokinetic interaction prediction, so the value crosses modules and a reader of M20 alone will not see that use. Third: there is no relation in this release for "corrected to", which is what the Cheng-Prusoff step does between this class and the inhibition constant; BCSOR:101 derived from runs the wrong way and BCSOR:018 constrained by only approximates it. Fourth: the "50%" in this class is a midpoint of a graded curve while the same "50%" in Median effective dose BCSO:0566 is a population fraction; nothing in the release prevents a profile from treating them alike, and a validator should refuse it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
