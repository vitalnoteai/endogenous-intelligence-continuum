---
id: BCSO:0528
label: Partial agonist
module: M20
parent: BCSO:0517
constraints: A01, A05, A45, A53
predicates: none
links:
  - BCSOR:120 BCSO:0635 | binds: a partial agonist occupies the receptor's recognition site
  - BCSOR:122 BCSO:0529 | acts at: the receptor is where its submaximal action begins
  - BCSOR:018 BCSO:0521 | constrained by: submaximal efficacy caps the response it can produce
  - BCSOR:043 BCSO:0517 | a partial agonist interacts with a full agonist, raising low activity and capping high activity
  - BCSOR:121 BCSO:0312 | modulates: in a low-reserve system it behaves as an antagonist, lowering the effective gain of the native signal
---
# BCSO:0528 Partial agonist

## 1. Identity
ID BCSO:0528, label Partial agonist, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0517 Agonist.
Frozen definition: "An agonist that cannot produce the system's maximal response even at full occupancy, and so reduces full-agonist responses when co-present."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A role: Agonist with efficacy sufficient for a response but insufficient for the system maximum. Because the system's maximum is part of the definition, the role is system-relative: the same ligand is a full agonist in a high-reserve tissue and a partial agonist, or an antagonist, in a low-reserve one [S1, high]. Parent Agonist BCSO:0517 fits.

## 3. Scope and distinctions
An instance is a named ligand with a submaximal ceiling at a named receptor in a named system: beta-blockers with intrinsic sympathomimetic activity such as pindolol at beta adrenoceptors, buprenorphine at mu opioid receptors, aripiprazole at dopamine D2 receptors.
- Full agonist (BCSO:0560, Tier 3): reaches the system maximum; the reference against which intrinsic activity is measured.
- Antagonist BCSO:0518: produces no response of its own. A partial agonist reduces a full agonist's response, so it behaves as an antagonist in the presence of strong drive, but it raises the response above baseline when drive is low, which an antagonist never does. This dual behaviour is the class's clinical point [S1, high].
- Negative allosteric modulator (BCSO:0545, Tier 2): also ceiling-limited, but acts at a distinct site and does not produce its own response.
- Inverse agonist (BCSO:0541, Tier 2): drives below baseline; a partial agonist stays above it.
- Partial response BCSO:0151: a clinical response category, nothing to do with this class; the vocabularies sound alike and must not be joined.

## 4. Necessary conditions
- Positive efficacy, inherited from Agonist: a response above baseline at adequate occupancy.
- A ceiling below the system maximum at full occupancy, measured against a named full agonist in the same system (A45).
- Reduction of a full agonist's response when co-present, which follows from the first two and is the definition's second clause.

## 5. Required attributes
- `entity_ref`, `receptor_ref`, `reference_full_agonist`, `intrinsic_activity` (alpha, 0 < alpha < 1) or `tau` of order 1, `system_ref` with its reserve state, `K_A`, `response_measure`, and a note of the native drive level at which the agent switches from net stimulation to net inhibition.

## 6. Connections
- is_a BCSO:0517 Agonist (frozen parent).
- binds (BCSOR:120) BCSO:0635 Receptor: at the same site as the full agonist, which is why it competes.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the receptor whose submaximal activation it produces.
- constrained by (BCSOR:018) BCSO:0521 Efficacy: the ceiling is an efficacy fact, not a dosing fact, so no dose reaches the full-agonist maximum.
- interacts with (BCSOR:043) BCSO:0517 Agonist: co-presence gives the characteristic stabilising behaviour, raising a low response and capping a high one.
- modulates (BCSOR:121) BCSO:0312 Gain: in a low-reserve system, occupying sites with submaximal efficacy lowers the effective gain of the native signal.
- Incoming: Efficacy BCSO:0521 and Concentration-response relationship BCSO:0520 are where its signature (depressed asymptote) is read.

## 7. Domain profile bindings
Not warranted: external vocabularies code agents as agonists or antagonists of a receptor class and have no slot for a system-relative intrinsic activity, so a code would assert the wrong thing in low-reserve tissue. [authoring judgment]

## 8. Physiological exemplar
A patient taking a beta-blocker with intrinsic sympathomimetic activity who then bleeds. At rest, the partial agonist supports a modest beta-1 drive, so resting heart rate falls less than with a pure antagonist; during haemorrhage, when endogenous catecholamine drive is high, the same agent occupies beta-1 sites with submaximal efficacy and caps the chronotropic response, so the expected tachycardia of class II haemorrhage (15 to 30 percent blood volume loss) is blunted much as with a pure antagonist [S1, high] [S2, high]. The teaching point of the class is exactly this reversal: the same drug supports the response when drive is low and limits it when drive is high.

## 9. Failure and pathophysiology
The role's ceiling is its failure mode when maximal response is what the patient needs: no dose of a partial agonist achieves the full effect, so escalation is futile and only adds off-target exposure (A05, action is not success) [S1, high]. In the presence of a full agonist the partial agonist is a competitive brake, which is dangerous when the full agonist is the therapy: a partial agonist on board reduces the achievable effect of an administered full agonist at the same receptor [S3, high]. The role also changes with the system: tissue damage, receptor loss or desensitization reduces reserve, and an agent that behaved as a full agonist can start behaving as a partial one with no change in the drug [S1, high].

## 10. Observables and measurement
Signature: a concentration-response curve whose upper asymptote is below that of a named full agonist in the same system, with intrinsic activity alpha = Emax,partial/Emax,full between 0 and 1 (dimensionless); plus a rightward shift with depression of the full agonist's curve when both are present [S4, high]. Procedure: paired curves in one preparation, with the reserve state established by partial irreversible receptor inactivation [S5, moderate]. Limits: alpha measured in one tissue does not transfer, so a bedside claim about partial agonism is system-dependent and should be graded accordingly (A53).

## 11. Temporal behaviour
No distinctive kinetics of its own: onset and offset follow exposure and binding as for any agonist. The behaviour switch, from net stimulation to net inhibition, follows the native drive level rather than time, so it can occur within minutes as a patient's endogenous catecholamine drive rises during bleeding, with no change in drug concentration [S1, high] [authoring judgment].

## 12. Clinical reasoning use
Question: can this agent reach the response this patient needs, and what does it do to the agent that could? The class answers both, and it explains observations that look contradictory: a drug that raises heart rate in a resting outpatient and blunts it in a bleeding one. Ignoring the class produces futile escalation at the ceiling and unexplained resistance to a full agonist given alongside [S1, high] [S3, high].

## 13. Intervention and pharmacological evidence
Partial agonism is used therapeutically where a ceiling is a safety feature: buprenorphine's ceiling on respiratory depression relative to full mu agonists is the standard case, and it also explains the precipitated withdrawal seen when it displaces a full agonist from the receptor [Evidence: mechanistic] [S1, high] [S3, high]. The operational model supplies the quantitative prediction that the same ligand is an agonist in high-reserve and an antagonist in low-reserve tissue, which is the formal basis for the class's context dependence [Evidence: mechanistic] [S6, high].

## 14. Non-biological realization
A bounded steering signal that raises a behaviour when its baseline rate is low and caps it when the native drive is high: a clamp that both floors and ceilings a module's output, rather than a gain that scales it without limit. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
With intrinsic activity alpha, E_partial = alpha·Emax·f_occ, so the ceiling is alpha·Emax however high the concentration. In the operational model a partial agonist is tau of order 1, giving Emax,obs = Emax·tau/(1 + tau), which for tau = 1 is half the system maximum. Co-present with a full agonist F, the response is the occupancy-weighted sum E = Emax·(tau_P·f_P + tau_F·f_F)/(1 + tau_P·f_P + tau_F·f_F), which rises above baseline when f_F is small and falls below the full-agonist-alone value when f_F is large: the crossover is the net-stimulation to net-inhibition switch [S6, high] [S4, high].

## 16. Parameters and ranges
- intrinsic activity relative to a named full agonist | alpha | 0 < alpha < 1 by definition of partial agonism | dimensionless | [S4, high]
- operational efficacy of a partial agonist | tau_P | of order 1, typically about 0.1 to 10 | dimensionless | [S6, high]
- observed ceiling as a fraction of the system maximum | E_max,obs/E_max | tau_P/(1 + tau_P) | dimensionless | [S6, high]
- full-agonist occupancy at which net effect switches from stimulation to inhibition | f_F,crossover | where tau_F·f_F equals tau_P·f_P at matched occupancy; system-specific | dimensionless | [authoring judgment]
- blood loss class in which the capped chronotropic response misleads | L_classII | 15 to 30 | percent of blood volume | [S2, high]

## 17. Computational realization
A `PartialAgonistRole` edge extending the agonist edge with `{alpha, reference_full_agonist, tau_P, system_reserve_state}`. RT04 (type and unit checker) enforces 0 < alpha < 1 and dimensionless tau; RT05 (semantic validator) refuses an alpha asserted without a reference full agonist and system (A45), and refuses to predict a full-agonist-level response from any dose of a partial agonist; RT07 computes the co-presence response with the weighted-occupancy form rather than by adding effects; RT08 (planner) is blocked from proposing escalation past the declared ceiling; RT11 (monitor) reports a response plateau at the predicted ceiling as expected behaviour rather than as nonresponse, so that P017 is not triggered spuriously. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. It matters to P017 ReassessmentRequired, whose trigger is nonresponse after adequate exposure: a plateau at a partial agonist's predicted ceiling is adequate exposure with an expected response, not nonresponse, and a profile that misses the distinction will reopen the differential for no reason [S7, high]. It also matters to P007 ActionAdmissible when a planned full agonist shares a receptor with a partial agonist already on board.

## 19. Executable check
`partial_agonist_response(conc, alpha, K_A, full_agonist_state)` returns the predicted response and the net direction relative to the full agonist alone. It refuses alpha outside the open interval 0 to 1; refuses a prediction above alpha·Emax at any concentration; refuses to classify an entity as a partial agonist without a named reference full agonist in the same system; and refuses to report a ceiling plateau as nonresponse.

## 20. Falsifier
If a concentration high enough to saturate the receptor produced the same maximal response as a named full agonist in the same system, the agent is not a partial agonist there. Conversely, if co-administration with a full agonist left the full agonist's maximum untouched while the agent clearly occupied the same site, the competition claim in the definition's second clause is wrong for that pair.

## 21. Competency questions
- Is the response to this agent at its ceiling, and is that ceiling below what the patient needs?
- With this agent on board, what is the achievable effect of a full agonist at the same receptor?
- Has a change in system reserve turned a full agonist into a partial one for this patient?

## 22. Axiom bindings
- A01 Contextualized identity: partial agonism is asserted relative to a declared system and reference agonist.
- A05 Action is not success: dose escalation of a partial agonist does not produce the full response.
- A45 Reference contextuality: intrinsic activity names its reference full agonist and preparation.
- A53 Scale binding: an intrinsic activity measured in one tissue is not projected to another without a reserve model.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, partial agonism and beta-adrenoceptor antagonists (chapter and page to confirm).
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, classes of haemorrhage and the blunted heart-rate response under rate-limiting medication (chapter and page not verified).
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and opioid chapters (edition and page to confirm).
- S4: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S5: Furchgott RF, 1966, The use of beta-haloalkylamines in the differentiation of receptors and in the determination of dissociation constants of receptor-agonist complexes, Advances in Drug Research 3:21 to 55; page range not independently verified.
- S6: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S7: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P007 and P017.

## 24. Known gaps and limitations
Release finding: the definition is system-relative ("the system's maximal response") but the class sits in the hierarchy as though it were a property of the ligand; a profile must therefore record the system with every partial-agonist assertion, and the release gives no attribute for the system's reserve state, which is what decides the classification. Receptor reserve BCSO:0557, the class that explains the context dependence, is Tier 2 while this class is Tier 1, so the explanation is out of scope for linking here. The definition's second clause, "reduces full-agonist responses when co-present", holds for competition at a shared site and would not hold for a partial agonist acting at a separate site on a different receptor population, which the wording does not exclude. Wanted links: BCSOR:027 BCSO:0557 Receptor reserve, Tier 2; BCSOR:117 BCSO:0564 Intrinsic activity, Tier 3; BCSOR:065 BCSO:0560 Full agonist, Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
