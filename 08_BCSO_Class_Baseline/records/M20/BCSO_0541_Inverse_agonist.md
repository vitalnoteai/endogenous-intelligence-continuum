---
id: BCSO:0541
label: Inverse agonist
module: M20
parent: BCSO:0523
constraints: A01, A03, A18, A21, A45
predicates: none
links:
  - BCSOR:120 BCSO:0635 | binds: an inverse agonist occupies the receptor's recognition site
  - BCSOR:122 BCSO:0529 | acts at: the receptor is where its state-stabilising action is initiated
  - BCSOR:111 BCSO:0538 | inhibits: it reduces constitutive activity below basal
  - BCSOR:018 BCSO:0521 | constrained by: negative efficacy is what distinguishes it from a neutral antagonist
  - BCSOR:043 BCSO:0517 | an inverse agonist interacts with an agonist, competing for the same site while also lowering the baseline
  - BCSOR:121 BCSO:0636 | modulates: it shifts the receptor population away from the active states that transduce signal
---
# BCSO:0541 Inverse agonist

## 1. Identity
ID BCSO:0541, label Inverse agonist, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0523 Ligand.
Frozen definition: "A ligand that preferentially stabilises inactive target states and so reduces constitutive activity below basal (negative efficacy)."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A role, inherited from Ligand BCSO:0523, held with respect to a named target in a named system: the same ligand is an inverse agonist where the target has constitutive activity and is indistinguishable from a neutral antagonist where it has none, so the role is system-relative in a way that Agonist is not. [authoring judgment]

## 3. Scope and distinctions
An instance is a named ligand reducing a named target's basal activity in a named system: several beta-blockers at beta-adrenoceptors, many antihistamines at the H1 receptor, naloxone at mu receptors in systems with demonstrable basal activity [S1, moderate] [S2, moderate].
- Antagonist BCSO:0518: the frozen definition of that class, "reduces the action of another ligand", is satisfied by inverse agonists, so this class is both a kind of antagonist in use and a separate ligand class by parentage; what distinguishes it is action in the absence of any other ligand.
- Neutral antagonist (BCSO:0568, Tier 3): equal affinity for active and inactive states, so it blocks agonists without touching the baseline. The pair is distinguishable only in a system with constitutive activity, which is the single experiment that matters for this class [S1, moderate].
- Constitutive activity BCSO:0538: the precondition. Without it there is no baseline to lower and the role cannot be demonstrated.
- Agonist BCSO:0517 and Partial agonist BCSO:0528: positive and submaximal positive efficacy; this class is the negative end of one continuum running from full agonist through partial agonist and neutral antagonist to inverse agonist [S3, high].
- Negative allosteric modulator (BCSO:0545, Tier 2): reduces agonist action from a distinct site with a ceiling, and need not touch the baseline; an allosteric ligand that stabilises inactive states is both.
- Inhibitor BCSO:0540: reduces activity of a non-receptor target; the vocabulary split in this module is by target kind.

## 4. Necessary conditions
- Binding at the target, inherited from Ligand BCSO:0523.
- Demonstrable constitutive activity in the system, excluded as endogenous agonist (A03). Remove it and the role cannot be asserted, only the antagonist role [S1, moderate].
- A fall in output below the agonist-free baseline. Remove it and the ligand is neutral at best.
- Preferential affinity for inactive states as the mechanism, as against sequestration of the agonist or a downstream block (A45).

## 5. Required attributes
- `entity_ref`, `target_ref`, `site_ref`, `system_ref`, `basal_output` and its no-receptor control, `maximal_suppression` as a fraction of basal, `tau` (negative) or intrinsic activity (negative), `K_B`, `state_selectivity` (ratio of affinities for inactive and active states where known), `agonist_depletion_method`, `time` of determination (A02).

## 6. Connections
- is_a BCSO:0523 Ligand (frozen parent).
- binds (BCSOR:120) BCSO:0635 Receptor: occupancy is orthosteric and ordinary; what differs is which conformational state the bound receptor is held in.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the receptor is the locus of initiation, and the effect begins with no other ligand required.
- inhibits (BCSOR:111) BCSO:0538 Constitutive activity: the defining action, and also the operational test of the role.
- constrained by (BCSOR:018) BCSO:0521 Efficacy: negative efficacy is what the class adds to Ligand, and the magnitude of suppression is bounded by how completely the inactive state can be stabilised.
- interacts with (BCSOR:043) BCSO:0517 Agonist: at the shared site the two compete, so an inverse agonist does two things at once, blocking agonist action and lowering the baseline, which an antagonist record cannot separate.
- modulates (BCSOR:121) BCSO:0636 Signal transduction: the population distribution across active and inactive states is shifted, so transduction falls below its unliganded rate.
- Incoming: Antagonist BCSO:0518 subsumes it in effect; Constitutive activity BCSO:0538 is the precondition that makes it visible; Efficacy BCSO:0521 takes negative values only here.

## 7. Domain profile bindings
Not warranted: terminologies in the named domain profiles classify these agents by their antagonist use and therapeutic group, with no concept for negative efficacy against a basal state, so a code would not carry the distinction the class exists for. [authoring judgment]

## 8. Physiological exemplar
In the shared case the relevant agents are the beta-blockers. Several of them, in receptor systems with demonstrable basal activity, reduce activity below the unliganded baseline rather than merely blocking catecholamines, while others are close to neutral and at least one, carvedilol, shows arrestin-biased signalling instead; so "beta-blocker" names a therapeutic group rather than one pharmacological action, and two agents in it can leave a shocked patient's receptors in quite different states [S1, moderate] [S4, moderate]. The consequence that matters for the bleeding patient is indirect: sustained inverse agonism up-regulates the receptor population more than neutral blockade does, which is the substrate for withdrawal rebound when the drug is stopped, and the rebound arrives on top of whatever the acute illness is doing [S5, high] [S2, moderate]. The acute masking of tachycardia in haemorrhage is competitive antagonism of surging catecholamines, not inverse agonism, and the record keeps the two separate [S5, high].

## 9. Failure and pathophysiology
The characteristic failure is of demonstration rather than of the drug. In a system without constitutive activity the role is undetectable, so an agent may be an inverse agonist at recombinant density and effectively neutral in the patient's tissue, and a value measured in the first setting is not transportable to the second [S1, moderate] [S6, high]. Residual endogenous agonist in a preparation makes a neutral antagonist look inverse, which is the same artefact that inflates constitutive activity (A03) [S6, high]. Clinically, the failure mode of consequence is rebound: receptor up-regulation during sustained suppression leaves the system hypersensitive when the ligand is withdrawn, which is why abrupt cessation of chronic beta-blockade is avoided [S5, high].

## 10. Observables and measurement
Observable: the fall in output below the agonist-free baseline, expressed as a fraction of basal, together with the ligand's affinity. Procedure: establish basal activity with a no-receptor control and with endogenous agonist excluded; apply the ligand over a concentration series; the fall below baseline is the measurement, and its magnitude is reported as negative intrinsic activity or negative tau [S1, moderate] [S3, high]. Units: response units of the declared measure, or dimensionless as a fraction of basal; affinity in mol/L. Limits: the measurement needs a system with enough basal signal to resolve a fall, so sensitivity scales with receptor density, and the absence of a demonstrated fall in a low-density tissue is not evidence of neutrality [S6, high].

## 11. Temporal behaviour
Binding and suppression occur on the ordinary ligand timescale, seconds to minutes, so the acute effect tracks exposure. The clinically important dynamics are slow: sustained suppression of basal signalling drives receptor up-regulation over days, and the resulting rebound on withdrawal appears over hours to days after the last dose, with a duration set by receptor turnover rather than by drug clearance [S5, high] [S2, moderate].

## 12. Clinical reasoning use
Question: does this agent merely block the signal, or does it also suppress what the target was doing on its own? The answer changes two decisions: whether suppression below baseline is available as a therapeutic goal at all, and how the agent must be stopped, since suppression below baseline is the mechanism that generates rebound [S5, high] [S1, moderate]. Ignoring the class leads to treating all antagonists at a target as interchangeable and to withdrawing one abruptly on the assumption that blockade simply ends (A18, A21) [S5, high].

## 13. Intervention and pharmacological evidence
Abrupt withdrawal of chronic beta-blockade is avoided in practice because of rebound hypersensitivity, and perioperative guidance advises continuing established beta-blockade rather than stopping it, which is the clinical expression of the up-regulation mechanism [Evidence: guideline] [S7, moderate]. Receptor-level work establishing negative efficacy, with the two-state and extended ternary complex accounts of state-selective binding, is the mechanistic basis of the class [Evidence: mechanistic] [S3, high] [S1, moderate]. Whether inverse agonism as against neutral antagonism changes clinical outcomes for any licensed agent remains unsettled, and this record does not claim that it does [Evidence: mechanistic] [S6, high].

## 14. Non-biological realization
A signal that drives a unit below its baseline rather than merely gating its inputs: a bias correction that suppresses a default-mode output, a negative prior that pushes a classifier below its no-evidence rate, or a configuration that disables a timer-driven emitter. The transferable property is that removing the suppressor returns the unit to a baseline that may itself have adapted upward while suppressed, which is the computational form of rebound. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
In the two-state model with unliganded isomerisation constant L_0 = [R*]/[R], a ligand with dissociation constants K_act for the active state and K_inact for the inactive state shifts the equilibrium by the factor K_inact/K_act, so at saturating ligand the active fraction becomes L_0·(K_inact/K_act)/(1 + L_0·(K_inact/K_act)). For K_inact < K_act the active fraction falls below f_basal = L_0/(1 + L_0), which is negative efficacy; equality gives a neutral antagonist and the reverse gives an agonist. In operational terms tau is negative, and the observed response is E = E_0 + (E_min - E_0)·C/(EC50 + C) with E_min below E_0, so the curve descends from the baseline rather than rising from it [S3, high] [S8, high].

## 16. Parameters and ranges
- operational efficacy of an inverse agonist | tau | negative; magnitude sets how far below basal the response can be driven | dimensionless | [S3, high]
- intrinsic activity relative to a named full agonist | alpha | below 0 for an inverse agonist, 0 for a neutral antagonist | dimensionless | [S8, high]
- equilibrium dissociation constant of the ligand at the shared site | K_B | per ligand-target pair, in concentration units | mol/L | [S8, high]
- state selectivity, the ratio of affinities for inactive and active states | K_ratio | above 1 for an inverse agonist; 1 for a neutral antagonist | dimensionless | [S3, high]
- unliganded isomerisation constant of the target, which bounds how much suppression is possible | L_0 | target- and system-specific; small at native density for most receptors | dimensionless | [S3, high]
- basal response from which suppression is measured | E_0 | measured against a no-receptor control, not assumed zero | response units of the declared measure | [S8, high]
- maximal suppression attainable, as a fraction of basal | S_max | 0 to 1; agent- and system-specific | dimensionless | [S1, moderate]

## 17. Computational realization
An `InverseAgonistRole` edge `{entity_ref, target_ref, site_ref, system_ref, tau (negative), K_B, K_ratio, S_max, basal_output, agonist_depletion_method}` with a response model whose lower bound is below E_0 rather than at it. RT03 (ontology and profile resolver) refuses the role on a target with no recorded constitutive activity, routing the case to Antagonist BCSO:0518; RT04 (type and unit checker) permits negative tau and refuses to clamp responses at the baseline; RT05 (semantic validator) refuses an inverse agonism assertion with no no-receptor control or no declared agonist depletion, and refuses to transport the role from an overexpressing preparation to native density without a mapping (A03); RT07 (plan composer) plans a taper rather than a stop for an agent bearing this role; RT09 (assurance kernel) records abrupt withdrawal as a declared hazard; RT11 (monitor) watches for rebound after cessation over a window set by receptor turnover, not by half-life (A21). [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class qualifies P018 MechanismMatched, since suppressing baseline activity matches an agonist-independent mechanism that orthosteric blockade alone does not; P007 ActionAdmissible, because stopping such an agent abruptly carries a declared hazard; and P017 ReassessmentRequired, because a deterioration after withdrawal may be rebound rather than progression of the original problem [S9, high].

## 19. Executable check
`inverse_agonism(record)` validates the role and returns predicted suppression below basal. It refuses the assertion when the system has no recorded constitutive activity with a no-receptor control; refuses when no method for excluding endogenous agonist is declared; refuses a positive tau for an agent recorded in this role; refuses to predict suppression below the floor set by L_0 and state selectivity; and refuses to plan an abrupt stop for an agent whose record carries up-regulation as a withdrawal hazard.

## 20. Falsifier
If, in a system with demonstrated constitutive activity and endogenous agonist excluded, the ligand left the basal output unchanged while occupying the site, it is a neutral antagonist and the inverse agonist assertion is false there. At class level: if no ligand at a given target could reduce output below the agonist-free baseline in any system or at any receptor density, negative efficacy would have no referent for that target.

## 21. Competency questions
- Does this agent lower the target's baseline activity, or only block the agonist?
- Has constitutive activity been demonstrated in the system where the role is asserted, with endogenous agonist excluded?
- How should this agent be stopped, given that sustained suppression of baseline activity up-regulates the target?

## 22. Axiom bindings
- A01 Contextualized identity: the role holds for a named target, system and receptor density.
- A03 Observation-state separation: a fall in response is not negative efficacy until residual endogenous agonist is excluded.
- A18 Contraindication precedence: abrupt withdrawal after sustained suppression is a declared blocking condition for an abrupt-stop plan.
- A21 Adverse response monitoring: rebound after cessation is monitored over a window set by receptor turnover.
- A45 Reference contextuality: negative efficacy is reported against a named basal state, preparation and control.

## 23. Source register
- S1: Milligan G, 2003, Constitutive activity and inverse agonists of G protein-coupled receptors: a current perspective, Molecular Pharmacology 64(6):1271 to 1276; page range not independently verified.
- S2: Bond RA and Ijzerman AP, 2006, Recent developments in constitutive receptor activity and inverse agonism, and their potential for GPCR drug discovery, Trends in Pharmacological Sciences 27(2):92 to 96; page range not independently verified.
- S3: Leff P, 1995, The two-state model of receptor activation, Trends in Pharmacological Sciences 16(3):89 to 97.
- S4: Wisler JW et al., 2007, A unique mechanism of beta-blocker action: carvedilol stimulates beta-arrestin signaling, Proceedings of the National Academy of Sciences 104(42):16657 to 16662; page range not independently verified.
- S5: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, receptor regulation and beta-adrenoceptor antagonists (chapter and page to confirm); not verified online in this pass.
- S6: Christopoulos A and Kenakin T, 2002, G protein-coupled receptor allosterism and complexing, Pharmacological Reviews 54(2):323 to 374.
- S7: Halvorsen S et al., 2022, 2022 ESC guidelines on cardiovascular assessment and management of patients undergoing non-cardiac surgery, European Heart Journal 43(39):3826 to 3924; recommendation on continuing established beta-blockade summarised from knowledge, not re-read in this pass.
- S8: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S9: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P007, P017 and P018.

## 24. Known gaps and limitations
Release finding: the parent is Ligand BCSO:0523 rather than Antagonist BCSO:0518, so the hierarchy does not record that every inverse agonist also reduces an agonist's action at the shared site and therefore satisfies the frozen Antagonist definition; the Antagonist record notes the same tension from its side. One of the two placements should change in a later release, or the module should declare that efficacy sign and antagonist function are orthogonal axes over Ligand. Second finding: the class is system-relative in a way the definition does not state, because the same ligand is an inverse agonist only where constitutive activity exists; "reduces constitutive activity below basal" presupposes a system, and the record makes the system a required attribute. Third finding: the release has no class for the active and inactive conformational states that the definition's "inactive target states" refers to, so the mechanism can be stated only as a parameter ratio. Wanted links: BCSOR:033 BCSO:0568 Neutral antagonist, Tier 3, the contrast that defines the class operationally; BCSOR:024 BCSO:0340 Target up-regulation, Tier 2 in M05, for the withdrawal-rebound mechanism, which is in scope at this tier but belongs with that record's own account of regulation and is named here rather than asserted.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
