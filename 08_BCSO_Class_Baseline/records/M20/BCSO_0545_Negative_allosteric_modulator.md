---
id: BCSO:0545
label: Negative allosteric modulator
module: M20
parent: BCSO:0533
constraints: A01, A18, A21, A34, A45
predicates: none
links:
  - BCSOR:120 BCSO:0534 | binds: a negative allosteric modulator occupies the allosteric site, not the orthosteric one
  - BCSOR:122 BCSO:0529 | acts at: the target whose orthosteric response it dampens is where its effect begins
  - BCSOR:121 BCSO:0516 | modulates: it lowers the apparent affinity of the orthosteric agonist, with a ceiling
  - BCSOR:121 BCSO:0521 | modulates: it can lower the orthosteric agonist's efficacy as well as, or instead of, its affinity
  - BCSOR:005 BCSO:0551 | realized in: its action is realized as allosteric, non-competitive antagonism
  - BCSOR:126 BCSO:0758 | counteracts: the CCR5 negative allosteric modulator maraviroc is chosen to oppose the entry step of HIV infection
---
# BCSO:0545 Negative allosteric modulator

## 1. Identity
ID BCSO:0545, label Negative allosteric modulator, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0533 Allosteric modulator.
Frozen definition: "An allosteric modulator that decreases orthosteric agonist affinity and/or efficacy, producing allosteric antagonism (NAM)."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A role borne by a ligand: Allosteric modulator plus a declared negative direction of cooperativity. Like Antagonist BCSO:0518 the role is relational, but it is relational twice over, against the orthosteric ligand whose action it reduces and against the site it does not occupy, so an instance must name both. [authoring judgment]

## 3. Scope and distinctions
An instance names the modulator, the target, the allosteric site and the orthosteric probe: maraviroc at CCR5, which binds a transmembrane pocket and prevents the chemokine receptor from being used by HIV-1 gp120 [S1, moderate] [S2, high]; ifenprodil-type ligands at the GluN2B subunit of the NMDA receptor [S3, moderate].
- Positive allosteric modulator BCSO:0555: the same mechanism with cooperativity in the other direction; the pair is distinguished only by the sign of alpha and beta, and the same chemotype can switch sign with a change of probe [S3, high].
- Silent allosteric modulator (BCSO:0570, Tier 3): binds the same site with neutral cooperativity and blocks other modulators; a NAM record must exclude it by showing a change in orthosteric function.
- Competitive antagonism BCSO:0537 and Antagonist BCSO:0518: block at the orthosteric site, surmountable by raising agonist concentration and without a ceiling. A NAM's effect saturates once its own site is full, which is the clinically important difference.
- Non-competitive antagonism BCSO:0546: the process class under which NAM action usually falls. A NAM is the agent; non-competitive (or allosteric) antagonism is what it produces, and the two must not be merged.
- Inverse agonist BCSO:0541: reduces constitutive activity by stabilising inactive states from the orthosteric site; a NAM may also reduce constitutive activity, but through cooperativity with an allosteric site, and the records should state which.
- Allosteric site BCSO:0534 and Orthosteric site BCSO:0550: the loci. The NAM is defined by acting at the first against a probe at the second.

## 4. Necessary conditions
- Binding at a site topographically distinct from the orthosteric site, demonstrated or strongly inferred; shared-site action makes the agent a competitive antagonist instead.
- Negative cooperativity with a named orthosteric probe: alpha below 1, or beta below 1, or both. Remove it and the agent is a silent allosteric modulator.
- A saturable effect. If the shift in agonist response grows without limit as the modulator concentration rises, the mechanism is not allosteric (A30-adjacent: this is the class's own falsifier).
- A named probe, because probe dependence means the same ligand can be a NAM for one agonist and neutral or positive for another (A45).

## 5. Required attributes
- `modulator_ref`, `target_ref`, `allosteric_site_ref`, `probe_ref` (the orthosteric ligand tested), `alpha` (affinity cooperativity), `beta` (efficacy cooperativity), `K_B` at the allosteric site, `system_ref`, `response_measure`, `ceiling_observed` (boolean with the maximal shift seen), `endogenous_probe_tested` (boolean), `time` of measurement.

## 6. Connections
- is_a BCSO:0533 Allosteric modulator (frozen parent).
- binds (BCSOR:120) BCSO:0534 Allosteric site: the defining locus, which must be shown to be distinct from the orthosteric site.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the effect begins at the target as a whole, since the consequence of binding one site is a change in the behaviour of another.
- modulates (BCSOR:121) BCSO:0516 Affinity: the apparent dissociation constant of the orthosteric agonist is raised by a factor bounded by 1/alpha.
- modulates (BCSOR:121) BCSO:0521 Efficacy: where beta is below 1, the stimulus generated per occupied orthosteric site falls, which lowers the system maximum rather than shifting the curve.
- realized in (BCSOR:005) BCSO:0551 Pharmacological antagonism: the definition's "producing allosteric antagonism" places the realization in that process class.
- counteracts (BCSOR:126) BCSO:0758 Infection: maraviroc is given because the mechanism it opposes, CCR5-dependent viral entry, is the diagnosed mechanism in a patient with CCR5-tropic HIV-1; the link records the rationale, not an achieved effect.
- Incoming: Allosteric modulator BCSO:0533 is the parent; Probe dependence (BCSO:0569, Tier 3) qualifies every instance; Negative allosteric modulation of an endogenous signal is the mechanism Modulation BCSO:0525 describes in general.

## 7. Domain profile bindings
Not warranted: drug terminologies code the substance and its therapeutic class, not the cooperativity direction or the site at which it acts, and the mechanism-of-action vocabularies that exist do not distinguish allosteric from orthosteric block. [authoring judgment]

## 8. Physiological exemplar
Maraviroc at the CCR5 chemokine receptor. It binds a pocket within the transmembrane helices, distinct from the surface at which chemokines and the HIV-1 envelope glycoprotein engage the receptor, and changes the receptor conformation so that gp120 can no longer use it, which blocks entry of CCR5-tropic virus; the drug is indicated only after a tropism assay shows CCR5-tropic virus, and is dosed by mouth with dose adjustment for interacting agents [S1, moderate] [S2, high]. The pharmacological point the class makes is visible here: the block is insurmountable by more chemokine, because the modulator does not compete for the chemokine site, and it is saturable, because once the allosteric pocket is full no further modulator changes anything [S3, high].
This record does not use the shock exemplar as its primary case. The honest reason is that the vasopressor and beta-blocker case runs on orthosteric agonism and competitive antagonism; no negative allosteric modulator is part of standard shock care, and inventing one would misrepresent the field. The connection to the shared case is indirect: a NAM is the mechanism one would want where full orthosteric blockade of a catecholamine pathway is too blunt, because its ceiling leaves residual endogenous signalling intact [authoring judgment].

## 9. Failure and pathophysiology
Three failure modes. Probe dependence: the cooperativity measured against a synthetic agonist need not hold against the endogenous one, so a NAM validated against a laboratory probe can be neutral or even positive against the native signal [S3, high]. Ceiling misreading: because the effect saturates, a NAM that is adequate in a model where the agonist concentration is modest can be inadequate when the native agonist surges, and the remedy is not more modulator [S3, high] [S4, high]. Mechanism drift at high concentration: many allosteric ligands acquire orthosteric or off-target activity above their allosteric range, so a NAM claim holds only inside a declared concentration window [S4, high].

## 10. Observables and measurement
The signature is a concentration-response curve for the orthosteric agonist that shifts rightward and then stops shifting as the modulator concentration rises, or whose maximum falls with no further shift: the limiting shift is 1/alpha and the limiting ceiling change is set by beta [S3, high] [S5, high]. Quantified by fitting an allosteric ternary complex or operational-allosteric model to a concentration-response surface, giving K_B, alpha and beta, all dimensionless except K_B [S5, high]. A Schild plot made on a NAM is diagnostic in the negative: its slope falls below unity and it plateaus, which is the practical test that separates allosteric from competitive block [S6, high]. Limits: the parameters are system-, probe- and model-specific, and alpha and beta are not separable without responses at several modulator and agonist concentrations [S3, high].

## 11. Temporal behaviour
Onset and offset follow the modulator's own occupancy of the allosteric site, so they are governed by its K_B and its dissociation rate rather than by competition with the agonist; for a slowly dissociating modulator the effect outlasts plasma exposure [S4, high]. Unlike irreversible antagonism, recovery does not need target resynthesis, so the time course is in principle that of exposure, hours for an oral agent such as maraviroc dosed twice daily [S1, moderate].

## 12. Clinical reasoning use
Question: should this pathway be blocked, or turned down with a floor under it? A NAM answers the second, and the choice matters wherever complete loss of an endogenous signal is itself harmful. Ignoring the class leads to the expectation that a block will deepen with dose, so a plateau is read as treatment failure or as non-adherence rather than as the mechanism behaving as designed [S3, high] [S4, high]. The class also forces an explicit question about the probe: has the modulator been characterised against the agonist this patient actually has (A45) [S3, high]?

## 13. Intervention and pharmacological evidence
Maraviroc is licensed for CCR5-tropic HIV-1 infection in combination therapy and requires a tropism test before use, which is label-level guidance and reflects the mechanism's dependence on the receptor actually being the entry route [Evidence: guideline] [S1, moderate]. The general claim that allosteric antagonism is saturable and probe-dependent, and that it therefore preserves a floor of native signalling that orthosteric blockade removes, rests on receptor pharmacology rather than on outcome trials [Evidence: mechanistic] [S3, high] [S5, high]. The safety argument sometimes made for NAMs, that a ceiling limits overdose consequences, should be stated as mechanistic and not as demonstrated clinical safety [Evidence: mechanistic] [S4, high].

## 14. Non-biological realization
A gain reducer with a built-in floor: an adapter or control input that scales down a module's response to its primary input, whose effect saturates once the side channel is fully occupied, so the module can be damped but not silenced. The behaviour that distinguishes it from a hard gate is that increasing the control input stops helping at a known point. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Allosteric ternary complex model with orthosteric ligand A (dissociation constant K_D) and modulator B (dissociation constant K_B) at distinct sites. The apparent orthosteric dissociation constant is K_app = K_D·(1 + B/K_B)/(1 + alpha·B/K_B), so as B rises without limit K_app tends to K_D/alpha: for a NAM alpha < 1 and the maximal affinity shift is the finite factor 1/alpha. Orthosteric occupancy in the presence of the modulator is f_occ = A/(A + K_app). Where efficacy is modulated, the operational-allosteric form scales the transducer ratio to beta·tau, so the ceiling becomes E_max·beta·tau/(1 + beta·tau) and falls for beta < 1. Equivalently the agonist dose ratio is DR = (1 + B/K_B)/(1 + alpha·B/K_B), which is bounded by 1/alpha and therefore does not satisfy the Schild relation DR - 1 = B/K_B that holds for simple competition [S3, high] [S5, high] [S6, high].

## 16. Parameters and ranges
- modulator dissociation constant at the allosteric site | K_B | per modulator-target pair, in concentration units | mol/L | [S5, high]
- orthosteric agonist dissociation constant modulated by the agent | K_D | per agonist-target pair, in concentration units | mol/L | [S5, high]
- affinity cooperativity factor | alpha | below 1 for a negative allosteric modulator; 1 is neutral | dimensionless | [S3, high]
- efficacy cooperativity factor | beta | below 1 where the modulator lowers the probe's efficacy; 1 leaves it unchanged | dimensionless | [S3, high]
- limiting fold rise in the apparent agonist dissociation constant as the modulator saturates | shift_max | 1/alpha | dimensionless | [S3, high]
- agonist dose ratio produced by the modulator | DR | (1 + [B]/K_B)/(1 + alpha·[B]/K_B), bounded by 1/alpha | dimensionless | [S6, high]
- occupied fraction of the allosteric site at which half the maximal modulation is reached | f_occ | 0.5, at [B] = K_B | dimensionless | [S5, high]
- maraviroc oral dose in the labelled regimen without interacting agents (label dose, not weight-based) | D_maraviroc | 300 twice daily | mg | [S1, moderate]

## 17. Computational realization
A `NegativeAllostericModulator` role record `{modulator_ref, target_ref, allosteric_site_ref, probe_ref, K_B, alpha, beta, system_ref, response_measure, concentration_window, method}` plus an allosteric term in the occupancy and response blocks. RT04 (type and unit checker) enforces that alpha and beta are dimensionless and positive; RT05 (semantic validator) refuses a NAM assertion with no probe named and refuses to apply alpha measured against one probe to another without an explicit probe-transport declaration (A45); RT07 computes the bounded dose ratio and reports the saturating shift rather than extrapolating a Schild line; RT11 (monitor) presents the modulation ceiling as a dosing boundary, so that escalation past the point where the allosteric site is saturated is visible as exposure with no further effect (A21); RT09 (assurance kernel) treats the residual native signalling that the ceiling guarantees as a declared property of the intervention, which is the reason such an agent is chosen (A18). [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. A NAM is a mechanism-side input to P018 MechanismMatched: the predicate requires the intervention's target and rationale to be linked explicitly, and for an allosteric agent the link must name the site and the probe, since "binds the receptor" does not distinguish a NAM from a competitive blocker or from a silent modulator [S7, high]. Through the ceiling it also bears on P007 ActionAdmissible, because an escalation plan that assumes deepening block beyond saturation is not a supportable action, and on P017 ReassessmentRequired when the native agonist surges past what a saturated modulator can offset.

## 19. Executable check
`allosteric_modulation(A, K_D, B, K_B, alpha, beta)` returns the apparent affinity, the bounded dose ratio and the modulated ceiling. It refuses to return a Schild estimate of K_B for an allosteric agent, because the Schild relation does not hold and a fitted line would be a false affinity; refuses a NAM record with alpha and beta both equal to 1, classifying it as a silent allosteric modulator instead; refuses to apply cooperativity parameters outside the declared concentration window; refuses a NAM claim with no probe named; and refuses to predict unbounded block from rising modulator concentration.

## 20. Falsifier
If raising the modulator concentration produced an unbounded parallel rightward shift of the agonist curve, with a Schild slope of unity and no plateau, the agent is competing at the orthosteric site and is not a negative allosteric modulator. At instance level: if the agent's effect were abolished by mutation of the orthosteric site but unaffected by mutation of the claimed allosteric pocket, the site assignment is wrong. If the same agent showed negative cooperativity with the laboratory probe and none with the endogenous agonist, the clinical claim, though not the class assignment, is falsified.

## 21. Competency questions
- Will raising this agent's dose deepen the block, or has its own site already saturated?
- Was the negative cooperativity measured against the agonist this patient has, or only against a laboratory probe?
- Is a floor of residual native signalling wanted here, and is that why an allosteric agent was chosen over an orthosteric blocker?

## 22. Axiom bindings
- A01 Contextualized identity: the role holds against a named probe, target, site and system.
- A18 Contraindication precedence: the mechanism depends on the target being the actual route, which is why a tropism or target test precedes use and a negative test is a blocking condition.
- A21 Adverse response monitoring: the saturating ceiling and the residual native signalling must both be monitored, since neither is inferable from dose.
- A34 Semantic determinacy: alpha and beta need declared value domains and a stated neutral value of 1 for validation to work.
- A45 Reference contextuality: cooperativity is reported against a named orthosteric probe and preparation, because it is probe-dependent.

## 23. Source register
- S1: Maraviroc tablets, US prescribing information, DailyMed, National Library of Medicine; indications requiring CCR5-tropic virus, mechanism of action and dosage sections (label version and revision date to confirm).
- S2: Dorr P et al., 2005, Maraviroc (UK-427,857), a potent, orally bioavailable, and selective small-molecule inhibitor of chemokine receptor CCR5 with broad-spectrum anti-human immunodeficiency virus type 1 activity, Antimicrobial Agents and Chemotherapy 49(11):4721 to 4732; pharmacological details not re-extracted for this record.
- S3: May LT, Leach K, Sexton PM and Christopoulos A, 2007, Allosteric modulation of G protein-coupled receptors, Annual Review of Pharmacology and Toxicology 47:1 to 51; cooperativity, ceiling and probe dependence.
- S4: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter, allosteric ligands (edition and page to confirm).
- S5: Christopoulos A and Kenakin T, 2002, G protein-coupled receptor allosterism and complexing, Pharmacological Reviews 54(2):323 to 374.
- S6: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.
- S7: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P007, P017 and P018.

## 24. Known gaps and limitations
Release finding: the definition says a NAM produces "allosteric antagonism", but no class with that label exists in the release; the nearest are Non-competitive antagonism BCSO:0546 and the genus Pharmacological antagonism BCSO:0551, and this record realizes the action in the genus because allosteric antagonism is not always insurmountable in the strict Emax-depressing sense when only affinity is modulated. Second finding: the definition's "and/or" bundles two mechanisms with different signatures, affinity modulation (curve shift with a ceiling) and efficacy modulation (depressed maximum); a profile must record alpha and beta separately or the class will be untestable. Third: probe dependence, which is what makes a NAM claim transportable or not, sits at Tier 3 (BCSO:0569), so the qualification this class most needs cannot be linked here. Fourth: the shared pressor and beta-blocker exemplar does not contain a NAM, so this record's primary exemplar comes from antiretroviral pharmacology; a release that wants one modulation exemplar throughout M20 will have to accept two cases or choose a different shared case. Wanted links: BCSOR:018 BCSO:0569 Probe dependence, Tier 3; BCSOR:077 BCSO:0558 Allosteric cooperativity, Tier 3 (the class that properly bears alpha and beta); BCSOR:033 BCSO:0570 Silent allosteric modulator, Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
