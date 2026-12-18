---
id: BCSO:0548
label: Occupancy
module: M20
parent: Quality
constraints: A01, A02, A34, A43, A45
predicates: none
links:
  - BCSOR:026 BCSO:0519 | mediated by: occupancy is produced and maintained by binding at the site
  - BCSOR:018 BCSO:0516 | constrained by: affinity, with the concentration at the site, fixes the equilibrium fraction
  - BCSOR:025 BCSO:0520 | contributes to: occupancy is the quantity the concentration-response curve converts into response
  - BCSOR:027 BCSO:0557 | moderated by: receptor reserve decides how much response a given occupancy produces
  - BCSOR:102 BCSO:0438 | indicator of: measured or modelled occupancy is the standard indicator of target engagement
  - BCSOR:117 BCSO:0529 | quality of: occupancy is borne by a declared target population, not by the ligand
---
# BCSO:0548 Occupancy

## 1. Identity
ID BCSO:0548, label Occupancy, module M20 Pharmacodynamics & Modulation, frozen parent Quality.
Frozen definition: "The fraction of a target population bound by a ligand at a given time; at equilibrium a function of ligand concentration relative to KD."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A quality of a target population at a time, expressed as a dimensionless fraction between 0 and 1. It is not a quality of the ligand: the same ligand concentration gives different occupancies at targets of different affinity, and the same target has one occupancy per ligand per instant. Parent Quality fits; the time index is essential (A02). [authoring judgment]

## 3. Scope and distinctions
An instance is one fraction: the proportion of vascular alpha-1 adrenoceptors bound by noradrenaline in a patient at a given infusion rate; the proportion of cardiac beta-1 adrenoceptors bound by metoprolol four hours after a dose; the proportion of an allosteric site population bound by a modulator.
- Binding BCSO:0519: the process. Occupancy is the state it leaves behind, read as a fraction at an instant.
- Affinity BCSO:0516: the disposition fixing how much binds at a given concentration. Affinity is a constant of the pair; occupancy is a state and changes with concentration.
- Target engagement BCSO:0438: the demonstrated fact that the agent reached and bound the target in the live system. Occupancy is the quantitative form that evidence usually takes, but engagement can also be shown by a functional or pathway marker with no occupancy measurement.
- Efficacy BCSO:0521: what binding achieves. Equal occupancies of different ligands give unequal responses; that is the definitional work efficacy does.
- Receptor reserve BCSO:0557: the system property that makes maximal response reachable below full occupancy. Occupancy without reserve declared cannot be converted to response.
- Exposure BCSO:0579: concentration or its integral in a compartment. Occupancy is downstream of exposure and is a fraction, not a concentration; conflating the two is the commonest units error in this chain (A43).

## 4. Necessary conditions
- A declared target population with a size or at least a defined denominator: a fraction with no denominator is not an occupancy.
- A declared ligand. Total occupancy by all ligands at a shared site is a different quantity from occupancy by one of them.
- A time index, or an explicit equilibrium assumption. The definition's "at a given time" and its equilibrium clause are two different claims (A02).
- A declared site, since one target can carry orthosteric and allosteric sites with independent occupancies.

## 5. Required attributes
- `ligand_ref`, `target_ref`, `site_ref`, `f_occ` with uncertainty, `time` or `equilibrium_assumed` (boolean), `concentration_at_site` with unit and whether measured or modelled, `K_D` used, `competitors` with their concentrations and constants, `method` (imaging, radioligand, model), `system_ref` (A45).

## 6. Connections
- is_a Quality (upper level, not one of the 300).
- mediated by (BCSOR:026) BCSO:0519 Binding: occupancy exists only as the standing result of association and dissociation, and falls when dissociation outruns association.
- constrained by (BCSOR:018) BCSO:0516 Affinity: at equilibrium the fraction is fixed by the concentration relative to K_D, so affinity bounds what any concentration can achieve.
- contributes to (BCSOR:025) BCSO:0520 Concentration-response relationship: the curve is, mechanistically, occupancy passed through efficacy and system amplification.
- moderated by (BCSOR:027) BCSO:0557 Receptor reserve: in a high-reserve system a small occupancy gives a maximal response, so the same fraction means different things in different tissues.
- indicator of (BCSOR:102) BCSO:0438 Target engagement: occupancy measured in the live system is the quantitative evidence that the agent reached its target.
- quality of (BCSOR:117) BCSO:0529 Pharmacological target: the bearer is the target population in a declared compartment.
- Incoming: Competitive antagonism BCSO:0537 and Negative allosteric modulator BCSO:0545 act by changing it; Ligand BCSO:0523, Binding BCSO:0519 and Affinity BCSO:0516 all use f_occ as their shared symbol.

## 7. Domain profile bindings
Not warranted: no clinical terminology codes the bound fraction of a target population; imaging occupancy studies report a derived percentage under a study-specific method rather than a coded observable. [authoring judgment]

## 8. Physiological exemplar
Noradrenaline infused for septic shock and titrated to a mean arterial pressure of 65 mmHg [S4, high]. At the vascular alpha-1 adrenoceptor, the fraction bound rises with the plasma concentration the infusion sustains; because the response is amplified downstream, the mean arterial pressure target is reached at an occupancy well below 1, which is why a further rate increase adds off-target exposure faster than it adds vasoconstriction [S1, high] [S2, high]. By the relation f_occ = C/(C + K_D), occupancy is 0.5 when the site concentration equals K_D and 0.9 when it is ninefold K_D, so the last tenth of occupancy costs a ninefold concentration increase [S3, high]. In the same patient on metoprolol, cardiac beta-1 occupancy by the antagonist is what blunts the heart-rate arm of baroreflex compensation [S1, high] [S5, high].

## 9. Failure and pathophysiology
Occupancy misleads in four ways. It is measured or modelled at a plasma concentration while the quantity that matters is the concentration at the site, which differs wherever a barrier or a perfusion deficit intervenes, as in shock with hypoperfused tissue [S2, high]. It is assumed to be at equilibrium when the ligand is short-lived: noradrenaline's plasma half-life of about 2 to 3 minutes means occupancy tracks a moving concentration rather than resting at one [S6, moderate]. It is reported for the drug alone where an endogenous agonist occupies the same site, which in shock is present at severalfold basal concentration [S6, moderate]. And it is treated as predictive of response when the target population itself has changed, as after down-regulation or desensitization BCSO:0328 [S1, high].

## 10. Observables and measurement
Directly: receptor occupancy studies with a labelled tracer, reported as percent occupancy against plasma concentration, chiefly in central nervous system pharmacology; the quantity is dimensionless and bounded 0 to 1 [S2, high]. In vitro: saturation and competition radioligand binding, giving B_max and K_D from which occupancy at any concentration follows [S3, high]. Indirectly and most often clinically: occupancy is not measured but computed from a concentration estimate and a literature K_D, which makes it a model output whose uncertainty is that of both inputs [authoring judgment]. Limits: tracer studies need a tracer, a reference region and an assumed binding model; the estimate is specific to the method (A44-adjacent) and cannot be transported without declaration [S2, high].

## 11. Temporal behaviour
Occupancy equilibrates with a time constant of 1/(k_on·C + k_off), so it follows concentration quickly for low-affinity, fast-dissociating ligands and lags it for slowly dissociating ones, where occupancy can persist after the agent has been cleared [S3, high]. For noradrenaline the relevant scale is seconds to a minute, well inside the infusion's own time scale [S6, moderate]; for an irreversible antagonist occupancy decays on the time scale of target resynthesis, hours to days, and not with clearance at all [S1, high].

## 12. Clinical reasoning use
Question: is the limit on this patient's response how much of the target is engaged, or what engagement achieves? Occupancy answers the first half and is the only part of the chain that dose escalation can change. Ignoring it produces two errors: escalating a vasopressor at near-saturating occupancy, where the benefit is exhausted and the off-target burden is not [S1, high] [S2, high]; and reading a lost response as lost drug when the target population has been down-regulated so that full occupancy of fewer targets yields less effect [S1, high].

## 13. Intervention and pharmacological evidence
Occupancy targets are used prospectively in drug development: dose selection against a measured receptor-occupancy range is standard practice in central nervous system programmes and is accepted by regulators as supportive mechanistic evidence, not as efficacy evidence [Evidence: mechanistic] [S2, high]. At the bedside the occupancy argument supports titrating a vasopressor to a pressure target rather than to a fixed rate, since the achieved pressure integrates occupancy, efficacy and reserve, none of which is observable alone [Evidence: guideline] [S4, high]. Competition arithmetic from occupancy theory underlies the dose adjustment expected when an antagonist is present, through the dose ratio DR = 1 + [B]/K_B [Evidence: mechanistic] [S7, high].

## 14. Non-biological realization
The fraction of available slots, attention heads or adapter channels claimed by one signal: a routing table with 20 percent of its entries overwritten by an injected context behaves like a receptor population at f_occ 0.2, and the effect on output depends, as in biology, on how much headroom the downstream stage has. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Single-site equilibrium (Langmuir, Clark): f_occ = C/(C + K_D), equivalently B/B_max. With a competitor at the same site: f_occ = (C/K_D)/(1 + C/K_D + B/K_B), from which the dose ratio DR = 1 + B/K_B follows at matched occupancy. With cooperativity the Hill form f_occ = C^nH/(C^nH + K_D^nH) is used, where nH is a fitted slope and not a count of sites. Kinetically, df_occ/dt = k_on·C·(1 - f_occ) - k_off·f_occ, whose equilibrium is the Langmuir expression and whose relaxation time constant is 1/(k_on·C + k_off) [S3, high] [S7, high].

## 16. Parameters and ranges
- occupied fraction of the target population | f_occ | 0 to 1 | dimensionless | [S3, high]
- occupied fraction when the site concentration equals the dissociation constant | f_occ | 0.5 | dimensionless | [S3, high]
- equilibrium dissociation constant of the ligand-target pair | K_D | per ligand-target pair, in concentration units | mol/L | [S3, high]
- competitor equilibrium dissociation constant used in the competitive-occupancy term | K_B | per antagonist-target pair | mol/L | [S7, high]
- agonist dose ratio implied by a competitor at the same site | DR | 1 + [B]/K_B | dimensionless | [S7, high]
- Hill slope of the occupancy curve for simple mass-action binding | nH | about 1 | dimensionless | [S3, high]
- concentration multiple of K_D needed for 90 percent occupancy | C90/K_D | 9 | dimensionless | [S3, high]
- mean arterial pressure target against which the occupancy achieved by a noradrenaline infusion is titrated in septic shock | MAP_target | 65 | mmHg | [S4, high]

## 17. Computational realization
An `Occupancy` state record `{ligand_ref, target_ref, site_ref, f_occ, uncertainty, t, equilibrium_assumed, C_site, C_source (measured|modelled), K_D, K_D_source, competitors[]}`, written as a time-indexed state and never as a property of the agent. RT04 (type and unit checker) enforces that f_occ is dimensionless and within 0 to 1 and that C_site and K_D share units (A43); RT05 (semantic validator) refuses an occupancy with no target population, no site and no time or equilibrium declaration, and refuses to carry a literature K_D into a new system without a transport declaration (A45); RT07 computes f_occ from the exposure model and recomputes it when a competitor is added; RT11 (monitor) raises a saturation flag when f_occ exceeds a declared ceiling, so that escalation past the flat part of the curve is visible as added exposure without added effect; RT03 records whether the value was measured or modelled, since the two have different provenance (A13-adjacent). [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. Occupancy supplies the quantitative half of P018 MechanismMatched: a mechanism claim that an agent acts at a named target is testable only if the occupancy achievable at the exposure in use is stated, since an agent at 1 percent occupancy of its nominal target is not acting there in any useful sense [S8, high]. It also feeds P017 ReassessmentRequired, because a response that falls at unchanged computed occupancy points to the target population or its coupling rather than to exposure.

## 19. Executable check
`occupancy(C_site, K_D, competitors, nH)` returns f_occ with propagated uncertainty. It refuses to return a value when the target population is not declared, because a fraction needs a denominator; refuses an f_occ outside 0 to 1; refuses to treat a plasma concentration as a site concentration unless the record declares that substitution; refuses to apply the equilibrium form to a ligand whose half-life is shorter than the binding relaxation time constant, returning the kinetic form instead; and refuses to convert occupancy to a predicted response without a declared efficacy and receptor reserve.

## 20. Falsifier
If, in a system with a measured K_D and a measured site concentration, the bound fraction of a labelled target population diverged systematically from C/(C + K_D) with a Hill slope of 1 and no competitor, cooperativity or multiple site classes present, the occupancy model in this record would be wrong. At instance level: if an agent recorded at 90 percent occupancy produced no change in any response attributable to that target in any system, either the occupancy value or the target assignment is false.

## 21. Competency questions
- What fraction of this target is engaged at the exposure now in use, and how much more engagement can any dose buy?
- Is the response limit occupancy, efficacy, or the size of the target population?
- With an antagonist or an endogenous agonist also present at this site, what agonist concentration restores the occupancy the response needs?

## 22. Axiom bindings
- A01 Contextualized identity: an occupancy value holds for one ligand, one site and one declared system.
- A02 State-time binding: occupancy is time-indexed; an untimed fraction is an equilibrium claim and must say so.
- A34 Semantic determinacy: f_occ has a declared value domain of 0 to 1 and a dimensionless status that validation can check.
- A43 Unit compatibility: concentration and dissociation constant must be in compatible units before the ratio is formed.
- A45 Reference contextuality: occupancy computed from a literature K_D inherits that source's preparation and conditions.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act and on adrenergic transmission (chapter and page to confirm).
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter, including receptor occupancy and target engagement in drug development (edition and page to confirm).
- S3: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter and confounders of the heart-rate response (chapter and page not verified).
- S6: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305.
- S7: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.
- S8: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P017 and P018.

## 24. Known gaps and limitations
Release finding: the definition's two halves describe different objects. "The fraction of a target population bound by a ligand at a given time" is a time-indexed state; "at equilibrium a function of ligand concentration relative to KD" is a model that holds only when binding is fast relative to concentration change. For short-lived agents such as noradrenaline the second clause is an approximation the record must flag rather than apply, and the class would be cleaner if the equilibrium clause were an attribute rather than part of the definition. Second finding: the parent is the upper-level Quality rather than a BCSO class, so nothing in the ontology states that occupancy is borne by a target population and bounded 0 to 1; the record carries that in fields 4 and 16 and BCSOR:117 to BCSO:0529 carries the bearer. Third: there is no relation in this release for "computed from a model" as distinct from BCSOR:101 derived from, so the difference between a measured and a modelled occupancy lives in an attribute, not in the graph. Wanted links: BCSOR:018 BCSO:0572 Target residence time, Tier 3 (which sets whether the equilibrium form may be used at all); BCSOR:027 BCSO:0563 Hill coefficient, Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
