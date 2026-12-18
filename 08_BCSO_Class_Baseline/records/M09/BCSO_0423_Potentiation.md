---
id: BCSO:0423
label: Potentiation
module: M09
parent: BCSO:0146
constraints: A14, A21, A39
predicates: none
links:
  - BCSOR:121 BCSO:0520 | modulates: the potentiator shifts or raises the active agent's concentration-response relationship without supplying the effect itself
  - BCSOR:028 BCSO:0095 | potentiation shows itself as a larger response to the active agent at the same dose
  - BCSOR:098 BCSO:0289 | an unplanned potentiation, or a planned one without dose reduction, can push the active agent's effect into a hazardous state
---
# BCSO:0423 Potentiation

## 1. Identity
ID BCSO:0423, label Potentiation, module M09 Intervention & Treatment Logic, release parent BCSO:0146 Interaction.
Release definition (RC-3.0 draft, Tier 2): "An increase in the effect of an active agent produced by a second agent that has little or no effect alone."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relational entity between an active agent (the potentiated, or victim, agent) and a second agent (the potentiator, or perpetrator) that is inert or nearly so on the endpoint. Parent Interaction fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the active agent, the potentiator, the endpoint, the mechanism and the size of the increase. Clavulanic acid has weak antibacterial activity alone but inhibits bacterial beta-lactamases and so restores amoxicillin's activity against beta-lactamase-producing organisms [S2, high]. Probenecid, which has no antibacterial effect, raises penicillin concentrations by blocking its renal tubular secretion [S2, high].
- Synergy BCSO:0427: both agents have an effect alone. Test: does the second agent move the endpoint when given alone?
- Permissive effect BCSO:0648: one agent must be present for another to act at all (the second's effect is near zero without it). Potentiation enlarges an effect that exists without the potentiator. The two overlap; corticosteroids and catecholamines are cited for both.
- Pharmacokinetic interaction BCSO:0408: probenecid potentiates penicillin through exposure; that instance is both a potentiation (by effect) and a PK interaction (by mechanism). A potentiation record states which.
- Positive allosteric modulator BCSO:0555: a mechanism class (a benzodiazepine raising the response to GABA) that produces potentiation of an endogenous ligand.

## 4. Necessary conditions
- An active agent with a measurable effect on the endpoint.
- A second agent with little or no effect on that endpoint alone, shown, not assumed.
- An increase of the active agent's effect in the second agent's presence, beyond a declared tolerance.

## 5. Required attributes
- `active_agent_ref`, `potentiator_ref`, `endpoint`, `potentiator_alone_effect` with interval, `fold_shift` or effect increase, `mechanism` (pharmacokinetic, protection from degradation, allosteric, receptor sensitization), `exposure_check`, `planned` (therapeutic) or `unplanned`, `dose_adjustment` of the active agent.

## 6. Connections
- is_a Interaction BCSO:0146 (release parent, M09).
- modulates (BCSOR:121) BCSO:0520 Concentration-response relationship: the potentiator shifts the active agent's curve left or raises it, without supplying the effect.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: a larger response to an unchanged dose.
- has hazard (BCSOR:098) BCSO:0289 Hazardous state: an active agent dosed for its unpotentiated effect overshoots.

## 7. Domain profile bindings
Not warranted: potentiation is a pharmacological classification; fixed combination products are coded as products, not as instances of this class.

## 8. Physiological exemplar
Hydrocortisone in septic shock: the Surviving Sepsis Campaign suggests intravenous corticosteroids for adults with septic shock and an ongoing vasopressor requirement, typically hydrocortisone 200 mg/day started at a noradrenaline dose of at least 0.25 micrograms/kg/min for at least 4 hours [S3, high]. In ADRENAL, hydrocortisone shortened time to resolution of shock without changing 90-day mortality [S4, high]. Glucocorticoids are understood to restore vascular responsiveness to catecholamines, which fits potentiation (or a permissive effect) on the MAP response to noradrenaline [S2, moderate]. Whether hydrocortisone has "little or no effect alone" on MAP is not cleanly shown, so the case is a borderline instance (field 24).

## 9. Failure and pathophysiology
Unplanned potentiation causes toxicity when the active agent is dosed for its usual effect; planned potentiation fails when the potentiator is stopped abruptly and the active agent's effect falls (loss of vasopressor responsiveness after corticosteroids are withdrawn is a reasoning hazard to monitor) [authoring judgment]. Reasoning fails when an inert agent is assumed to be inert on all endpoints [authoring judgment].

## 10. Observables and measurement
Effect of the active agent with and without the potentiator at matched doses (or a leftward shift of its concentration-response curve, as a fold change in EC50), plus the potentiator's own effect alone. Exposure of the active agent is measured to separate PK from PD mechanisms [S2, high]. In the shock case, the observable is the noradrenaline dose needed to hold MAP 65 mmHg before and after hydrocortisone [S3, high] [authoring judgment].

## 11. Temporal behaviour
Onset follows the potentiator's mechanism: immediate for enzyme protection (clavulanate), hours for genomic glucocorticoid effects [S2, moderate]. Offset follows the potentiator's elimination or the reversal of its mechanism.

## 12. Clinical reasoning use
Question: is a second agent, inert on its own, increasing the effect of the active agent, so that the active agent's dose or monitoring must change? Ignoring the class leads to overshoot when a potentiator is added and to loss of control when it is stopped; the why_needed draft (distinct from synergy between two active agents) holds [S1, high].

## 13. Intervention and pharmacological evidence
Beta-lactamase inhibitors combined with beta-lactams [Evidence: mechanistic] [S2, high]. Corticosteroids in septic shock with ongoing vasopressor need [Evidence: guideline] [S3, high]; faster shock resolution without mortality difference [Evidence: RCT] [S4, high].

## 14. Non-biological realization
A retrieval index that answers nothing on its own but raises a model's accuracy on factual questions, or a cache that has no function alone but raises a service's throughput. The release translation note names a helper inert alone that amplifies another capability [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With the active agent's curve E_A(C) = E_max·C^n/(EC50^n + C^n) and potentiator concentration P, potentiation is E_A(C | P) > E_A(C | 0) while E_P(P) ≈ 0. A pure sensitizing potentiator scales potency: EC50(P) = EC50/(1 + P/K_pot) or a fold shift FS = EC50(0)/EC50(P) > 1; an efficacy-raising potentiator increases E_max [S2, moderate] [authoring judgment].

## 16. Parameters and ranges
- potency fold shift of the active agent | FS_pot | agent-pair-specific | dimensionless | [authoring judgment]
- hydrocortisone dose suggested in septic shock with ongoing vasopressor need | D_HC | 200 | mg/day | [S3, high]
- noradrenaline dose at which corticosteroids are suggested | r_NE_steroid | 0.25 | micrograms/kg/min | [S3, high]

## 17. Computational realization
A `Potentiation` relation between an active agent and a potentiator, with mechanism and fold shift. RT08 (planner) proposes a dose review of the active agent when a potentiator starts or stops; RT11 (monitor) watches the active agent's response after either change; RT05 (semantic validator) refuses the label when the second agent's effect alone is not shown to be small. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names potentiation; its consequences reach P007 ActionAdmissible through dose and safety terms of the active agent's regimen.

## 19. Executable check
`validate_potentiation(r)` refuses a potentiation whose second agent has a material effect alone (route it to synergy), refuses a record without the mechanism declared as PK or PD, and refuses a planned potentiation whose active-agent regimen has no review on start and stop of the potentiator.

## 20. Falsifier
If clavulanic acid did not lower the amoxicillin concentration needed to inhibit beta-lactamase-producing strains, or if it inhibited them strongly alone, the potentiation cited here would be false.

## 21. Competency questions
- Is the second agent inert on this endpoint, and by how much does it increase the active agent's effect?
- Is the potentiation pharmacokinetic or pharmacodynamic?
- What happens to the active agent's effect when the potentiator is stopped?

## 22. Axiom bindings
- A14 Causal-claim burden: the record states mechanism and the evidence that the potentiator is inert alone.
- A21 Adverse response monitoring: potentiation can push the active agent into toxicity.
- A39 Model-error allowance: "inert alone" is a model assumption that may fail on other endpoints.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0423.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapters on penicillins and beta-lactamase inhibitors, renal drug excretion, and adrenocorticosteroids; edition and page to confirm.
- S3: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: Venkatesh B, Finfer S, Cohen J et al., 2018, Adjunctive glucocorticoid therapy in patients with septic shock, New England Journal of Medicine 378(9):797 to 808.

## 24. Known gaps and limitations
Release finding: Potentiation and Permissive effect BCSO:0648 overlap; the release should state the test (potentiation enlarges an existing effect, permissive effect enables an effect near zero without the helper). Probenecid potentiates through exposure, so potentiation is classified by effect, crossing the PD/PK split of BCSO:0407 and BCSO:0408; the definition does not say whether a PK mechanism counts. Relations wished for: "potentiates / potentiated by" and "perpetrator of / victim of" between agents, so the active and helper agents can be linked directly (Interaction perpetrator BCSO:0416 and Interaction victim BCSO:0417 are role classes with no agent-to-agent relation). The hydrocortisone case is borderline because its own effect on MAP is not shown to be negligible.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
