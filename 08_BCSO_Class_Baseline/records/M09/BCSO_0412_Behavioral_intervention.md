---
id: BCSO:0412
label: Behavioral intervention
module: M09
parent: BCSO:0133
constraints: A16, A20
predicates: none
links:
  - BCSOR:026 BCSO:0672 | the intervention's effect is mediated by the recipient's own learning
  - BCSOR:039 BCSO:0699 | it targets the recipient's motivational state, one of the decision processes through which it acts
  - BCSOR:039 BCSO:0400 | a common target is adherence to another intervention, such as a prescribed medicine
  - BCSOR:013 BCSO:0034 | it acts through feedback, instruction and reward delivered to the recipient rather than through physical modification
  - BCSOR:117 BCSO:0405 | has quality: delivery as designed (fidelity) is a quality of every behavioural intervention and limits what its outcome can show
  - BCSOR:126 BCSO:0114 | counteracts: a behavioural intervention is chosen to oppose a diagnosed behavioural mechanism (a capability, opportunity or motivation deficit)
---
# BCSO:0412 Behavioral intervention

## 1. Identity
ID BCSO:0412, label Behavioral intervention, module M09 Intervention & Treatment Logic, release parent BCSO:0133 Intervention.
Release definition (RC-3.0 draft, Tier 2): "An intervention acting through the recipient's own learning, motivation or decision processes rather than direct physical modification."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: a planned intervention whose causal path runs through the recipient's cognition and behaviour. Parent Intervention fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the target behaviour, the behavioural diagnosis (what capability, opportunity or motivation deficit maintains it), the techniques used (from a named taxonomy), the dose (sessions, contact time), the deliverer and the fidelity assessment. The COM-B model frames behaviour as arising from capability, opportunity and motivation, and the Behaviour Change Wheel links that diagnosis to intervention functions [S2, high]; the BCT Taxonomy v1 lists 93 techniques such as goal setting, self-monitoring and feedback on behaviour [S3, high].
- Structural intervention BCSO:0425: changes the system's components or topology. Test: does the intervention work if the recipient does not learn, decide or act differently?
- Self-management BCSO:0799: the recipient's own ongoing management; a behavioural intervention may teach it.
- Pharmacological intervention: acts on targets by binding; a drug can change motivation (nicotine replacement), but its causal path is pharmacological, not learning.
- Population-level intervention BCSO:0792: may be behavioural (a mass-media campaign) or structural (a tax); the delivery scale is separate from the causal path.

## 4. Necessary conditions
- A target behaviour or decision of the recipient.
- A causal path through the recipient's learning, motivation or decision processes.
- No direct physical modification of the target system as the mechanism of effect.

## 5. Required attributes
- `target_behaviour`, `behavioural_diagnosis` (COM-B component or equivalent), `techniques[]` with taxonomy codes, `dose` (sessions, duration, intensity), `deliverer` and setting, `fidelity_measure`, `outcome` (behaviour and downstream health outcome), `follow_up_horizon` for maintenance.

## 6. Connections
- is_a Intervention BCSO:0133 (release parent, M09).
- mediated by (BCSOR:026) BCSO:0672 Learning.
- targets (BCSOR:039) BCSO:0699 Motivational state.
- targets (BCSOR:039) BCSO:0400 Adherence: for example adherence to secondary-prevention medicines.
- acts through (BCSOR:013) BCSO:0034 Feedback: feedback on behaviour is a core technique.
- has quality (BCSOR:117) BCSO:0405 Intervention fidelity.
- counteracts (BCSOR:126) BCSO:0114 Mechanism hypothesis: the behavioural diagnosis is the mechanism the intervention is matched to (P018).

## 7. Domain profile bindings
In a behavioural-science profile, techniques bind to BCT Taxonomy v1 codes (for example 2.2 Feedback on behaviour) [S3, high]; the neutral class carries no code.

## 8. Physiological exemplar
The shock exemplar does not fit a behavioural intervention in the acute phase; the honest clinical example is secondary: a patient discharged after septic shock or haemorrhage with new long-term medicines, where adherence support (education, self-monitoring, prompts, feedback) is a behavioural intervention whose target is the behaviour of taking the medicine [authoring judgment]. Interventions to improve medication adherence show modest and inconsistent effects, and complex multi-component ones are the most often effective [S4, moderate].

## 9. Failure and pathophysiology
Failures: a mismatched diagnosis (education given for a motivation or opportunity deficit) [S2, high]; low fidelity, so the intervention tested was not the one designed; decay of effect after contact ends; and outcome measured only as self-report, which overstates change [S4, moderate] [authoring judgment].

## 10. Observables and measurement
Behaviour itself (pill counts, pharmacy refill, electronic monitoring for adherence; activity monitors), mediators (knowledge, self-efficacy, motivation scales), fidelity (session recordings coded against the manual), and downstream outcomes [S4, moderate] [S5, high].

## 11. Temporal behaviour
Effects build over sessions and commonly decay after contact ends unless habits form or maintenance contacts continue; follow-up of at least 6 to 12 months is needed to claim maintenance [S5, moderate].

## 12. Clinical reasoning use
Question: is the problem maintained by what the person does or decides, and if so, which deficit is it, and which techniques match it? Ignoring the class leads to repeated education for problems that are not knowledge deficits; the why_needed draft (physical, behavioural and psychological therapies; COM-B) holds [S1, high].

## 13. Intervention and pharmacological evidence
COM-B and the Behaviour Change Wheel for designing interventions from a behavioural diagnosis [Evidence: expert consensus] [S2, high]. Medication adherence interventions: modest, inconsistent effects [Evidence: RCT] [S4, moderate]. NICE recommends that behaviour change interventions specify techniques, be delivered with fidelity and be evaluated [Evidence: guideline] [S5, high].

## 14. Non-biological realization
Shaping an AI agent by instruction, feedback or reward rather than by editing its weights directly: a system prompt, few-shot examples, or a reward signal in reinforcement learning, which act through the agent's own learning or in-context decision process. The release note names this mapping [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A causal path u → m → b → y: intervention u acts on mediators m (capability, opportunity, motivation), which change behaviour b, which changes outcome y. The behaviour is modelled as b_t = σ(w_C·C_t + w_O·O_t + w_M·M_t), with learning updating the mediators: M_{t+1} = M_t + α·(r_t − M_t) for a reward-driven component [S2, high] [authoring judgment]. The effect on y is identified only through the mediating behaviour.

## 16. Parameters and ranges
- number of techniques in BCT Taxonomy v1 | N_BCT | 93 | techniques | [S3, high]
- follow-up horizon to claim maintenance of behaviour change | H_maint | 6 to 12 | months | [S5, moderate]
- per-session learning rate in a reward-driven model | alpha_learn | model-specific | dimensionless | [authoring judgment]

## 17. Computational realization
A `BehavioralIntervention` object with target behaviour, diagnosis, technique codes, dose, deliverer and fidelity plan. RT05 (semantic validator) refuses one without a behavioural diagnosis or technique specification; RT11 (monitor) tracks behaviour and fidelity; RT08 (planner) refuses to count nonresponse as treatment failure until fidelity is shown (A20). [authoring judgment]

## 18. Predicate roles
No predicate names this class, so none is bound. Its matched mechanism, the behavioural diagnosis linked through BCSOR:126, is what P018 MechanismMatched reads; nonresponse after delivery with fidelity is what P017 ReassessmentRequired reads.

## 19. Executable check
`validate_behavioral(i)` refuses a behavioural intervention without target behaviour, behavioural diagnosis, techniques and dose; refuses an outcome evaluation without a fidelity measure; and refuses to classify an intervention as behavioural when its mechanism is binding to a pharmacological target.

## 20. Falsifier
If interventions matched to a COM-B diagnosis changed behaviour no more than interventions mismatched to it, the diagnosis-to-intervention link this record asserts through BCSOR:126 would be unsupported.

## 21. Competency questions
- Which behaviour is targeted, and which capability, opportunity or motivation deficit maintains it?
- Which techniques are used, at what dose, and was delivery faithful?
- Did the behaviour change, and did the change persist?

## 22. Axiom bindings
- A16 Intervention rationale: the intervention references its target behaviour, diagnosis and expected response.
- A20 Nonresponse reassessment: nonresponse after adequate delivery reopens the behavioural diagnosis.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0412.
- S2: Michie S, van Stralen MM and West R, 2011, The behaviour change wheel: a new method for characterising and designing behaviour change interventions, Implementation Science 6:42.
- S3: Michie S, Richardson M, Johnston M et al., 2013, The behavior change technique taxonomy (v1) of 93 hierarchically clustered techniques: building an international consensus for the reporting of behavior change interventions, Annals of Behavioral Medicine 46(1):81 to 95.
- S4: Nieuwlaat R, Wilczynski N, Navarro T et al., 2014, Interventions for enhancing medication adherence, Cochrane Database of Systematic Reviews (11):CD000011.
- S5: National Institute for Health and Care Excellence, 2014, Behaviour change: individual approaches, public health guideline PH49; recommendation numbers to confirm.

## 24. Known gaps and limitations
Release finding: the definition's "rather than direct physical modification" leaves mixed interventions (exercise training, which acts behaviourally to produce physical adaptation) without a rule; the record classes by the first causal step. The 6 to 12 month maintenance horizon is a convention in behaviour-change research and NICE guidance, graded moderate. BCSOR:039 targets BCSO:0699 Motivational state reads COM-B motivation as a motivational state, which is approximate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
