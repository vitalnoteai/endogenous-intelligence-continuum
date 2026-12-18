---
id: BCSO:0537
label: Competitive antagonism
module: M20
parent: BCSO:0551
constraints: A01, A18, A34, A45, A56
predicates: none
links:
  - BCSOR:026 BCSO:0519 | mediated by: mutually exclusive binding at one site is the mechanism of this antagonism
  - BCSOR:122 BCSO:0550 | acts at: the contended site is the orthosteric site of the target
  - BCSOR:018 BCSO:0516 | constrained by: the antagonist's affinity for that site sets the dose ratio at a given concentration
  - BCSOR:043 BCSO:0517 | competitive antagonism is the interaction of an antagonist with an agonist contending for one site
  - BCSOR:111 BCSO:0636 | inhibits: it impedes the signal transduction the agonist would produce, surmountably
  - BCSOR:102 BCSO:0520 | indicated by: a parallel rightward shift of the concentration-response relationship with no fall in maximum indicates it
---
# BCSO:0537 Competitive antagonism

## 1. Identity
ID BCSO:0537, label Competitive antagonism, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0551 Pharmacological antagonism.
Frozen definition: "Antagonism in which agonist and antagonist bind mutually exclusively, so raising agonist concentration surmounts block, shifting curves rightward in parallel (Schild)."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A relation, inherited from Pharmacological antagonism BCSO:0551, whose own parent is Interaction BCSO:0146: an instance holds between a named agonist and a named antagonist at a named site in a named system, and is realized in binding events rather than being an event itself. The parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one agonist-antagonist pair at one site: noradrenaline against metoprolol at beta-1 adrenoceptors, acetylcholine against atropine at muscarinic receptors, an opioid agonist against naloxone at mu receptors [S1, high] [S2, high].
- Non-competitive antagonism (BCSO:0546, Tier 2): not surmountable, depresses the maximum; the operational contrast, and the distinction that decides whether escalation can work.
- Irreversible antagonism (BCSO:0542, Tier 2): a limiting case of exclusive binding in which dissociation is negligible, so the Schild relation does not hold despite the binding being at the same site. The definition's "mutually exclusive" is necessary but not sufficient: reversibility and equilibrium are required too (see field 24).
- Negative allosteric modulator (BCSO:0545, Tier 2) and Allosteric modulator BCSO:0533: binding at a distinct site, with a ceiling on the attainable shift and a curved Schild plot.
- Physiological antagonism (BCSO:0553, Tier 2) and chemical antagonism (BCSO:0559, Tier 3): opposition without a shared target at all.
- Antagonist BCSO:0518: the entity role; this class is the process-level relation. An antagonist may act competitively against one agonist and not against another at a different site on the same target.
- Partial agonist BCSO:0528: reduces a full agonist's response by competition, and the result is competitive in the binding sense while the maximum is depressed by the partial agonist's own efficacy, so the Schild treatment needs the partial agonist's response subtracted first [S3, high].

## 4. Necessary conditions
- Mutually exclusive occupancy of one site by the two ligands. Remove it and the interaction is allosteric or downstream.
- Reversibility and equilibrium over the observation period, so that raising agonist concentration redistributes occupancy (A56) [S4, high].
- Surmountability: the agonist's maximum is attainable at a high enough concentration. Remove it and the class does not apply however the two ligands bind.
- A named agonist, antagonist, site and response measure (A45).

## 5. Required attributes
- `agonist_ref`, `antagonist_ref`, `site_ref`, `target_ref`, `K_B` or pA2, `DR` observed at the stated antagonist concentration, `Schild_slope`, `system_ref`, `response_measure`, `equilibration_time`, and whether the agonist's maximum was actually reached rather than assumed.

## 6. Connections
- is_a BCSO:0551 Pharmacological antagonism (frozen parent).
- mediated by (BCSOR:026) BCSO:0519 Binding: the relation is carried by two binding processes that cannot both occur at one site at once.
- acts at (BCSOR:122) BCSO:0550 Orthosteric site: the contended locus is the site recognised by the endogenous agonist, which is what makes the competition reciprocal.
- constrained by (BCSOR:018) BCSO:0516 Affinity: the antagonist's K_B, with its concentration, fixes the dose ratio, and this is the one antagonism type whose quantitative behaviour follows from affinity alone.
- interacts with (BCSOR:043) BCSO:0517 Agonist: the agonist is the other party, and the relation is defined against it.
- inhibits (BCSOR:111) BCSO:0636 Signal transduction: the impeded process, impeded to a degree that depends on the current agonist concentration rather than on the antagonist alone.
- indicated by (BCSOR:102) BCSO:0520 Concentration-response relationship: a parallel rightward shift without depression of the maximum is the observable that stands in for this relation; the curve is the indicator, the relation is what it indicates.
- Incoming: Antagonist BCSO:0518 bears the role realized in it; Pharmacological antagonism BCSO:0551 is the genus; Occupancy BCSO:0548 is the quantity the shift is computed from.

## 7. Domain profile bindings
Not warranted: drug interaction terminologies in the named domain profiles classify interactions by clinical consequence and severity, not by the binding-level mechanism that separates competitive from non-competitive antagonism, so no clean code exists. [authoring judgment]

## 8. Physiological exemplar
A bleeding patient on chronic metoprolol. Metoprolol and endogenous noradrenaline contend for the beta-1 adrenoceptor pocket; the baroreflex response to hypovolaemia raises catecholamine concentrations sharply, so the degree of block falls as the patient deteriorates, and the same daily dose produces different antagonism at different moments [S1, high] [S5, moderate]. This is the clinically important property of the class: competitive block is not a fixed quantity but a ratio, so a heart rate that is initially blunted may rise late, and a vasopressor infusion can surmount the block at the beta-1 receptor while the alpha-1 response was never blocked at all [S1, high] [S6, high]. Dose ratio is the correct way to state the effect, and the classical estimation of K_B from it is Schild's [S4, high].

## 9. Failure and pathophysiology
Four failure modes. Equilibrium failure: with a short agonist exposure or a slowly equilibrating antagonist, the measured shift underestimates the true dose ratio, and in a fast titration at the bedside equilibrium is never reached [S4, high]. Reserve masking: in a tissue with large receptor reserve the shift appears smaller than occupancy implies, because a reduced occupancy still saturates the response [S3, high]. Misclassification: a curved Schild plot or a depressed maximum means the interaction is not simple competition, and treating it as such predicts a surmountability that does not exist [S7, high]. Clinically the characteristic error is the opposite reading: assuming a competitive block cannot be overcome and switching agents when escalation of the agonist would have worked, or assuming it can be and escalating against an irreversible block (A18, A56) [S1, high].

## 10. Observables and measurement
Observable: the dose ratio DR, the factor by which the agonist concentration must rise to restore a given response in the presence of the antagonist. Procedure: full agonist curves at several antagonist concentrations, with a check that the maximum is attained and the shift is parallel; Schild regression of log(DR - 1) against log[B], which should have unit slope, gives pA2 = -log K_B [S4, high] [S7, high]. Units: DR and the slope dimensionless; K_B in mol/L; pA2 dimensionless. Limits: a Schild estimate assumes equilibrium, a single receptor population and no removal of the agonist by uptake or metabolism, and all three fail commonly in tissue, so a Schild-derived K_B is a model-dependent quantity [S4, high].

## 11. Temporal behaviour
The block adjusts continuously as either concentration changes, with a time constant set by the slower of the two dissociation rates, typically seconds to minutes for small-molecule antagonists [S1, high]. Onset and offset of clinical effect follow exposure: esmolol's antagonism resolves within minutes of stopping the infusion, a once-daily beta-blocker's persists across a whole presentation [S8, moderate] [S1, high]. The important dynamic property is that in an acutely deteriorating patient the agonist side changes fast, so the degree of antagonism drifts without any change in antagonist dosing [S5, moderate].

## 12. Clinical reasoning use
Question: can this block be overcome by giving more of the agonist, and how much more? The dose ratio answers both parts, and the answer is a number rather than a yes or no: a tenfold shift means a tenfold higher agonist concentration for the same response, which may or may not be reachable [S4, high]. The error from ignoring the class is to read "on a beta-blocker" as a fixed contraindication or a fixed degree of blunting, when in fact the effective blockade falls as endogenous catecholamines rise, and a pressor infusion contends at the same site [S1, high] [S6, high].

## 13. Intervention and pharmacological evidence
Naloxone for opioid toxicity is the clearest therapeutic use of competitive antagonism, and its shorter duration than many agonists is why repeat dosing or an infusion is advised; this is competition read in the time domain [Evidence: expert consensus] [S2, high]. Trauma guidance that normal vital signs do not exclude significant blood loss in patients on rate-limiting drugs is the clinical statement of the same competition at the beta-1 receptor [Evidence: guideline] [S6, high]. Schild analysis is the mechanistic method that establishes an interaction as competitive and estimates antagonist affinity independently of the agonist used [Evidence: mechanistic] [S4, high].

## 14. Non-biological realization
Two inputs contending for one slot, where priority rather than exclusion decides: a configuration key that the last or the strongest writer wins, or a routing table entry that one of two controllers holds at a time. The transferable property is surmountability, since raising one side's rate or priority recovers its effect fully, in contrast with a block placed downstream of the slot. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With agonist A and antagonist B competing for one site, agonist occupancy is f_A = ([A]/K_A)/(1 + [A]/K_A + [B]/K_B), so the concentration of A required for any given occupancy is multiplied by DR = 1 + [B]/K_B, the agonist's maximum being unchanged. Rearranged, this is the Schild equation DR - 1 = [B]/K_B, hence log(DR - 1) = log[B] - log K_B: a plot of log(DR - 1) against log[B] is a straight line of unit slope whose x-intercept is pA2 = -log K_B. A slope differing from 1, or a plateau in the plot, falsifies simple competition and points to allosterism, multiple receptor populations, or non-equilibrium conditions [S4, high] [S7, high].

## 16. Parameters and ranges
- agonist dose ratio produced by the antagonist | DR | 1 + [B]/K_B; 1 means no antagonism | dimensionless | [S4, high]
- antagonist equilibrium dissociation constant at the contended site | K_B | per antagonist-target pair, in concentration units | mol/L | [S4, high]
- negative log of that constant from Schild analysis | pA2 | commonly 6 to 10 for clinically used antagonists | dimensionless | [S4, high]
- Schild plot slope expected for simple competition | m_Schild | 1 | dimensionless | [S4, high]
- agonist equilibrium dissociation constant, the quantity DR multiplies | K_D | per agonist-target pair, in concentration units | mol/L | [S7, high]
- maximal effect, which competitive antagonism leaves unchanged | E_max | unchanged by a competitive antagonist at equilibrium; a fall in it falsifies the classification | response units of the declared measure | [S7, high]
- esmolol blood half-life, bounding how long a competitive beta-1 block persists after stopping | t_half_esmolol | about 9 | min | [S8, moderate]
- blood loss at which an unblocked patient usually shows tachycardia, the response this antagonism blunts | L_classII | 15 to 30 | percent of blood volume | [S6, high]

## 17. Computational realization
A `CompetitiveAntagonism` relation record `{agonist_ref, antagonist_ref, site_ref, K_B, DR_observed, Schild_slope, system_ref, response_measure, equilibration_time}` plus the shared-denominator occupancy term in the dose-response block. RT04 (type and unit checker) keeps DR and pA2 dimensionless and K_B in concentration units; RT05 (semantic validator) refuses to apply the Schild relation when the two ligands are not recorded at the same site, refuses a DR computed from curves whose maximum was not attained, and refuses to classify an interaction as competitive when the fitted Schild slope differs materially from 1; RT07 (plan composer) converts DR into a required agonist exposure and marks it unreachable when it exceeds the declared safe range; RT09 (assurance kernel) treats a competitive block as surmountable rather than as an absolute contraindication, provided the dose ratio is computable (A18); RT11 (monitor) recomputes the effective dose ratio as endogenous agonist concentrations change. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The relation feeds P007 ActionAdmissible, because surmountability decides whether escalating the agonist is an admissible action rather than a futile one; P017 ReassessmentRequired, since apparent nonresponse under competitive block may be inadequate agonist exposure rather than true nonresponse; and P002 Compensated and P003 StrainedCompensation, whose channel selection must exclude a response that is competitively blocked at the moment of assessment [S9, high].

## 19. Executable check
`competitive_shift(agonist_conc, K_A, antagonist_conc, K_B)` returns the dose ratio and the agonist exposure needed to restore a target response. It refuses to return a dose ratio when the two ligands are not recorded at the same site; refuses when the agonist curve did not reach its maximum, because parallel shift cannot then be established; refuses to apply the Schild relation to a pair declared irreversible or allosteric; refuses a classification of competitive when the supplied Schild slope is outside a declared tolerance around 1; and refuses to report the block as fixed when the agonist is endogenous and its concentration is changing.

## 20. Falsifier
If, in the declared system at equilibrium, raising the agonist concentration failed to restore the control maximum while occupancy at the shared site was demonstrated, the interaction is not competitive. At class level: if a pair recorded here gave a Schild plot with a slope far from unity or a plateau, or depressed the agonist maximum, the classification is wrong and belongs to non-competitive, irreversible or allosteric antagonism.

## 21. Competency questions
- Can this block be surmounted by raising agonist exposure, and by what factor must exposure rise?
- Is the degree of block in this patient fixed, or is it changing because the endogenous agonist is changing?
- Does the observed curve shift satisfy the parallel, unit-slope conditions that justify calling the interaction competitive?

## 22. Axiom bindings
- A01 Contextualized identity: the relation holds for a named pair, site, system and response measure.
- A18 Contraindication precedence: a competitive block is a surmountable condition, so it must not be stored as an absolute contraindication when a dose ratio is computable.
- A34 Semantic determinacy: DR, pA2 and Schild slope have declared domains, so classification can be validated.
- A45 Reference contextuality: pA2 is reported against a named agonist, preparation and equilibration time.
- A56 Regime awareness: the Schild treatment holds only in the reversible, equilibrium regime, and the class changes behaviour outside it.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on drug antagonism and beta-adrenoceptor antagonists (chapter and page to confirm); not verified online in this pass.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and opioid antagonist chapters (edition and page to confirm); not verified online in this pass.
- S3: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S4: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.
- S5: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305.
- S6: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, classes of haemorrhage and confounding factors including beta-blockade (chapter and page not verified); not verified online in this pass.
- S7: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S8: Esmolol hydrochloride injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section (label version and revision date to confirm); not verified online in this pass.
- S9: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P002, P003, P007 and P017.

## 24. Known gaps and limitations
Release finding: the definition names mutually exclusive binding as the criterion and surmountability as the consequence, but mutual exclusivity alone does not give surmountability: an irreversible antagonist at the same site binds exclusively and is not surmountable, so Irreversible antagonism BCSO:0542 satisfies the first half of this definition while contradicting the second. The record treats reversibility and equilibrium as necessary conditions, which the definition should state. Second finding: the definition's parenthetical "(Schild)" names a method inside a class definition, which ties the frozen meaning to one analytical treatment and its assumptions; the method belongs in the record, not the definition. Third finding: a competing partial agonist produces mutually exclusive binding with a depressed maximum, so it falls between this class and Non-competitive antagonism BCSO:0546 unless the partial agonist's own response is subtracted first. Wanted links: BCSOR:033 BCSO:0546 Non-competitive antagonism and BCSOR:033 BCSO:0542 Irreversible antagonism, both Tier 2 and in scope, but both better asserted from those records' own side as the contrast they draw; BCSOR:065 BCSO:0548 Occupancy, Tier 2, the quantity the dose ratio is derived from.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
