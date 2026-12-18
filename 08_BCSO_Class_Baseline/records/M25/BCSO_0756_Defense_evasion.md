---
id: BCSO:0756
label: Defense evasion
module: M25
parent: BCSO:0293
constraints: A12, A30, A58, A39
predicates: none
links:
  - BCSOR:111 BCSO:0749 | inhibits: evasion defeats the discrimination that gates effector action
  - BCSOR:111 BCSO:0760 | inhibits: concealing conserved patterns defeats pre-encoded detectors
  - BCSOR:111 BCSO:0757 | inhibits: antigenic change makes retained memory detectors miss
  - BCSOR:019 BCSO:0768 | perturbed by: evasion alters or conceals the recognized pattern
  - BCSOR:025 BCSO:0769 | contributes to: evasion capability raises the damage a replicator can cause
  - BCSOR:117 BCSO:0761 | quality of: evasion is characteristically a property of an invasive replicator's behaviour
---
# BCSO:0756 Defense evasion

## 1. Identity
ID BCSO:0756, label Defense evasion, module M25 Defense, Immunity & Repair, parent BCSO:0293 Adversarial perturbation (RC-3.0 draft addition, Tier 2).
Definition: "Process by which a threat avoids detection or neutralization by altering, concealing or suppressing recognized features or defense effectors."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process. Parent Adversarial perturbation BCSO:0293 is defined as a perturbation "intentionally or strategically constructed", which does not literally hold of a virus; the release's own why_needed says this class exists because BCSO:0294 Strategic adaptation excludes non-agentive cases, and the same objection applies in weaker form to BCSO:0293 (field 24). Evasion is selected, not designed, and the selection is real even though no agent intends it. [authoring judgment]

## 3. Scope and distinctions
Three sub-kinds follow the definition's three verbs. Altering: influenza antigenic drift and shift, HIV envelope variation, trypanosome variant surface glycoprotein switching. Concealing: polysaccharide capsules that hide surface patterns, intracellular residence, latency with minimal gene expression. Suppressing: viral proteins that block interferon signalling, staphylococcal leukocidins that kill neutrophils, tumour PD-L1 upregulation that engages a host checkpoint [S1, high] [S2, high].
- Strategic adaptation BCSO:0294: an agent changing behaviour in response to a rule or detector. Evasion includes non-agentive, selection-driven cases.
- Defense deficiency BCSO:0755: the host's capacity is short. Here capacity is intact and defeated.
- Virulence BCSO:0769: the disposition to cause damage; evasion is one of its mechanisms and raises it.
- Intervention resistance BCSO:0329: escape from a therapeutic agent, not from the host's own defense; the mathematics is the same, the evaded mechanism is not.
- Self-tolerance BCSO:0766: the host's own non-responsiveness; a threat that mimics self exploits tolerance rather than defeating discrimination, and the two are hard to tell apart in practice.

## 4. Necessary conditions
- An operating defense mechanism that would otherwise detect or neutralize the threat.
- A change in the threat, or an action by it, that removes or blunts that detection or neutralization.
- The change must be in the threat's features, concealment or effect on effectors, not in the host's capacity.

## 5. Required attributes
- `threat_ref`, `evaded_mechanism_ref`, `mode` (alter, conceal, suppress), `feature_changed`, `evidence` for the attribution, `time` (A02).

## 6. Connections
- is_a BCSO:0293 Adversarial perturbation (parent).
- inhibits (BCSOR:111) BCSO:0749 Self-nonself discrimination: mimicry and feature loss defeat the classification that gates effectors.
- inhibits (BCSOR:111) BCSO:0760 Innate defense: capsules, interferon antagonists and effector-killing toxins defeat the pre-encoded first line.
- inhibits (BCSOR:111) BCSO:0757 Defense memory: antigenic drift makes retained detectors miss, which is why influenza vaccines are reformulated [S3, high].
- perturbed by (BCSOR:019) BCSO:0768 Threat-associated pattern: read as the pattern being perturbed; the recognized feature is what changes.
- contributes to (BCSOR:025) BCSO:0769 Virulence: evasion raises realized host damage by extending replication under an intact defense.
- quality of (BCSOR:117) BCSO:0761 Invasive replicator: read as the evasion capability inhering in the replicator as a characteristic of its behaviour.

## 7. Domain profile bindings
Not warranted: evasion mechanisms are described in microbiology and oncology literature but no clinical terminology codes the mechanism, only the resulting infection or tumour.

## 8. Physiological exemplar
Influenza A antigenic drift is the canonical instance: point mutations in haemagglutinin accumulate under antibody pressure, so detectors selected against last season's strain bind the current one less well, and the vaccine composition is reviewed twice yearly by WHO [S3, high]. A second instance from the shock exemplar: Staphylococcus aureus secretes leukocidins that lyse neutrophils and protein A that binds antibody Fc the wrong way round, so a host with a normal neutrophil count is still outmatched at the site [S2, high]. A third: tumour cells upregulate PD-L1 and so recruit a host checkpoint against the response aimed at them [S4, high].

## 9. Failure and pathophysiology
Evasion is the threat's success and the host's failure mode. Its clinical consequences are reinfection with a drifted strain, chronic infection under an active response (hepatitis B and C, HIV, tuberculosis), vaccine escape, and tumour progression under an intact immune system [S1, high] [S3, high]. The reasoning error is reading failed clearance as host deficiency and testing the host rather than the organism, which sends investigation in the wrong direction (A39: the model may be inadequate for this threat) [authoring judgment].

## 10. Observables and measurement
Sequence change in the targeted feature (nucleotide or amino-acid substitutions in the epitope), loss of binding or neutralization in vitro (neutralization titre fold-change against reference serum), antigenic cartography distance, PD-L1 expression, phenotypic assays for interferon antagonism [S3, high] [S4, moderate]. Attribution of a sequence change to immune pressure needs a selection argument, not just the change itself (A14 logic) [authoring judgment].

## 11. Temporal behaviour
Within-host escape can appear in weeks (HIV cytotoxic T-cell escape, hepatitis B surface variants). Population-level drift accumulates over seasons, which is why northern and southern hemisphere influenza vaccine compositions are reviewed twice each year [S3, high]. Latency can suspend the process for years with no change in the threat at all.

## 12. Clinical reasoning use
Question: did defense fail because the host is short, or because the threat got around it? It changes investigation (sequence or phenotype the organism rather than test the host), prophylaxis (reformulate or switch rather than boost), and expectation (a drifted strain reinfects a correctly immune host, which is not vaccine failure in the usual sense) [S3, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Counter-evasion strategies are established. Conjugate vaccines defeat polysaccharide concealment by linking the capsule to a protein carrier, making a T-dependent response possible in infants, and have reduced invasive Haemophilus influenzae type b and pneumococcal disease substantially [Evidence: observational] [S5, high]. Annual reformulation of influenza vaccine follows the drift [Evidence: guideline] [S3, high]. Combination antiretroviral therapy raises the genetic barrier so that single escape mutations do not suffice [Evidence: RCT] [S6, high]. Checkpoint blockade reverses the tumour's recruitment of a host checkpoint [Evidence: RCT] [S4, high].

## 14. Non-biological realization
Obfuscated or polymorphic malware that changes its signature each generation, a prompt injection reworded until it passes a filter, and attacks that disable logging or kill the monitoring agent before acting, which is the suppression mode exactly [authoring judgment] [S7, high]. Mapping kind: functional, with genuine structural similarity in the alter-conceal-suppress taxonomy; TM0. The counterpart is stronger than most in this module because the computational case has real agency, where the biological one has selection; this record treats both as the same process class and says so.

## 15. Mathematical representation
With detector-threat match m in [0, 1] and clearance rate c(m) = c_max·m, escape is the growth of variants with lower m: d(fraction_escape)/dt = s·fraction·(1 − fraction), s = c(m_wild) − c(m_escape) minus any fitness cost. Evasion is therefore selection with a cost term: escape dominates when the clearance advantage exceeds the replicative penalty, which is why many escape variants are less fit and revert when pressure is removed.

## 16. Parameters and ranges
- interval at which WHO reviews influenza vaccine composition | t_review_flu | twice per year (about every 6) | months | [S3, high]
- selection coefficient at which an escape variant sweeps a within-host population | s_escape | agent-specific | per generation | [authoring judgment]

## 17. Computational realization
An `EvasionEvent` record `{threat, evaded_mechanism, mode, feature_changed, evidence, time}`. RT05 refuses to attribute failed clearance to evasion without evidence of a change in the threat, and equally refuses a host-deficiency conclusion when the organism was not characterized; RT06 versions detector and threat features so a later miss is traceable to the change; RT09 treats a suppression-mode event (effectors or monitoring disabled) as a safety-relevant finding, since the host's information channel is the thing attacked (A58). [authoring judgment]

## 18. Predicate roles
No predicate names Defense evasion in its source basis. It is a standard explanation for P011 Recurrence after an apparently adequate response, and it is a reason A58 requires adversarial behaviour to be modelled apart from random disturbance [authoring judgment].

## 19. Executable check
`validate_evasion(e)` refuses an instance with no named evaded mechanism, refuses one with no evidence of a change in the threat's features or behaviour, refuses an attribution that is equally explained by a documented host deficiency unless both are asserted, and refuses to treat drug resistance as defense evasion.

## 20. Falsifier
If a threat failed to be cleared while its recognized features, concealment and effect on effectors were all shown unchanged from a reference the host demonstrably clears, then evasion is not the mechanism and the failure lies with host capacity or with the model (A30).

## 21. Competency questions
- Which defense mechanism was evaded, and by altering, concealing or suppressing?
- Is failed clearance explained by the threat's change or the host's shortfall?
- Does the counter-measure raise the barrier enough that single changes no longer suffice?

## 22. Axiom bindings
- A12 Uncertainty explicitness: "evasion suspected" is not "evasion shown"; the attribution carries its evidence.
- A30 Counterexample obligation: the record states the observation that would count against the attribution.
- A39 Model-error allowance: a threat that evades is an out-of-distribution condition for the detector set.
- A58 Adversarial distinction: selection-driven escape is modelled apart from random variation.

## 23. Source register
- S1: Murphy K, Weaver C and Berg L, 2022, Janeway's Immunobiology, 10th edition, W. W. Norton; chapter on evasion and subversion of immune defenses; edition and page to confirm.
- S2: Spaan AN, Surewaard BGJ, Nijland R and van Strijp JAG, 2013, Neutrophils versus Staphylococcus aureus: a biological tug of war, Annual Review of Microbiology 67:629 to 650.
- S3: World Health Organization, Recommendations on the composition of influenza virus vaccines, https://www.who.int/teams/global-influenza-programme/vaccines/who-recommendations; composition is reviewed twice yearly for the northern and southern hemisphere seasons; specific season page to confirm.
- S4: Sharpe AH and Pauken KE, 2018, The diverse functions of the PD1 inhibitory pathway, Nature Reviews Immunology 18(3):153 to 167.
- S5: Centers for Disease Control and Prevention, 2021, Epidemiology and Prevention of Vaccine-Preventable Diseases (Pink Book), 14th edition, Haemophilus influenzae type b and pneumococcal chapters; page to confirm.
- S6: Gulick RM et al., 1997, Treatment with indinavir, zidovudine, and lamivudine in adults with HIV infection and prior antiretroviral therapy, New England Journal of Medicine 337(11):734 to 739.
- S7: Denning DE, 1987, An intrusion-detection model, IEEE Transactions on Software Engineering SE-13(2):222 to 232.

## 24. Known gaps and limitations
Release finding: the parent Adversarial perturbation BCSO:0293 is defined as "intentionally or strategically constructed", which is false of a drifting virus; the class was added precisely because BCSO:0294 excludes non-agentive cases, so the same exclusion partly bites on the parent. A parent such as Pathological process BCSO:0081, or a "selected escape" class covering both evasion and intervention resistance, would hold every instance. BCSOR:019 perturbed by had to be used with the threat pattern as target to say that the recognized feature changes, which inverts the natural reading; and nothing in the relation set says "the same mathematics as", which is the honest relation between this class and Intervention resistance BCSO:0329. Mimicry of self exploits Self-tolerance BCSO:0766 rather than defeating discrimination, and the release gives no way to separate the two mechanisms.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
