---
id: BCSO:0560
label: Full agonist
module: M20
parent: BCSO:0517
constraints: A01, A05, A45, A53
predicates: none
links:
  - BCSOR:117 BCSO:0564 | has quality: a full agonist is the agent whose intrinsic activity in the declared system is 1
  - BCSOR:046 BCSO:0543 | a full agonist is expected to produce the maximal effect the system can give to that response
  - BCSOR:018 BCSO:0571 | constrained by: whether an agent reads as full depends on the transducer ratio of the system it is measured in
  - BCSOR:018 BCSO:0557 | constrained by: receptor reserve lets a low-efficacy agent appear full, so reserve bounds the classification
  - BCSOR:120 BCSO:0550 | binds: the agonists this class classifies occupy the orthosteric site of the target
  - BCSOR:005 BCSO:0636 | realized in signal transduction, where the stimulus becomes the response that defines fullness
---
# BCSO:0560 Full agonist

## 1. Identity
ID BCSO:0560, label Full agonist, module M20 Pharmacodynamics & Modulation, release parent BCSO:0517 Agonist.
Release definition (RC-3.0 draft, Tier 3): "An agonist able to produce the maximal response of a system (intrinsic activity of 1)."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A role borne by a ligand in a declared system, not an intrinsic property of the molecule: the same agent is a full agonist in one tissue and a partial agonist in another. The parent Agonist BCSO:0517 fits; the qualifier "full" is system-relative and the record treats it as such. [authoring judgment]

## 3. Scope and distinctions
An instance is one ligand, one target, one response and one system in which the ligand's maximum equals the system maximum: noradrenaline at vascular alpha-1 adrenoceptors for the contractile response, or acetylcholine at muscarinic receptors in most preparations [S1, high] [S2, high].
- Partial agonist BCSO:0528: intrinsic activity below 1 in the same system; the contrast that gives this class its content. The boundary is empirical and moves with the preparation.
- Intrinsic activity BCSO:0564: the quantity, alpha, whose value 1 constitutes membership. A record of full agonism without the reference agonist and system named is not checkable.
- Intrinsic efficacy BCSO:0565: the system-independent property. High intrinsic efficacy is why an agent is full in most systems, but it is not the same claim.
- Efficacy BCSO:0521: the disposition itself. Fullness is efficacy read against a system ceiling, which is why it is not transportable.
- Maximal effect BCSO:0543: the ceiling. A full agonist reaches it; it does not raise it, which is A05 restated at the molecular level.
- Super-agonism: a ligand exceeding the reference agonist's maximum, giving alpha above 1. The definition's "intrinsic activity of 1" leaves no place for it (see field 24).
- Biased agonist BCSO:0535: an agent can be full on one pathway and partial on another at the same target, so the class is pathway-relative as well as system-relative.

## 4. Necessary conditions
- An attainable system maximum for the declared response, since "full" is defined against it.
- A reference against which alpha is computed, in practice the most efficacious agonist available in that system, usually the endogenous ligand (A45).
- Sufficient efficacy and occupancy together to drive the transducer to saturation; remove either and the agent reads as partial.
- A declared system and response measure, because the same agent reclassifies between preparations (A53).

## 5. Required attributes
- `ligand_ref`, `target_ref`, `pathway`, `response_measure`, `system_ref`, `alpha` with its reference agonist, `tau` where fitted, `concentration_at_max`, `method`, `source_ref`.

## 6. Connections
- is_a BCSO:0517 Agonist (release parent).
- has quality (BCSOR:117) BCSO:0564 Intrinsic activity: membership is the value alpha = 1 of that quantity in the declared system.
- expected to produce (BCSOR:046) BCSO:0543 Maximal effect: the response a full agonist is expected to produce is the system ceiling, not a higher one.
- constrained by (BCSOR:018) BCSO:0571 Stimulus-response coupling efficiency: a high transducer ratio makes fullness easy to reach and a low one makes it unreachable for the same ligand.
- constrained by (BCSOR:018) BCSO:0557 Receptor reserve: with large reserve, agents of modest efficacy reach the ceiling and are classified full, so the classification is bounded by reserve.
- binds (BCSOR:120) BCSO:0550 Orthosteric site: the ligands this class classifies occupy the endogenous agonist's site, which is what makes the comparison with the endogenous agonist meaningful.
- realized in (BCSOR:005) BCSO:0636 Signal transduction: fullness is a statement about the output of transduction at saturating occupancy.
- Incoming: Partial agonist BCSO:0528 and Activator BCSO:0532 name this class as a wanted link in their field 24; Agonist BCSO:0517 is the genus; Intrinsic activity BCSO:0564 and Quantal dose-response relationship BCSO:0556 supply the measurements it rests on.

## 7. Domain profile bindings
Not warranted: drug terminologies classify agents by chemical and therapeutic class rather than by system-relative intrinsic activity, so there is no clean code for this role. [authoring judgment]

## 8. Physiological exemplar
Noradrenaline at alpha-1 adrenoceptors in vascular smooth muscle. For the contractile response it behaves as a full agonist: the concentration-response curve reaches the preparation's maximum, so the ceiling observed in the vessel is the system's and not the ligand's [S1, high] [S2, high]. In septic shock, where the infusion is titrated to a mean arterial pressure of 65 mmHg [S3, high], the practical consequence is that failure to reach the target at high infusion rates is not a shortfall of agonist fullness but a fall in the system ceiling itself, through uncoupling, acidosis or depleted downstream capacity [S1, high] [S4, moderate]. The contrast within the same patient is a beta-blocker with intrinsic sympathomimetic activity, which is partial at beta-1 and therefore caps the rate response below the system maximum [S1, high].

## 9. Failure and pathophysiology
The classification fails in both directions. Reserve loss: after desensitization BCSO:0328 or irreversible blockade, a formerly full agonist no longer reaches the maximum and reclassifies as partial without anything about the molecule changing [S1, high]. Reserve excess: in a high-amplification preparation almost any agonist reads as full, which is why screening data from such systems overstate fullness in tissue [S5, high]. Pathway split: an agent full on a G-protein readout can be partial on an arrestin readout at the same target, so a single "full agonist" label hides the divergence [S6, moderate]. The reasoning failure is to treat fullness as a property of the drug and to infer that a response plateau means the dose is adequate, when the plateau may be a fallen ceiling (A05) [S1, high].

## 10. Observables and measurement
Observable: the agent's maximal response as a fraction of the reference agonist's maximal response in the same preparation, dimensionless, with 1 the defining value. Procedure: paired concentration-response curves in one preparation with the reference agonist named, both carried to their plateaus; alpha is the ratio of fitted upper asymptotes [S5, high] [S7, high]. Limits: the plateau must actually be attained rather than extrapolated, the comparison holds only within that system, and a value of 1 obtained in a high-reserve preparation does not establish fullness anywhere else [S5, high].

## 11. Temporal behaviour
The classification has no duration of its own; the response it refers to follows the target's own transduction time scale, seconds for ion channels to minutes for G-protein-coupled vasoconstriction [S1, high]. It is unstable over the time scale of receptor regulation: minutes to hours of continuous exposure can move an agent from full to partial as functional target number falls [S1, high].

## 12. Clinical reasoning use
Question: if this agent is given at saturating exposure, will the system reach its maximum for the response I care about? Only a full agonist answers yes, and only in the system where it was characterised. The error from ignoring the class is to swap agents in the belief that a different agonist will exceed the ceiling, or to read an agent's known fullness in a laboratory preparation as fullness in a sick patient whose coupling has changed [S1, high] [S4, moderate].

## 13. Intervention and pharmacological evidence
The practical mechanistic rule that a partial agonist caps the attainable response while a full agonist does not, and that a partial agonist antagonises a full one when both are present, is the standard basis for choosing between agents at one target and is stated as mechanism rather than as trial evidence [Evidence: mechanistic] [S1, high] [S5, high]. In shock care, vasopressor titration to a mean arterial pressure target rests on guideline recommendation, while the inference that a plateau reflects a fallen system ceiling rather than insufficient agonist fullness is mechanistic [Evidence: guideline] [S3, high]; [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
An input able to drive a module to its ceiling: a control signal or prompt that, at sufficient strength, produces the maximum output the downstream pipeline can give, as against one that saturates below it. The transferable property is that fullness is a property of the input together with the pipeline, so the same input is full in one deployment and partial in another. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With the operational model, E = E_max · tau·[A] / (K_D + [A](1 + tau)), the agent's own maximum is E_max·tau/(1 + tau), so intrinsic activity relative to a reference agonist with tau_ref is alpha = [tau/(1 + tau)]·[(1 + tau_ref)/tau_ref]. Full agonism is the limit tau >> 1, where the agent's maximum converges on E_max and alpha approaches 1; partial agonism is tau of order 1. The classification is therefore a statement about tau, which contains the system's receptor density and transducer function as well as the ligand's intrinsic efficacy, and this is why fullness does not transport between systems [S5, high] [S7, high].

## 16. Parameters and ranges
- intrinsic activity relative to the named reference agonist in the declared system | alpha | 1 for a full agonist by definition; below 1 for a partial agonist | dimensionless | [S7, high]
- transducer ratio at which an agent reads as full | tau | much greater than 1; the agent's maximum is E_max·tau/(1 + tau) | dimensionless | [S5, high]
- agonist dissociation constant, which fullness does not constrain | K_D | per ligand-target pair, in concentration units | mol/L | [S5, high]
- system maximal effect a full agonist reaches and does not exceed | E_max | the system ceiling for the declared response; unchanged by which full agonist is used | response units of the declared measure | [S5, high]
- half-maximal effective concentration of a full agonist, which lies below K_D when reserve exists | EC50 | K_D/(1 + tau) | mol/L | [S5, high]
- mean arterial pressure target against which the vascular response is judged in septic shock | MAP_target | 65 | mmHg | [S3, high]

## 17. Computational realization
A classification derived at read time rather than stored on the drug: `is_full_agonist(ligand, target, pathway, system, response)` returns true only when an alpha record for that quintuple is within tolerance of 1 with the reference agonist named. RT04 (type and unit checker) keeps alpha dimensionless and bounded; RT05 (semantic validator) refuses a stored boolean "full agonist" flag with no system (A53) and refuses to transport the classification between preparations; RT07 (plan composer) uses it to decide whether a target response is reachable at all before computing a dose; RT09 (assurance kernel) treats "agent is full" as insufficient grounds for expecting a response, since the ceiling may have moved (A05); RT11 (monitor) re-derives the classification when functional target number is believed to have fallen. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class is consumed by P018 MechanismMatched, which needs the sign and magnitude of efficacy to match an activating mechanism to an agent, and by P007 ActionAdmissible, because a response target above what a partial agonist can give makes the plan inadmissible with that agent however it is dosed [S8, high].

## 19. Executable check
`full_agonist_valid(record)` requires ligand, target, pathway, response measure, system, alpha and the reference agonist, and that both curves reached their plateaus. It refuses a claim of fullness where the plateau was extrapolated rather than observed; refuses alpha reported without a reference agonist; refuses to transfer the classification to another system or pathway without a declared transport assumption; and refuses to infer from fullness that a given response magnitude will be achieved in a patient.

## 20. Falsifier
If an agent classified as full in a preparation were shown, with the same response measure and reference agonist, to have a maximum reliably below that reference's in the same preparation, the classification would be wrong for that pair. At class level: if agents' fullness rankings were identical across preparations with very different receptor densities and amplification, the system-relativity this record insists on would be unsupported.

## 21. Competency questions
- Can this agent reach the system maximum for the response in question, or does it cap below it?
- Does the agent's fullness established in a laboratory preparation hold in this patient's tissue?
- If two agonists are present, will the weaker one reduce the response the stronger would have produced?

## 22. Axiom bindings
- A01 Contextualized identity: the claim inherits the system, pathway and response measure it was made in.
- A05 Action is not success: reaching for a full agonist does not entail reaching the response, since the ceiling itself may have fallen.
- A45 Reference contextuality: alpha is relative to a named reference agonist in a named preparation.
- A53 Scale binding: fullness in a cell line is not fullness in an intact vascular bed.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, partial agonism and desensitization (chapter and page to confirm); not opened in this session.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and adrenergic agonists chapters (edition and page to confirm); not opened in this session.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305.
- S5: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S6: Kenakin T, 2011, Functional selectivity and biased receptor signaling, Journal of Pharmacology and Experimental Therapeutics 336(2):296 to 302; cited for pathway-dependent classification; pages not independently verified.
- S7: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S8: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007 and P018.

## 24. Known gaps and limitations
Release finding: the definition fixes intrinsic activity at 1 and so has no place for super-agonism, where a ligand exceeds the reference agonist's maximum and alpha is above 1; such agents exist and the definition would classify them as something other than full agonists. The record reads alpha = 1 as "reaches the system maximum" rather than "equals exactly one". Second finding: the definition says "the maximal response of a system" without requiring the system to be declared, which is the single most consequential omission in the class, since fullness reclassifies between preparations; A53 and the BCSOR:018 link to BCSO:0571 carry that obligation here. Third: fullness is pathway-relative as well as system-relative, which the definition does not mention and Biased agonist BCSO:0535 requires. Fourth: no relation in this release expresses "is the reference for", so the role of the reference agonist, which is what alpha is computed against, is an attribute and prose only; BCSOR:113 defined against was considered but its declared domain is capacity, reserve or demand.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
