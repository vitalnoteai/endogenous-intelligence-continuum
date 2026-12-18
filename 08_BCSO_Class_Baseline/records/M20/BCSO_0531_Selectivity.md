---
id: BCSO:0531
label: Selectivity
module: M20
parent: Quality
constraints: A01, A21, A34, A43, A45
predicates: none
links:
  - BCSOR:101 BCSO:0516 | derived from: selectivity is computed as a ratio of affinities across targets
  - BCSOR:101 BCSO:0530 | derived from: it may equally be computed as a ratio of potencies for two effects
  - BCSOR:027 BCSO:0579 | moderated by: exposure decides whether a selectivity ratio is clinically realised
  - BCSOR:103 BCSO:0529 | is about: a selectivity claim is always about a named pair of targets
  - BCSOR:117 BCSO:0574 | quality of: selectivity is a quality of the administered agent, not of a target
---
# BCSO:0531 Selectivity

## 1. Identity
ID BCSO:0531, label Selectivity, module M20 Pharmacodynamics & Modulation, RC-3.0 parent Quality.
RC-3.0 definition: "The degree to which an agent acts on one target rather than others at relevant concentrations, expressed as a ratio of affinities or potencies; concentration-dependent."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A quality of an agent, expressed as a dimensionless ratio over a named pair or set of targets, and valid only over a stated concentration range. The definition's final clause makes concentration dependence part of the concept rather than a caveat. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a ratio for a named agent over named targets at a named concentration range: metoprolol's beta-1 over beta-2 ratio, noradrenaline's alpha-1 over beta-2 preference, an inhibitor's on-target over off-target IC50 ratio.
- Pharmacological specificity (BCSO:0552, Tier 2): whether an agent acts through one mechanism at any concentration. Selectivity is "acts here first"; specificity is "acts only here". The release separates them, and the separation matters because almost no agent is specific while many are usefully selective [S1, high].
- Affinity BCSO:0516 and Potency BCSO:0530: the per-target quantities from which the ratio is built.
- Off-target effect BCSO:0527: what happens when the ratio is insufficient at the concentration reached. Selectivity is a disposition, the off-target effect a realized outcome.
- Polypharmacology (BCSO:0554, Tier 2): the positive framing of low selectivity, where multi-target action is intended.
- Diagnostic specificity BCSO:0375: unrelated, and the release's own note in the specificity class warns about the collision.

## 4. Necessary conditions
- At least two named targets. A single-target claim cannot be a selectivity claim (A34).
- Comparable measures for each target, from comparable assays (A43, A45).
- A declared concentration range over which the claim is made, since the ratio's clinical realisation depends on where exposure sits relative to both constants.

## 5. Required attributes
- `agent_ref`, `target_a_ref`, `target_b_ref`, `measure` (affinity ratio, potency ratio), `ratio_value` with uncertainty, `assay_method` for both, `concentration_range_of_validity`, `clinical_exposure_reference`, `source_ref`.

## 6. Connections
- is_a Quality (upper level, not one of the 300).
- derived from (BCSOR:101) BCSO:0516 Affinity: the standard form is K_B/K_A across two targets.
- derived from (BCSOR:101) BCSO:0530 Potency: a functional ratio of EC50 or IC50 values is the alternative form, and the two do not always agree.
- moderated by (BCSOR:027) BCSO:0579 Exposure: a 100-fold ratio is irrelevant if the concentration reached saturates both targets, and decisive if it sits between them.
- is about (BCSOR:103) BCSO:0529 Pharmacological target: the claim is defined over a pair of targets, not over an agent alone.
- quality of (BCSOR:117) BCSO:0574 Administered agent: the ratio inheres in the agent, while which targets it is computed over, and over what concentration range, are declared in the record.
- Incoming: Off-target effect BCSO:0527 is constrained by it; Pharmacological target BCSO:0529 is constrained by it.

## 7. Domain profile bindings
Not warranted: external vocabularies describe agents as selective in free text or in class names, without a machine-readable ratio, target pair or concentration range, so no clean code exists for the quantity. [authoring judgment]

## 8. Physiological exemplar
A patient on metoprolol who presents in haemorrhagic shock. Metoprolol is beta-1 selective rather than beta-1 specific: at ordinary doses it occupies cardiac beta-1 receptors substantially more than airway beta-2 receptors, and as dose or exposure rises the beta-2 occupancy becomes material, which is why the label carries a bronchospastic-disease warning and why clinicians distinguish cardioselective from cardiospecific [S1, high] [S2, moderate]. Published ratios at cloned human beta adrenoceptors put metoprolol's beta-1 preference at roughly one to two orders of magnitude, with the exact figure dependent on the assay [S3, low]. On the agonist side, noradrenaline's relative lack of beta-2 action compared with adrenaline is the selectivity statement that explains why it raises vascular resistance without the peripheral vasodilatation adrenaline can produce [S1, high] [S4, moderate].

## 9. Failure and pathophysiology
Selectivity erodes with concentration, which is the definition's own clause and the dominant failure mode: in overdose, in accumulation from reduced hepatic or renal clearance, or in a patient whose exposure exceeds the assumption behind the dose, a selective agent becomes a multi-target one [S1, high] [S5, high]. It also erodes with target state: receptor downregulation at the intended target reduces the effect there while leaving unintended targets unchanged, so the effective ratio worsens. Reasoning failures: quoting a ratio from binding data while the clinical effect runs through a functional pathway with different amplification at each target, so the functional ratio differs from the binding ratio; and treating selectivity as a property of the agent alone, with no concentration attached [S6, high].

## 10. Observables and measurement
Observable: a dimensionless ratio, with its component constants. Procedures: parallel binding assays at each target under matched conditions, giving K_B/K_A; or parallel functional assays giving an EC50 or IC50 ratio; or in vivo, the dose separation between the intended effect and the first off-target effect [S6, high] [S5, high]. Limits: ratios from different laboratories and preparations are not comparable; a binding ratio does not predict a functional ratio where receptor reserve differs between the two tissues; and a ratio quoted without its concentration range cannot be used for dosing [S1, high].

## 11. Temporal behaviour
The ratio itself is time-invariant for a given pair and assay, but its clinical realisation moves with exposure, so selectivity is effectively lost during accumulation and regained during washout [S5, high]. For an irreversible agent at one of the two targets, apparent selectivity grows with time of exposure, because the irreversible side accumulates occupancy while the reversible side does not [S1, high].

## 12. Clinical reasoning use
Question: at this patient's actual exposure, is this agent still acting mainly where we intend? The answer sets the dose ceiling and the harm-monitoring plan, and it tells you whether a recognised adverse effect calls for a more selective agent or for a different mechanism. The error from ignoring the class is to carry a selectivity claim from the label into a patient whose clearance is halved, which is precisely the shock patient with hepatic and renal hypoperfusion [S5, high] [S1, high].

## 13. Intervention and pharmacological evidence
Agent choice in reversible airways disease rests on selectivity: cardioselective beta-blockers are preferred and are not absolutely contraindicated, with systematic review evidence of small average changes in FEV1 in mild to moderate disease [Evidence: observational] [S7, moderate], while the label's bronchospastic warning reflects the loss of selectivity at higher doses [Evidence: guideline] [S2, moderate]. More broadly, the response to a recognised off-target hazard is selectivity redesign rather than dose limitation alone, which is why selectivity ratios are reported in development [Evidence: expert consensus] [S5, high].

## 14. Non-biological realization
Targeting precision of an intervention: the effect on the intended feature relative to the effect on other features, which falls as intervention strength rises, so a precise edit at low strength becomes a blunt one at high strength. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Selectivity S = K_B/K_A for two targets A (intended) and B (unintended), or S_f = EC50_B/EC50_A for the functional form. Realised selectivity at concentration C is the occupancy ratio f_A/f_B = [C/(C + K_A)]·[(C + K_B)/C] = (C + K_B)/(C + K_A), which equals S when C << K_A and tends to 1 as C >> K_B: the useful window is K_A < C < K_B, and its width in log units is log10 S. The off-target engagement concentration is C_off = K_B·f_B*/(1 - f_B*) for an off-target response threshold f_B* [S6, high] [S1, high].

## 16. Parameters and ranges
- selectivity ratio from affinities | S | K_B/K_A; > 1 favours the intended target | dimensionless | [S6, high]
- functional selectivity ratio | S_f | EC50_B/EC50_A, which may differ from S where reserve differs between tissues | dimensionless | [S6, high]
- width of the usable concentration window | log10 S | log10 of the ratio; 2 means a hundredfold window | log10 units | [S6, high]
- realised occupancy ratio at concentration C | r(C) | (C + K_B)/(C + K_A), falling toward 1 as C rises | dimensionless | [S6, high]
- metoprolol beta-1 over beta-2 preference at cloned human receptors | S_metoprolol | roughly 10 to 100, assay dependent; values to confirm per assay | dimensionless | [S3, low]
- noradrenaline infusion range over which the alpha-1 preference is exploited (weight-based bedside range from common practice, not stated on the US label, which doses 8 to 12 then 2 to 4 microgram/min) | D_NA | 0.01 to 1 | microgram/kg/min | [authoring judgment]

## 17. Computational realization
A `Selectivity` record `{agent_ref, target_a_ref, target_b_ref, measure, ratio, uncertainty, method_a, method_b, concentration_range, source_ref}`, with a derived function that returns realised selectivity at a given exposure rather than the bare ratio. RT04 (type and unit checker) enforces that both constants share units before the ratio is formed (A43); RT05 (semantic validator) refuses a selectivity assertion naming fewer than two targets, refuses to mix a binding constant with a functional one in one ratio without declaring it, and refuses a ratio quoted with no concentration range (A45); RT07 computes the realised ratio at the modelled exposure and raises the off-target engagement concentration as a dose boundary; RT11 (monitor) carries the off-target observables as harm channels (A21) whenever exposure approaches that boundary. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. Realised selectivity at the current exposure is a safety input to P007 ActionAdmissible when an escalation would cross an off-target engagement concentration, and a selectivity ratio carried from an in vitro assay to a patient is a mapping-entitlement question for P012 MappingEntitled, whose text inherited from RC-2.2 requires mapping kind, boundary conditions and evidence to meet the profile contract [S8, high].

## 19. Executable check
`realised_selectivity(agent, exposure)` returns the occupancy ratio at that exposure with the usable window. It refuses to report selectivity for a single target; refuses to combine constants from incompatible assays or units; refuses to report a bare ratio without the concentration range in which it holds; refuses to claim specificity from a finite ratio, however large; and refuses to treat a binding ratio as a functional one when the two tissues' reserve states differ or are unknown.

## 20. Falsifier
If, at a concentration well inside the claimed selective window, the effect attributable to the unintended target was as large as at the intended one, the ratio is wrong for this system. If raising the concentration far above both constants did not erode the apparent selectivity at all, the agent is not acting through simple competition at the two sites and the ratio does not describe its behaviour.

## 21. Competency questions
- At this patient's exposure, how much of this agent's action is at the intended target?
- How wide is the concentration window between intended and off-target engagement, and where in it is the current regimen?
- Would a more selective agent remove this adverse effect, or does it arise at the intended target?

## 22. Axiom bindings
- A01 Contextualized identity: a selectivity claim names its target pair, assay and concentration range.
- A21 Adverse response monitoring: the off-target side of the ratio defines the harm channels monitored alongside benefit, and the hazards of those targets (BCSO:0288) enter the monitoring plan.
- A34 Semantic determinacy: the ratio needs declared measure type, dimensionless status and value domain.
- A43 Unit compatibility: both constants must share units and measure type before the ratio is formed.
- A45 Reference contextuality: the preparations and assays behind both constants are part of the claim.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, selectivity and beta-adrenoceptor antagonists (chapter and page to confirm); not verified online in this pass.
- S2: Metoprolol tartrate tablets, US prescribing information, DailyMed, National Library of Medicine; bronchospastic disease warning and relative cardioselectivity statement (label version and revision date to confirm); not verified online in this pass.
- S3: Baker JG, 2005, The selectivity of beta-adrenoceptor antagonists at the human beta1, beta2 and beta3 adrenoceptors, British Journal of Pharmacology 144(3):317 to 322; the ratio quoted here is an order-of-magnitude reading and individual constants were not independently re-verified.
- S4: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology and dosage sections (label version and revision date to confirm); not verified online in this pass.
- S5: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and toxicity chapters (edition and page to confirm); not verified online in this pass.
- S6: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S7: Salpeter S, Ormiston T and Salpeter E, 2005, Cardioselective beta-blockers for reversible airway disease, Cochrane Database of Systematic Reviews, issue 4, CD002992; effect sizes not re-extracted for this record.
- S8: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007 and P012.

## 24. Known gaps and limitations
Release finding: the definition allows the ratio to be formed from affinities or from potencies without requiring the record to say which, yet the two can differ by orders of magnitude where receptor reserve differs between the two tissues; the record carries the measure type as a required attribute and a later release should put it in the definition. Second finding: selectivity is inherently a set-valued quality over many targets, while the definition and the usual practice reduce it to a pair; a profile needing a panel has to hold several records with no class for the panel itself. Third: the sibling class Pharmacological specificity BCSO:0552, which carries the "acts only here" reading this record must contrast with, is Tier 2, so the contrast cannot be linked. Wanted links: BCSOR:033 BCSO:0552 Pharmacological specificity, Tier 2; BCSOR:117 BCSO:0554 Polypharmacology, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
