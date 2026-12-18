---
id: BCSO:0767
label: Substitutive repair
module: M25
parent: BCSO:0747
constraints: A02, A23, A47, A56
predicates: none
links:
  - BCSOR:024 BCSO:0161 | substitution causes a residual deficit, because the replacement does not perform the original function
  - BCSOR:111 BCSO:0762 | inhibits: substitution forecloses regeneration at the same site
  - BCSOR:025 BCSO:0764 | contributes to: scar deposition reorganizes the architecture around it
  - BCSOR:111 BCSO:0342 | inhibits: substitution removes the discontinuity even though function is not restored
  - BCSOR:018 BCSO:0763 | constrained by: substitution is what happens when regenerative reserve cannot meet the demand
  - BCSOR:044 BCSO:0759 | follows: substitution proceeds as the inflammatory response gives way to proliferation
---
# BCSO:0767 Substitutive repair

## 1. Identity
ID BCSO:0767, label Substitutive repair, module M25 Defense, Immunity & Repair, parent BCSO:0747 Repair (RC-3.0 draft addition, Tier 2).
Definition: "Repair that restores continuity by replacing lost components with a different, stabilizing material that does not perform the original function."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process, the second of the two repair modes. Parent Repair BCSO:0747 fits exactly. [authoring judgment]

## 3. Scope and distinctions
Instances: collagenous scar replacing infarcted myocardium, dermal scar after a full-thickness wound, gliosis after central nervous system injury, fibrous union or callus consolidation where lamellar bone is not restored, pleural and peritoneal adhesions [S1, high] [S2, high].
- Regeneration BCSO:0762 (sibling): replacement by the same type with original architecture. The test is whether the replacing material performs the lost function.
- Repair BCSO:0747 (parent): the genus.
- Residual deficit BCSO:0161: the resulting quality; substitution causes it by construction, which is the strongest claim this record makes.
- Remodeling BCSO:0764: reorganization of architecture under load; scar changes the architecture, and the two processes run together after an infarct.
- Fibrosis BCSO:0773 (Tier 3): excessive, progressive substitution; ordinary scar is bounded and fibrosis is not.
- Substitution is not failure of repair: continuity and mechanical stability are restored, which is often what keeps the system alive. Calling it failure obscures that trade.

## 4. Necessary conditions
- Loss of components, replaced by material of a different kind.
- Restoration of continuity or mechanical stability.
- Non-performance of the original function by the replacement; if the replacement performs the function, the instance is regeneration.

## 5. Required attributes
- `component_lost`, `replacement_material`, `continuity_restored` with evidence, `function_not_restored` with a measure, `extent`, `residual_deficit_ref`, `time` (A02).

## 6. Connections
- is_a BCSO:0747 Repair (parent).
- causes (BCSOR:024) BCSO:0161 Residual deficit: the model is definitional plus mechanical, since the replacement lacks the lost function.
- inhibits (BCSOR:111) BCSO:0762 Regeneration: scar occupies the site and its matrix impedes regrowth, so the modes compete.
- contributes to (BCSOR:025) BCSO:0764 Remodeling: a scarred segment changes the loading and geometry of what surrounds it.
- inhibits (BCSOR:111) BCSO:0342 Damage: the discontinuity is removed, which is the genuine achievement of the mode, even though function is not restored.
- constrained by (BCSOR:018) BCSO:0763 Regenerative reserve: substitution is the default where the reserve cannot meet the replacement demand.
- follows (BCSOR:044) BCSO:0759 Inflammatory response: matrix deposition begins as the inflammatory phase gives way to proliferation.

## 7. Domain profile bindings
Clinical profiles bind the products: SNOMED CT codes scar and fibrosis findings, and late gadolinium enhancement on cardiac magnetic resonance is the standard imaging measure of myocardial scar, reported as a percentage of myocardial mass [S3, moderate] [S4, high].

## 8. Physiological exemplar
Myocardial infarction is the exemplar. Necrotic myocytes are removed and replaced by a collagenous scar over weeks; the scar restores the wall's mechanical continuity and prevents rupture, and it is electrically inert and contractile only passively, so the ventricle loses stroke work in proportion to the infarcted mass and gains a substrate for re-entrant arrhythmia [S1, high] [S4, high]. The wound case gives the measurable trade-off: a healed dermal scar reaches about 70 to 80 percent of the original tissue's tensile strength and never regains hair follicles or sweat glands [S2, high].

## 9. Failure and pathophysiology
Substitution fails by being too little (dehiscence, ventricular rupture, non-union), too much (fibrosis, keloid, adhesions, constrictive pericarditis), or misplaced (adhesions obstructing bowel) [S2, high] [S5, high]. It is also irreversible in practice: no agent converts established human scar back into functional tissue, which makes the process a one-way regime change (A56) [S5, moderate]. The reasoning error is reading structural healing as recovery: an intact scar means the structural task is finished and the functional deficit is permanent, which are two different conclusions from one observation (A23, A47) [authoring judgment].

## 10. Observables and measurement
Imaging of scar extent (late gadolinium enhancement as a percentage of left ventricular mass; ultrasound or histology for other tissues), tensile strength in experimental settings, function of the affected component (regional wall motion, ejection fraction, conduction studies), and histology showing collagen replacing the parenchyma [S4, high] [S2, high]. Continuity and function must be measured separately, since the class's content is that one is restored and the other is not (A47) [authoring judgment].

## 11. Temporal behaviour
Matrix deposition from days, with collagen remodelling over months; scar tensile strength rises over weeks to months and plateaus below original; myocardial scar is mature at about six to eight weeks [S2, high] [S1, moderate]. The clinical consequence is that the window for altering the outcome closes early relative to when the deficit is noticed.

## 12. Clinical reasoning use
Question: has the structure been made continuous by material that cannot do the job, and what deficit follows? It fixes the prognosis (the deficit is permanent, so plan substitution of function rather than await recovery), it names the follow-up obligation (arrhythmia risk after myocardial scar, adhesion risk after abdominal surgery), and it prevents the discharge summary error of recording "healed" where "healed with permanent deficit" is the fact [S4, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
The clinically established lever is reducing the amount of tissue that must be substituted: early reperfusion in myocardial infarction limits infarct size and therefore scar, and time to reperfusion is the dominant determinant [Evidence: guideline] [S6, high]. After the scar exists, therapy targets its consequences: renin-angiotensin blockade and beta-blockade limit the remodeling around it, and implantable defibrillators address the arrhythmic substrate in selected patients [Evidence: guideline] [S7, high]. Anti-fibrotic agents (pirfenidone, nintedanib) slow progression in idiopathic pulmonary fibrosis but do not reverse established fibrosis [Evidence: RCT] [S8, high]. Systemic glucocorticoids impair the matrix deposition this mode depends on, which bears on patients receiving them during healing [Evidence: mechanistic] [S9, moderate].

## 14. Non-biological realization
A hard-coded workaround replacing a learned or adaptive capability: a rule-based fallback patched in where a failed model used to run, or a static redirect standing in for a removed service. The system is continuous again and requests are answered, but the behaviour that was lost is not performed [authoring judgment]. Mapping kind: functional; TM0. The counterpart carries continuity-without-function, the permanence (patches are rarely removed), and the accumulation that corresponds to fibrosis; it does not carry a mechanical stability dimension, which in biology is the main benefit.

## 15. Mathematical representation
With original functional capacity F_0 over a region and substituted fraction s, remaining function is F = F_0·(1 − s) exactly, since the replacement contributes nothing to that function, while mechanical continuity C rises to about C_0·(1 − phi_mech) with phi_mech the mechanical shortfall, about 0.2 to 0.3 for dermal scar. The two quantities therefore diverge: continuity is nearly restored while function falls linearly with the substituted fraction, which is the formal statement of the class and of why one observation cannot answer both questions.

## 16. Parameters and ranges
- scar tensile strength relative to original tissue | f_strength | about 0.7 to 0.8 | fraction of original | [S2, high]
- time to maturity of myocardial scar | t_scar_LV | about 6 to 8 | weeks | [S1, moderate]
- functional contribution of substituted tissue to the original function | phi_func | about 0 | fraction | [authoring judgment]
- duration of collagen remodelling in a dermal wound | t_remodel | months | months | [S2, high]

## 17. Computational realization
A `SubstitutiveRepair` process record `{component_lost, replacement_material, continuity_evidence, function_measure, extent, residual_deficit_ref, interval}`. RT05 refuses a healing claim that cites continuity alone as evidence of recovery (A47), and refuses a substitution instance recorded with no residual deficit; RT11 opens the permanent-deficit obligations (arrhythmia surveillance, functional support, adhesion risk at future surgery) and keeps them past the episode; RT06 records the substituted fraction so later functional measures can be read against it. [authoring judgment]

## 18. Predicate roles
No predicate names Substitutive repair in its source basis. It is the commonest generator of the residual deficit that P009 Recovered must judge acceptable, and completed substitution with normalized headline output is a standard case of P010 ApparentRecovery [authoring judgment].

## 19. Executable check
`validate_substitutive_repair(x)` refuses an instance with no named replacement material, refuses one with no functional measure showing the original function is not performed, refuses a recovery claim resting on restored continuity, and refuses mode "substitutive" where the replacement is shown to perform the original function.

## 20. Falsifier
If a site repaired by material of a different kind were shown to perform the original function at the original level, the definition's non-performance clause would be false for that case and the instance would be regeneration by a different route. The standing evidence is the opposite: myocardial scar does not contract and dermal scar does not regrow appendages [S1, high] [S2, high].

## 21. Competency questions
- Was continuity restored by material that cannot do the original job?
- What is the size of the permanent deficit, and which obligations follow from it?
- Could the amount of substitution have been reduced, and is that window still open?

## 22. Axiom bindings
- A02 State-time binding: the substituted fraction and its maturity are time indexed.
- A23 Recovery burden test: output preserved by compensating for a permanent deficit is not recovery.
- A47 Recovery process/state distinction: completed substitution is a finished process, not a recovered state.
- A56 Regime awareness: established scar is a one-way change, so reversibility must not be assumed.

## 23. Source register
- S1: Frangogiannis NG, 2015, Pathophysiology of myocardial infarction, Comprehensive Physiology 5(4):1841 to 1875.
- S2: Gurtner GC, Werner S, Barrandon Y and Longaker MT, 2008, Wound repair and regeneration, Nature 453(7193):314 to 321.
- S3: SNOMED International, SNOMED CT, scar and fibrosis findings; https://browser.ihtsdotools.org.
- S4: Kim RJ et al., 2000, The use of contrast-enhanced magnetic resonance imaging to identify reversible myocardial dysfunction, New England Journal of Medicine 343(20):1445 to 1453.
- S5: Wynn TA and Ramalingam TR, 2012, Mechanisms of fibrosis: therapeutic translation for fibrotic disease, Nature Medicine 18(7):1028 to 1040.
- S6: Byrne RA et al., 2023, 2023 ESC Guidelines for the management of acute coronary syndromes, European Heart Journal 44(38):3720 to 3826.
- S7: McDonagh TA et al., 2021, 2021 ESC Guidelines for the diagnosis and treatment of acute and chronic heart failure, European Heart Journal 42(36):3599 to 3726.
- S8: King TE et al., 2014, A phase 3 trial of pirfenidone in patients with idiopathic pulmonary fibrosis (ASCEND), New England Journal of Medicine 370(22):2083 to 2092.
- S9: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenocortical steroids chapter, effects on wound healing; edition and page to confirm.

## 24. Known gaps and limitations
The definition's "does not perform the original function" is absolute, while real substitution is sometimes partial: fibrous union bears some load, and gliosis preserves some structural support. A graded functional contribution would be truer, and the record carries it as phi_func rather than as a release attribute. The release gives no relation to say that regeneration and substitution are mutually exclusive outcomes of one injury competing for one site; inhibits is used in both directions between BCSO:0762 and this class, which a graph reader will see as a contradiction rather than as a race. Overlap with Remodeling BCSO:0764 is unresolved where scar deposition and architectural reorganization are one continuous post-infarct process. Wanted link (Tier 3): BCSO:0773 Fibrosis is this class's excessive form and its parent in the release, so the ordinary and pathological cases are already distinguished there, but nothing bounds where one ends.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
