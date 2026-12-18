---
id: BCSO:0546
label: Non-competitive antagonism
module: M20
parent: BCSO:0551
constraints: A01, A18, A21, A45, A53
predicates: none
links:
  - BCSOR:122 BCSO:0529 | acts at: the block begins at a site on the target other than the agonist's, or at a step beyond it
  - BCSOR:111 BCSO:0636 | inhibits: it impedes the conversion of agonist binding into a receiver state change
  - BCSOR:027 BCSO:0557 | moderated by: receptor reserve decides whether the block first shifts the curve or lowers its maximum
  - BCSOR:028 BCSO:0543 | manifests as: its characteristic signature is a depressed maximal effect rather than a parallel shift
  - BCSOR:018 BCSO:0548 | constrained by: the depression is set by the fraction of functional targets or steps removed, not by the agonist's occupancy
---
# BCSO:0546 Non-competitive antagonism

## 1. Identity
ID BCSO:0546, label Non-competitive antagonism, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0551 Pharmacological antagonism.
Frozen definition: "Antagonism not overcome by raising agonist concentration, from action at a distinct site or downstream step, depressing maximal response."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A process, a subkind of Pharmacological antagonism BCSO:0551, individuated by what cannot be done to it: the reduction does not yield to more agonist. The definition bundles a criterion (insurmountability), two routes (distinct site, downstream step) and a signature (depressed maximum); these coincide in the standard case but not always, which field 24 records. [authoring judgment]

## 3. Scope and distinctions
An instance names both agents, the affected effect and the locus: ketamine reducing the response of the NMDA receptor to glutamate by acting within the channel rather than at the glutamate site [S1, high] [S2, moderate]; picrotoxin at the GABA-A channel [S1, high]; a downstream example, an agent that depletes a second messenger on which the agonist's response depends, so that no agonist concentration restores it [S3, high].
- Competitive antagonism BCSO:0537: mutually exclusive binding at the same site, surmountable, parallel shift, Schild slope of unity. The pair is the first discrimination any antagonism record should make, because only one of them can be managed with more agonist.
- Irreversible antagonism BCSO:0542: also insurmountable, but because dissociation is negligible rather than because the site is distinct; an irreversible antagonist at the orthosteric site is competitive in locus and non-competitive in behaviour. The two classes overlap in extension, which is a release finding.
- Uncompetitive antagonism (BCSO:0573, Tier 3): requires prior agonist activation, so the block grows with activity; non-competitive antagonism does not require activation.
- Negative allosteric modulator BCSO:0545: an agent whose action is allosteric and saturable. Where a NAM depresses the maximum, the process is non-competitive antagonism; where it only shifts the curve to a bounded limit, the maximum is intact and the label fits less well.
- Physiological antagonism BCSO:0553: opposition through a different target and pathway at the level of a shared output; non-competitive antagonism acts within the agonist's own signalling path.
- Receptor reserve BCSO:0557: in a high-reserve system, removing functional targets first shifts the curve with the maximum intact, which looks competitive on a single experiment; the depressed maximum appears only once the reserve is spent. This is why the definition's signature is a consequence rather than a criterion.

## 4. Necessary conditions
- Insurmountability by agonist concentration within the attainable range, demonstrated rather than assumed. Remove it and the process is competitive antagonism.
- A locus other than the agonist's binding site: a distinct site on the target, the channel pore, or a step downstream of binding.
- A declared agonist, response and system, since the depression of the maximum is measured against that agonist's own maximum (A45).
- A time scale over which the antagonist remains in place during the agonist challenge; otherwise the observed insurmountability is a kinetic artefact rather than a property of the interaction [authoring judgment].

## 5. Required attributes
- `antagonist_ref`, `agonist_ref`, `affected_effect` with observable and unit, `locus` (distinct site, pore, downstream step), `E_max_fraction_remaining`, `shift_observed` (boolean), `agonist_range_tested`, `reserve_state` where known, `system_ref`, `reversibility` and `offset_basis` (exposure or resynthesis), `time` of measurement.

## 6. Connections
- is_a BCSO:0551 Pharmacological antagonism (frozen parent).
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the interaction that initiates the block is at the target, though not at the agonist's site; where the locus is a downstream step, the record must say that the target of the antagonist and the target of the agonist differ.
- inhibits (BCSOR:111) BCSO:0636 Signal transduction: the reduction is in the conversion of agonist binding into a state change, which is precisely what distinguishes this route from competition for binding.
- moderated by (BCSOR:027) BCSO:0557 Receptor reserve: with reserve, partial removal of functional targets shifts the curve and spares the maximum, so the same antagonism presents differently in two tissues of the same patient.
- manifests as (BCSOR:028) BCSO:0543 Maximal effect: the observable signature is a fall in the agonist's attainable maximum in that system.
- constrained by (BCSOR:018) BCSO:0548 Occupancy: the magnitude depends on the antagonist's own occupancy of its locus and not on the agonist's occupancy, which is the formal reason more agonist does not help.
- Incoming: Pharmacological antagonism BCSO:0551 is the genus; Negative allosteric modulator BCSO:0545 and Irreversible antagonism BCSO:0542 produce it; Antagonist BCSO:0518 names it as one of its kinds.

## 7. Domain profile bindings
Not warranted: interaction terminologies code agent pairs and severity, not whether the reduction can be overcome by raising the agonist, which is this class's defining property. [authoring judgment]

## 8. Physiological exemplar
Ketamine at the NMDA receptor. Glutamate and glycine occupy their own sites and the channel still opens, but ketamine binds within the open pore and prevents ion flux, so raising glutamate does not restore the response: the maximal response falls [S1, high] [S2, moderate]. The label and much clinical literature describe ketamine as a non-competitive NMDA antagonist, while the mechanism is more precisely use-dependent open-channel block, which is uncompetitive antagonism (BCSO:0573, Tier 3); this record uses the example with that qualification stated rather than silently [S1, high] [authoring judgment].
In the shared pressor and beta-blocker case, the honest contact point is a negative one and it is instructive. Beta-blockade of catecholamine chronotropy is competitive, so it is in principle surmountable by raising catecholamine concentration, and that is why a pressor infusion can partly restore the response. Had the block been non-competitive, escalating the infusion would have been futile and the management would differ, which is the clinical reason the two classes must not be merged [S3, high] [S4, high].

## 9. Failure and pathophysiology
The reasoning failure specific to this class runs in both directions. Treating a non-competitive block as competitive produces futile escalation, delivering agonist exposure and its off-target burden with no prospect of restoring the response [S3, high]. Treating a competitive block as non-competitive abandons a surmountable pathway and moves to a second agent unnecessarily [S3, high]. A third failure is temporal: in a high-reserve tissue the early phase of a non-competitive block mimics competition, so a single experiment or a single clinical observation cannot settle the kind, and the reserve state must be part of the record [S5, high]. Where the block is also irreversible, recovery follows target resynthesis rather than clearance, so stopping the antagonist does not restore the response on the expected time scale [S3, high].

## 10. Observables and measurement
The signature is a concentration-response curve for the agonist whose maximum falls as the antagonist concentration rises, with little or no rightward shift once the reserve is exhausted [S6, high]. Quantified as the fraction of the control maximum remaining, dimensionless; where an apparent shift occurs first, the dose ratio is reported but must not be converted into an affinity by Schild regression, whose slope departs from unity here, which is itself the diagnostic test [S7, high] [S6, high]. Clinically, it is read as a response that plateaus below the expected ceiling despite adequate exposure, with exposure measured or modelled rather than assumed [S3, high]. Limits: the distinction from competitive block requires that the agonist be tested over a range wide enough to reach its own maximum, which is often impossible in a patient (A53 for the tissue in which it is read) [authoring judgment].

## 11. Temporal behaviour
Onset follows the antagonist's own occupancy at its locus. Offset depends on the route: exposure-limited for a reversible pore blocker or allosteric modulator, resynthesis-limited, hours to days, where the block is covalent or pseudo-irreversible [S3, high] [S1, high]. The shift-then-depress trajectory in a reserve-bearing tissue has a time course of its own whenever the antagonist accumulates, so the same infusion can look competitive in its first hour and non-competitive later [S5, high].

## 12. Clinical reasoning use
Question: will more agonist restore this response? The class exists to answer no, and to say why, so that the next move is a different mechanism rather than a higher dose. Ignoring it leads to escalation against a ceiling, which in a vasopressor case means rising off-target exposure at unchanged pressure; the class also reframes the monitoring plan, since a depressed maximum means the response channel saturates early and loses its ability to report further deterioration [S3, high] [S4, high]. The reserve qualification is the subtlest part of its clinical use: an intact maximum today does not establish that the block is competitive [S5, high].

## 13. Intervention and pharmacological evidence
The mechanistic account of insurmountable block, and its distinction from competition by Schild analysis, is standard receptor pharmacology [Evidence: mechanistic] [S7, high] [S6, high]. Clinically, ketamine's use as an induction agent in haemodynamically unstable patients rests on trial and guideline evidence about the agent rather than on its antagonism class, and this record makes no efficacy claim from the mechanism [Evidence: guideline] [S2, moderate]. The general therapeutic implication, that an insurmountable block calls for a different mechanism rather than a higher agonist dose, is expert consensus derived from the pharmacology rather than a trial result [Evidence: expert consensus] [S3, high].

## 14. Non-biological realization
A block downstream of the input slot: a rate limiter or a disabled execution stage that caps output whatever the input strength, as opposed to a contended input channel where a stronger signal wins. The operational question is identical, whether raising the input restores the output, and so is the diagnostic: if output scales with input up to a lowered ceiling, the constraint is downstream, not at the interface. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With a fraction q of functional targets or transduction units removed by the antagonist, and no competition at the agonist site, the agonist's occupancy is unchanged, f_occ = C/(C + K_D), while the attainable response becomes E_max,obs = E_max·(1 - q) once the reserve is spent. In operational terms the transducer ratio falls to tau(1 - q), so E_max,obs = E_max·tau(1 - q)/(1 + tau(1 - q)) and EC50 = K_D/(1 + tau(1 - q)): for large tau the first expression is insensitive to q while the second is not, which generates the shift-first-then-depress trajectory and gives the critical loss fraction q* of approximately 1 - 1/tau. The Schild test follows: because DR does not equal 1 + B/K_B, the plot curves and its slope departs from unity, which is the formal discriminator from competition [S6, high] [S7, high] [S5, high].

## 16. Parameters and ranges
- fraction of the control maximal effect remaining under the block | E_max | (1 - q) of the control maximum | dimensionless fraction of the declared response measure | [S6, high]
- fraction of functional targets or transduction units removed | q | 0 to 1 | dimensionless | [S6, high]
- transducer ratio of the unblocked system, which decides the phase | tau | > 1 where reserve exists | dimensionless | [S5, high]
- target loss fraction beyond which the maximum falls | q* | approximately 1 - 1/tau | dimensionless | [S5, high]
- agonist occupancy, unchanged by a non-competitive antagonist | f_occ | C/(C + K_D), independent of the antagonist | dimensionless | [S6, high]
- agonist dissociation constant, unchanged by this route | K_D | per agonist-target pair, in concentration units | mol/L | [S6, high]
- Schild plot slope observed for a non-competitive antagonist | m_Schild | departs from 1; the plot curves and plateaus | dimensionless | [S7, high]

## 17. Computational realization
A `NonCompetitiveAntagonism` process record `{antagonist_ref, agonist_ref, affected_effect, locus, q, E_max_fraction_remaining, shift_observed, agonist_range_tested, reserve_state, offset_basis, system_ref}`. RT05 (semantic validator) refuses the classification where the agonist was not tested to its own maximum and no reserve state is declared, holding the case as "kind undetermined" instead; RT07 applies the reduced-tau form rather than the competitive-occupancy form, so that escalation predictions return a ceiling rather than a dose ratio; RT11 (monitor) marks the affected response channel as ceiling-limited, which prevents a saturating channel from being read as stability (A21); RT09 (assurance kernel) treats an insurmountable block of a pathway a plan depends on as a blocking condition rather than a dose question (A18); RT08 charges the removal of functional targets against receptor reserve, so the shift phase appears as reserve consumption. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. Insurmountability is decision-relevant to P007 ActionAdmissible: an escalation whose rationale is "more agonist" is not admissible against a non-competitive block, and the record makes that checkable [S8, high]. It bears on P002 Compensated and P003 StrainedCompensation, since a ceiling-limited effector channel cannot express rising control effort and so cannot be used to judge strain. It triggers P017 ReassessmentRequired when a response plateaus below the modelled maximum at adequate exposure.

## 19. Executable check
`noncompetitive(q, tau, K_D, C)` returns the predicted ceiling, the predicted shift and the phase. It refuses to return a Schild-derived affinity for this route, because the relation does not hold; refuses to classify an antagonism as non-competitive when the agonist was not tested over a range reaching its control maximum; refuses to predict any benefit from raising the agonist beyond the point where occupancy is near-saturating; refuses to treat an intact maximum in a high-reserve tissue as evidence of competition; and refuses to assume exposure-limited offset when the locus is declared covalent.

## 20. Falsifier
If raising the agonist concentration restored the full control maximum with a parallel curve shift, in a case recorded as non-competitive, the classification is wrong and the interaction is competitive. If the reduction persisted when the claimed distinct site or downstream step was independently disabled, the locus is wrong. At class level: if no antagonism anywhere produced a depressed agonist maximum that more agonist could not restore, the class would be empty.

## 21. Competency questions
- Will raising the agonist restore this response, and what is the evidence that it will not?
- Is the lowered ceiling due to removed targets, a blocked pore or a failed downstream step, and does that change the time to recovery?
- Does this tissue's reserve mean an apparently competitive shift is the early phase of an insurmountable block?

## 22. Axiom bindings
- A01 Contextualized identity: the classification holds for one agonist, one response and one system.
- A18 Contraindication precedence: an insurmountable block of a pathway an intervention relies on is a blocking condition, not a dosing problem.
- A21 Adverse response monitoring: a ceiling-limited channel must be flagged, since it stops reporting deterioration once saturated.
- A45 Reference contextuality: the depressed maximum is reported as a fraction of the same agonist's maximum in the same preparation.
- A53 Scale binding: reserve differs between tissues, so the kind read in one tissue does not transport to another without declaration.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on drug antagonism, ion channels as drug targets and amino acid transmitters (chapter and page to confirm).
- S2: Ketamine hydrochloride injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section describing non-competitive NMDA antagonism (label version and revision date to confirm).
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter on surmountable and insurmountable antagonism (edition and page to confirm).
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter and confounders of the heart-rate response (chapter and page not verified).
- S5: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S6: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S7: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.
- S8: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P002, P003, P007 and P017.

## 24. Known gaps and limitations
Release finding: the definition fuses a criterion, a route and a signature. Insurmountability is the criterion; "a distinct site or downstream step" is the route; "depressing maximal response" is the signature. In a tissue with receptor reserve the signature is absent until the reserve is spent, so a strict reading of the definition would exclude early-phase cases that are mechanistically identical, and this record reads the signature as a consequence rather than as a necessary condition. Second finding: the class overlaps Irreversible antagonism BCSO:0542, which is insurmountable for a different reason and can occupy the orthosteric site; the two are separated by mechanism in the release but not by behaviour, and a case can satisfy both. Third: the clinically standard example, ketamine, is more precisely uncompetitive (BCSO:0573, Tier 3), so the cleanest exemplar for a Tier 2 record sits one tier away; the record uses it with the qualification stated. Fourth: there is no relation for "is not surmountable by increasing", so the property that defines the class is carried only as an attribute and in prose. Wanted links: BCSOR:033 BCSO:0537 Competitive antagonism, Tier 2 in scope but the relation that is wanted is a sibling-discrimination relation that does not exist; BCSOR:005 BCSO:0573 Uncompetitive antagonism, Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
