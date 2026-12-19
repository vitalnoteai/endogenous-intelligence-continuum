---
id: BCSO:0551
label: Pharmacological antagonism
module: M20
parent: BCSO:0146
constraints: A01, A16, A18, A43, A45
predicates: none
links:
  - BCSOR:126 BCSO:0116 | counteracts: an antagonism is chosen to oppose a named maintained mechanism, which is the rationale the record must carry
  - BCSOR:026 BCSO:0519 | mediated by: in the target-level kinds the reduction is mediated by binding at a shared or distinct site
  - BCSOR:111 BCSO:0636 | inhibits: the agonist-driven receiver state change is reduced, whatever the route
  - BCSOR:028 BCSO:0150 | manifests as: at the bedside an unrecognised antagonism presents as nonresponse to an adequate dose of the agonist
  - BCSOR:018 BCSO:0548 | constrained by: for the competitive kinds the degree of antagonism is set by the relative occupancy of the shared site
---
# BCSO:0551 Pharmacological antagonism

## 1. Identity
ID BCSO:0551, label Pharmacological antagonism, module M20 Pharmacodynamics & Modulation, RC-3.0 parent BCSO:0146 Interaction.
RC-3.0 definition: "A process in which one agent reduces the effect of another, at the same target or through other targets, mechanisms or chemical neutralisation."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A process, and specifically an interaction: it has two agents, a declared effect of one that is reduced, and a route. The release parent Interaction BCSO:0146 fits, since that class is defined as a relation in which one intervention or process changes the effect of another. The genus is deliberately route-agnostic, which is what lets its subkinds differ in everything except the direction of the result. [authoring judgment]

## 3. Scope and distinctions
An instance names both agents, the affected effect, and the route: metoprolol reducing the chronotropic effect of circulating catecholamines at cardiac beta-1 adrenoceptors (competitive, same target); naloxone reducing opioid respiratory depression at mu receptors (competitive); glucagon restoring inotropy in beta-blocker poisoning by raising cyclic AMP through a different receptor (physiological, different target); a chelator binding a metal before it reaches any target (chemical).
- Antagonist BCSO:0518: the entity role. This class is the process; the pair is the standard role-process split in this module, and the roles are not interchangeable because physiological and chemical antagonism have agents that are not ligands at the affected agent's target.
- Competitive antagonism BCSO:0537, Non-competitive antagonism BCSO:0546, Irreversible antagonism BCSO:0542, Physiological antagonism BCSO:0553, and at Tier 3 Chemical antagonism BCSO:0559, Functional antagonism BCSO:0561 and Uncompetitive antagonism BCSO:0573: the subkinds, separated by route and by surmountability. A record that cannot say which subkind applies can still assert this genus, which is the genus's main use.
- Pharmacodynamic interaction BCSO:0407 and Pharmacokinetic interaction BCSO:0408: the broader interaction classes. Antagonism is the opposing-direction case of the first; an interaction that reduces an effect by lowering exposure is pharmacokinetic and is not antagonism in this sense, a distinction that matters because the remedies differ (more agonist versus a changed regimen).
- Sub-additivity BCSO:0426: a quantitative combination finding against a reference model. Antagonism here is a mechanistic claim, not a deviation from additivity, and the two are often confused in combination analysis.
- Inverse agonism (BCSO:0541): reduces constitutive activity with no second agent needed, so it is not an interaction and falls outside this class.
- Tolerance BCSO:0076 and Desensitization BCSO:0328: the system reduces its own response over time. No second agent, so not antagonism.

## 4. Necessary conditions
- Two agents, or one agent and one endogenous signal, with the effect of one declared as the affected effect (A16 supplies the declaration for the therapeutic case).
- A reduction in that effect relative to a stated comparator: the same agonist concentration without the antagonist present.
- A route: the same target, another target, a downstream convergence, or chemical combination. The definition requires one of these; "reduces the effect" with no route is a finding, not an antagonism.
- Comparable units and conditions for the comparison, since "reduces" is a quantitative claim (A43).

## 5. Required attributes
- `antagonist_ref`, `affected_agent_ref`, `affected_effect` with observable and unit, `route` (same target, other target, downstream, chemical), `target_ref` where applicable, `surmountable` (boolean, with the evidence), `K_B` or `pA2` where the kind supports it, `magnitude` (dose ratio or fractional reduction), `system_ref`, `time` course of onset and offset, `reversibility`.

## 6. Connections
- is_a BCSO:0146 Interaction (release parent).
- counteracts (BCSOR:126) BCSO:0116 Mechanism: a therapeutic antagonism is chosen because a named mechanism is maintaining the problem, and this link carries that rationale; in a diagnostic record the target may instead be a Mechanism hypothesis BCSO:0114, which the relation's range allows.
- mediated by (BCSOR:026) BCSO:0519 Binding: for competitive, non-competitive, irreversible and allosteric kinds, binding is the mediating step; the link is explicitly not asserted for the chemical and physiological kinds, which is noted in field 24 as a limitation of a single genus-level link.
- inhibits (BCSOR:111) BCSO:0636 Signal transduction: what is reduced, at whatever level the route acts, is the conversion of the agonist's presence into a receiver state change.
- manifests as (BCSOR:028) BCSO:0150 Nonresponse: clinically, unrecognised antagonism is seen as a failure to meet a response criterion at an apparently adequate dose, which is the commonest way it enters a clinical record.
- constrained by (BCSOR:018) BCSO:0548 Occupancy: for the same-target kinds, the achieved reduction is a function of the two ligands' relative occupancy, which is why raising the agonist can restore the response in the competitive case.
- Incoming: Antagonist BCSO:0518 is the entity role realized in this process; Competitive antagonism BCSO:0537, Non-competitive antagonism BCSO:0546, Irreversible antagonism BCSO:0542 and Physiological antagonism BCSO:0553 are its subkinds; Negative allosteric modulator BCSO:0545 realizes its action here.

## 7. Domain profile bindings
Not warranted: drug interaction terminologies code pairs of substances and a severity, not the mechanism by which one reduces the other's effect, and the route distinction is the whole content of this class. [authoring judgment]

## 8. Physiological exemplar
A patient in haemorrhagic shock who takes metoprolol. The endogenous agonist is noradrenaline released by baroreflex activation; the antagonist occupies cardiac beta-1 adrenoceptors; the affected effect is the chronotropic and inotropic arm of compensation, so the heart-rate rise expected with a 15 to 30 percent blood volume loss is blunted or absent [S1, high] [S2, high]. The antagonism is competitive at that target, so it is in principle surmountable: raising the catecholamine concentration shifts the response back, by a dose ratio of 1 + [B]/K_B [S3, high]. The clinically important consequence is epistemic rather than haemodynamic: heart rate stops being a usable compensation channel, and the baseline's standing lesson applies, that heart rate alone is not a valid control-effort signal [S4, moderate]. In the same patient a different antagonism may be wanted: glucagon in severe beta-blocker toxicity raises cardiac cyclic AMP through the glucagon receptor, which is physiological antagonism BCSO:0553, a different route to the same opposition [S5, moderate].

## 9. Failure and pathophysiology
Antagonism fails, or misleads, in characteristic ways. A competitive antagonism is surmounted when the agonist concentration rises, so the degree of block is not a constant of the prescription but a function of the moment, and in shock the agonist concentration is both high and changing [S3, high]. An insurmountable antagonism is not relieved by more agonist at all, so the same clinical move that works in one case is futile in the other [S6, high]. Chronic blockade produces receptor up-regulation, so abrupt withdrawal gives rebound of the antagonised function [S1, high]. And the opposite error is as costly: treating a reduced effect as antagonism when it is reduced exposure leads to escalating the agonist when the regimen needed changing [S6, high].

## 10. Observables and measurement
In vitro, the three signatures are: a parallel rightward shift of the agonist curve with an intact maximum (competitive), summarised as a dose ratio and by Schild regression as pA2; a depressed maximum (non-competitive or irreversible); and a bounded, saturating shift (allosteric) [S3, high] [S7, high]. Clinically, the measurement is the absence of an expected response, quantified against the response criterion in use, plus the time course of recovery after the antagonist is stopped: exposure-limited for reversible agents, resynthesis-limited for irreversible ones [S1, high] [S6, high]. Units: the affected effect's own units; dose ratio dimensionless. Limits: in a patient, antagonism is inferred rather than measured, since the counterfactual response without the antagonist is unavailable (A45 and the comparator must be declared) [authoring judgment].

## 11. Temporal behaviour
Onset follows the antagonist's occupancy of its locus, minutes for an intravenous agent such as esmolol, whose blood half-life is about 9 minutes, and hours for an oral agent at steady state [S8, moderate] [S1, high]. Offset follows exposure for reversible antagonism and target resynthesis, hours to days, for irreversible antagonism, independently of clearance [S6, high]. Chemical antagonism acts before distribution and so can be essentially immediate and non-recoverable for the neutralised fraction [S6, high].

## 12. Clinical reasoning use
Question: is this patient's missing response a blocked pathway, and if so can the block be overcome? The genus answers the first half and the subkind answers the second, which is why a record should assert the genus even when the kind is unknown. Ignoring the class produces the masked-compensation error already recorded in this baseline: a beta-blocked patient looks less compensated than they are on heart rate, and a normal heart rate is read as reassurance (A08-adjacent) [S2, high] [S4, moderate]. It also produces futile escalation, when more agonist is given against an insurmountable block [S6, high].

## 13. Intervention and pharmacological evidence
Trauma guidance states that normal vital signs do not exclude significant blood loss, specifically in patients on rate-limiting drugs, which is the guideline-level expression of this class in the shared case [Evidence: guideline] [S2, high]. Naloxone for opioid toxicity is the clearest therapeutic use of competitive antagonism and, because its duration is shorter than that of many agonists, requires repeat dosing or infusion, which is the surmountability argument in practice [Evidence: expert consensus] [S6, high]. Schild analysis remains the standard method for establishing that an interaction is simple competition and for estimating antagonist affinity independently of the agonist used [Evidence: mechanistic] [S3, high]. High-dose glucagon in beta-blocker poisoning is recommended on mechanistic and case-series grounds rather than on randomised evidence [Evidence: expert consensus] [S5, moderate].

## 14. Non-biological realization
Any mechanism by which one control input cancels another: a guard that occupies the slot a signal would use, a second controller pushing the same variable the other way, or a sanitiser that neutralises an input before it arrives. The engineering question the class forces is the same one it forces in pharmacology: can the blocked signal be made to win by being made stronger, or not? Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Let E_A(C) be the agonist's response function and E_A|B(C) the response in the presence of the second agent. Antagonism holds when E_A|B(C) < E_A(C) over a declared range, with the route fixing the form. Same-site competition: f_occ = (C/K_D)/(1 + C/K_D + B/K_B), giving the dose ratio DR = 1 + B/K_B and the Schild relation log(DR - 1) = log B - log K_B with unit slope. Insurmountable block at the target: E_max,obs = E_max·(1 - f_occ,B) once spare receptors are exhausted. Allosteric: DR = (1 + B/K_B)/(1 + alpha·B/K_B), bounded by 1/alpha. Physiological antagonism composes at the level of the shared output, E_total = E_A + E_B with the two contributions of opposite sign, and not at the level of occupancy at all, which is why no dose ratio exists for it [S3, high] [S7, high] [S6, high].

## 16. Parameters and ranges
- antagonist equilibrium dissociation constant | K_B | per antagonist-target pair, in concentration units | mol/L | [S3, high]
- agonist dose ratio produced by a competitive antagonist | DR | 1 + [B]/K_B | dimensionless | [S3, high]
- Schild plot slope expected for simple competition | m_Schild | 1 | dimensionless | [S3, high]
- occupied fraction of the shared site by the antagonist | f_occ | 0 to 1, with the agonist's share reduced accordingly | dimensionless | [S7, high]
- esmolol blood half-life, bounding the offset of a titratable beta-1 antagonism | t_half_esmolol | about 9 | min | [S8, moderate]
- blood loss at which an unblocked patient usually shows tachycardia, blunted under beta-blockade | L_classII | 15 to 30 | percent of blood volume | [S2, high]
- mean arterial pressure target against which an antagonised pressor response is judged in septic shock | MAP_target | 65 | mmHg | [S9, high]

## 17. Computational realization
A `PharmacologicalAntagonism` interaction record `{antagonist_ref, affected_agent_ref, affected_effect, route, target_ref, surmountable, magnitude, K_B, system_ref, t_onset, t_offset, evidence_ref}`, written as a process between two agents rather than as a property of either. RT05 (semantic validator) refuses an antagonism with no affected effect and no route, and refuses to infer surmountability from the genus; RT07 computes the dose ratio only where the route is same-site competition and otherwise returns the appropriate insurmountable or bounded form; RT11 (monitor) marks the response channels that the antagonism renders uninformative, which is how the masked-compensation error is prevented, and watches for rebound after withdrawal (A21-adjacent); RT09 (assurance kernel) treats an active antagonism of a pathway on which a planned intervention depends as a declared blocking condition (A18); RT02 (case state) carries it as an interaction edge so that the diagnosis-to-treatment path can read it. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. An active antagonism changes the evaluation of P002 Compensated and P003 StrainedCompensation, because the effector channels through which compensation would be expressed are reduced and the control-effort reading must move to channels the profile names as unaffected [S10, high]. It is a precondition and contraindication input to P007 ActionAdmissible when a planned action depends on the antagonised pathway, and it satisfies part of P018 MechanismMatched when the antagonism is the intervention's own rationale, through the BCSOR:126 link to the mechanism opposed. It also triggers P017 ReassessmentRequired when a nonresponse is explained by an antagonism that was not in the original rationale.

## 19. Executable check
`antagonism(agonist, antagonist, route, params)` returns the predicted reduction, the surmountability and the expected offset basis. It refuses to compute a dose ratio for any route other than same-site competition, because the Schild relation does not hold elsewhere; refuses an antagonism record with no declared affected effect; refuses to classify a reduced effect as antagonism when the evidence is consistent with reduced exposure, returning a pharmacokinetic-interaction candidate instead; refuses to score compensation from a channel the antagonism blocks; and refuses to treat surmountability as a default.

## 20. Falsifier
If, in a case recorded as an antagonism at a shared target, blockade of that target by an independent agent left the reduction intact, the route is wrong. At class level: if raising the agonist concentration never restored the response in any case recorded as competitive, while doing so in cases recorded as insurmountable, the subkind criteria would be inverted and the genus's main predictive claim would fail. If a reduction attributed to antagonism disappeared when exposure was measured and found unchanged, the claim is confirmed only in the weakest sense and the record must say so.

## 21. Competency questions
- Which of this patient's expected responses are pharmacologically reduced right now, and by what route?
- Can the reduction be overcome by raising the agonist, or must another mechanism be used?
- When the antagonist is stopped, does the effect resolve with clearance or with target resynthesis, and is rebound expected?

## 22. Axiom bindings
- A01 Contextualized identity: an antagonism holds between two named agents for a named effect in a named system.
- A16 Intervention rationale: where the antagonism is therapeutic, the mechanism it opposes must be declared, which is what the BCSOR:126 link records.
- A18 Contraindication precedence: an active antagonism of a pathway an intervention depends on is a blocking condition unless an authorized exception applies.
- A43 Unit compatibility: "reduces the effect" is a quantitative comparison and needs the same observable, unit and conditions on both sides.
- A45 Reference contextuality: pA2, dose ratios and fractional reductions are reported against a named agonist, response and preparation.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on drug antagonism, adrenergic transmission and beta-adrenoceptor antagonists (chapter and page to confirm).
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, haemorrhage classes and confounders including beta-blockade (chapter and page not verified).
- S3: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.
- S4: BCSO-UBSRL development baseline, haemorrhage case run lesson: heart rate alone is not a valid control-effort signal and falls during phase II decompensation; recorded in AUTHORING_BRIEF.md.
- S5: Lavonas EJ et al., 2023, 2023 American Heart Association focused update on the management of patients with cardiac arrest or life-threatening toxicity due to poisoning, Circulation 148(16):e149 to e184; glucagon in beta-blocker poisoning (section and recommendation class to confirm).
- S6: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and opioid antagonist chapters (edition and page to confirm).
- S7: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S8: Esmolol hydrochloride injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section (label version and revision date to confirm).
- S9: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S10: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P002, P003, P007, P017 and P018.

## 24. Known gaps and limitations
Release finding: the genus is route-agnostic but several of its links are not. BCSOR:026 mediated by Binding BCSO:0519 holds for the target-level subkinds and is false for chemical and physiological antagonism, where no binding at the affected agent's target occurs; the release has no way to scope a link to a subset of subkinds, so the link is asserted at the genus and qualified in field 6 and here. Second finding: the parent Interaction BCSO:0146 is a relational entity while the definition calls this class a process; the record treats it as a process-shaped interaction, but the two readings differ in whether an antagonism has a time course of its own, and field 11 assumes it does. Third: Antagonist BCSO:0518 is defined at the target level ("at a target"), so the agents of physiological and chemical antagonism are not instances of that role even though they are antagonists in ordinary usage; the role and process trees do not line up, which is recorded in BCSO:0518 field 24 as well. Fourth: there is no relation for "is surmountable by increasing", which is the single most decision-relevant property of an antagonism; it lives as a boolean attribute instead. Wanted links: BCSOR:005 BCSO:0518 Antagonist as the role realized in this process, which the relation's direction does not support; a subkind relation to Chemical antagonism BCSO:0559 and Functional antagonism BCSO:0561, Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
