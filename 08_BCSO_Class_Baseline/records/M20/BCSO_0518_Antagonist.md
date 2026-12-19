---
id: BCSO:0518
label: Antagonist
module: M20
parent: BCSO:0523
constraints: A01, A08, A18, A21, A45
predicates: none
links:
  - BCSOR:120 BCSO:0635 | binds: an antagonist occupies a receptor site without activating it
  - BCSOR:122 BCSO:0529 | acts at: the occupied target is where its effect on another ligand's action begins
  - BCSOR:111 BCSO:0636 | inhibits: an antagonist impedes the signal transduction an agonist would produce
  - BCSOR:111 BCSO:0065 | inhibits: beta-blockade impedes the chronotropic arm of baroreflex compensation
  - BCSOR:043 BCSO:0517 | an antagonist interacts with an agonist at a shared site, surmountably or not
---
# BCSO:0518 Antagonist

## 1. Identity
ID BCSO:0518, label Antagonist, module M20 Pharmacodynamics & Modulation, RC-3.0 parent BCSO:0523 Ligand.
RC-3.0 definition: "A ligand that reduces the action of another ligand, typically an agonist, at a target (IUPHAR)."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A role: Ligand plus the property of reducing another ligand's action at a target. Unlike Agonist, the role is defined relationally against a second ligand, so a profile must name the agonist whose action is reduced. [authoring judgment]

## 3. Scope and distinctions
An instance is a named entity reducing a named agonist's action at a named target: metoprolol against catecholamines at beta-1 adrenoceptors, esmolol likewise, naloxone against opioids at mu receptors.
- Agonist BCSO:0517: produces the response rather than reducing it.
- Neutral antagonist (BCSO:0568, Tier 3) and Inverse agonist (BCSO:0541, Tier 2): the subdivision by whether basal activity is left alone or suppressed. This class as defined covers both, because both reduce an agonist's action.
- Pharmacological antagonism (BCSO:0551, Tier 2) and its subkinds (competitive, non-competitive, irreversible, physiological, chemical): the process, with Antagonist as the entity role. Physiological and chemical antagonism do not require binding at the agonist's target, so their agents are antagonists in the process sense but not necessarily ligands at that target; the release definition's phrase "at a target" keeps this class to the target-level cases.
- Negative allosteric modulator (BCSO:0545, Tier 2): reduces agonist action from a distinct site with a ceiling; an antagonist in effect, a modulator in mechanism.
- Partial agonist BCSO:0528: reduces a full agonist's response while producing its own; it is classified as an agonist, not here.

## 4. Necessary conditions
- Binding at the target, for the competitive and allosteric cases (inherited from Ligand BCSO:0523).
- Reduction of another ligand's action at that target, demonstrated or predicted. Remove it and the entity is a silent binder.
- A named reference agonist and response, because "reduces the action" is relational (A45).

## 5. Required attributes
- `entity_ref`, `target_ref`, `site_ref`, `reference_agonist`, `antagonism_kind` (competitive, non-competitive, irreversible, allosteric), `K_B` or pA2, `surmountable` (boolean), `system_ref`, and for therapeutic use the hazard set and monitoring plan (A21).

## 6. Connections
- is_a BCSO:0523 Ligand (release parent).
- binds (BCSOR:120) BCSO:0635 Receptor: occupancy without activation is the usual mechanism.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the target is the locus where the reduction is produced.
- inhibits (BCSOR:111) BCSO:0636 Signal transduction: the agonist-driven receiver state change is impeded.
- inhibits (BCSOR:111) BCSO:0065 Compensation: in a bleeding or septic patient on a beta-blocker, the heart-rate component of baroreflex compensation is impeded, so the compensation is both weaker and less visible.
- interacts with (BCSOR:043) BCSO:0517 Agonist: competition at a shared site, which raising agonist concentration can overcome when the pair is reversible and competitive.
- Incoming: Mechanism of action BCSO:0524 names it; Pharmacological target BCSO:0529 is its site of action.

## 7. Domain profile bindings
Not warranted: substance and product terminologies name the molecule and mechanism-of-action vocabularies name agent classes, neither of which is the relational role of reducing a named agonist's action at a named target. [authoring judgment]

## 8. Physiological exemplar
A patient on chronic metoprolol who presents in haemorrhagic shock. Beta-1 blockade blunts the chronotropic and inotropic arm of the baroreflex, so the heart rate rise expected with a 15 to 30 percent blood volume loss is attenuated or absent, and shock index loses sensitivity as a compensation marker [S1, high] [S2, high]. Vasoconstriction, which is alpha-1 mediated, is unaffected, so the patient can be deeply compensated with a near-normal heart rate and a narrowed pulse pressure. In the intensive care unit, esmolol is the short-acting counterpart used deliberately for rate control, with a blood half-life of about 9 minutes [S3, moderate].

## 9. Failure and pathophysiology
Three failure modes matter. Competitive block is surmounted when endogenous or infused agonist concentration rises, so the degree of antagonism is not fixed but depends on the agonist concentration at the time, which in shock is high and changing [S4, high]. Irreversible or very slowly dissociating block is not surmountable and lasts until target resynthesis, so a vasopressor dose chosen for one hour may be wrong in the next [S1, high]. Abrupt withdrawal after chronic blockade produces rebound, because receptor upregulation has occurred during blockade [S1, high]. The reasoning failure specific to this class is the masked-compensation error: a beta-blocked patient looks less compensated than they are on heart rate, and the lesson already recorded in this baseline is that heart rate alone is not a valid control-effort signal [S5, moderate].

## 10. Observables and measurement
In the laboratory: a parallel rightward shift of the agonist concentration-response curve without depression of the maximum (competitive), measured as a dose ratio and summarised by Schild regression as pA2; or a depressed maximum (non-competitive or irreversible) [S6, high]. Clinically: the absence of an expected agonist response, for example a blunted heart-rate rise to hypovolaemia or to a beta-agonist challenge; units are those of the response measure, with the dose ratio dimensionless [S1, high] [S2, high].

## 11. Temporal behaviour
Onset and offset follow exposure for reversible antagonists: esmolol's effect resolves in minutes, metoprolol's over hours, and a once-daily beta-blocker's blockade persists across a whole presentation [S3, moderate] [S1, high]. For irreversible antagonists, offset follows target resynthesis, hours to days, and is independent of clearance [S1, high]. Receptor upregulation during sustained blockade develops over days and is the substrate for withdrawal rebound [S1, high].

## 12. Clinical reasoning use
Question: which of this patient's expected responses are pharmacologically unavailable right now? The answer reframes both the monitoring plan and the interpretation of vital signs: in a beta-blocked bleeding patient, compensation must be read from vasoconstriction markers, pulse pressure, lactate and urine output rather than from heart rate, and a normal heart rate is not reassurance (A08) [S2, high] [S5, moderate]. It also reframes dosing: a competitive block can be overcome with more agonist, an insurmountable one cannot.

## 13. Intervention and pharmacological evidence
Beta-blockade in acute haemorrhage is a hazard to be recognised rather than an intervention: trauma guidelines emphasise that normal vital signs do not exclude significant blood loss, particularly in patients taking rate-limiting drugs [Evidence: guideline] [S2, high]. Schild analysis of competitive antagonism provides the standard method for estimating antagonist affinity independently of the agonist used, and is the evidential basis for calling an interaction competitive [Evidence: mechanistic] [S6, high]. Naloxone in opioid toxicity is the clearest therapeutic use of competitive antagonism, with effect duration shorter than many agonists, requiring repeat dosing or infusion [Evidence: expert consensus] [S4, high].

## 14. Non-biological realization
A guard or filter that occupies an input channel so a signal cannot trigger a module: it blocks without issuing a command of its own, and whether a stronger signal gets through depends on whether the guard is displaceable. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For reversible competitive antagonism the dose ratio satisfies the Schild equation DR - 1 = [B]/K_B, so log(DR - 1) = log[B] - log K_B, and a Schild plot with unit slope confirms simple competition with pA2 = -log K_B [S6, high]. Occupancy of the agonist in the presence of the antagonist is f_occ,A = ([A]/K_A)/(1 + [A]/K_A + [B]/K_B). For non-competitive antagonism the system maximum falls: E_max,obs = E_max·(1 - f_occ,B) once spare receptors are exhausted [S4, high] [S7, high].

## 16. Parameters and ranges
- antagonist equilibrium dissociation constant | K_B | per antagonist-target pair, in concentration units | mol/L | [S6, high]
- negative log of the antagonist dissociation constant from Schild analysis | pA2 | commonly 6 to 10 for clinically used antagonists | dimensionless | [S6, high]
- agonist dose ratio produced by the antagonist | DR | 1 + [B]/K_B | dimensionless | [S6, high]
- Schild plot slope expected for simple competition | m_Schild | 1 | dimensionless | [S6, high]
- esmolol blood half-life, the short-acting beta-1 antagonist used in intensive care | t_half_esmolol | about 9 | min | [S3, moderate]
- blood loss at which an unblocked patient usually shows tachycardia, blunted under beta-blockade | L_classII | 15 to 30 | percent of blood volume | [S2, high]

## 17. Computational realization
An `AntagonistRole` edge `{entity_ref, target_ref, site_ref, reference_agonist, K_B, kind, surmountable}` plus a competitive-occupancy term in the dose-response block. RT05 (semantic validator) refuses an antagonist edge with no reference agonist and refuses to compute a dose ratio without K_B; RT11 (monitor) marks the response channels that the antagonist renders uninformative, so that a profile cannot use heart rate as a compensation channel in a beta-blocked patient; RT09 (assurance kernel) treats active blockade as a declared contraindication context for interventions whose rationale depends on the blocked pathway (A18); RT07 recomputes expected agonist dose requirements from the dose ratio. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. Active antagonism changes the evaluation of P002 Compensated, because the effector channels available for CompensationActive are reduced, and of P003 StrainedCompensation, whose control-effort assessment must then run on profile-named channels other than heart rate [S8, high]. It is also a HardContraindication-adjacent input to P007 ActionAdmissible when a planned action depends on the blocked pathway.

## 19. Executable check
`antagonism(agonist_conc, K_A, antagonist_conc, K_B, kind)` returns the predicted dose ratio or depressed maximum. It refuses to return a dose ratio for an irreversible or non-competitive antagonist, because the Schild relation does not hold there; refuses to score compensation from heart rate when an active beta-antagonist is recorded; refuses an antagonist assertion with no named reference agonist; and refuses to treat surmountability as a default, requiring the kind to be declared.

## 20. Falsifier
If raising the agonist concentration restored the full response with a parallel curve shift in a case recorded as irreversible antagonism, the kind was wrong. At class level: if an entity recorded as an antagonist at a target produced no rightward shift and no depression of the maximum for any agonist at that target in any system, the role assertion is false.

## 21. Competency questions
- Which expected responses in this patient are pharmacologically blocked, and which monitoring channels are therefore uninformative?
- Can this block be overcome by raising agonist exposure, or must another mechanism be used?
- How long will the block persist after the agent is stopped, and does that follow clearance or target resynthesis?

## 22. Axiom bindings
- A01 Contextualized identity: the antagonist role holds against a named agonist, target and system.
- A08 Health beyond output: under beta-blockade a normal heart rate is not evidence of adequate circulation.
- A18 Contraindication precedence: active blockade of a pathway an intervention depends on is a declared blocking condition unless an authorized exception applies.
- A21 Adverse response monitoring: blockade needs monitoring for the loss of the compensation it suppresses as well as for its intended effect.
- A45 Reference contextuality: pA2 and dose ratios are reported against a named agonist and preparation.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on drug antagonism, adrenergic transmission and beta-adrenoceptor antagonists (chapter and page to confirm).
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, classes of haemorrhage and confounding factors including beta-blockade (chapter and page not verified).
- S3: Esmolol hydrochloride injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section (label version and revision date to confirm).
- S4: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and opioid antagonist chapters (edition and page to confirm).
- S5: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305.
- S6: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.
- S7: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S8: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P002, P003 and P007.

## 24. Known gaps and limitations
Release finding: the release definition is written at the target level ("at a target"), but the module's Pharmacological antagonism tree BCSO:0551 includes physiological and chemical antagonism, whose agents reduce another agent's action without binding its target; those agents are antagonists in ordinary usage but not instances of this class as defined. The profile should say so explicitly, or a later release should widen the definition and let the target-level case be a subclass. A second finding: this class subsumes inverse agonists, which reduce basal activity as well as agonist action, so "reduces the action of another ligand" understates what some instances do. Wanted links: BCSOR:005 BCSO:0551 Pharmacological antagonism, Tier 2; BCSOR:065 BCSO:0537 Competitive antagonism, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
