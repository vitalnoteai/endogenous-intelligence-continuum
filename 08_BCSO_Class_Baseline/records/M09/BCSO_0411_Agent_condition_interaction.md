---
id: BCSO:0411
label: Agent-condition interaction
module: M09
parent: BCSO:0146
constraints: A03, A12, A21
predicates: none
links:
  - BCSOR:027 BCSO:0188 | the agent's disposition or response is moderated by the patient's clinical condition (shock, renal or hepatic failure)
  - BCSOR:097 BCSO:0577 | the condition is coupled to the agent's clearance, the parameter through which most disease effects on disposition act
  - BCSOR:028 BCSO:0095 | the interaction can show itself as an altered manifestation, for example tachycardia blunted by beta-blockade in haemorrhage
  - BCSOR:098 BCSO:0289 | an agent that worsens the condition creates a hazardous state, for example a negative inotrope in cardiogenic shock
---
# BCSO:0411 Agent-condition interaction

## 1. Identity
ID BCSO:0411, label Agent-condition interaction, module M09 Intervention & Treatment Logic, release parent BCSO:0146 Interaction.
Release definition (RC-3.0 draft, Tier 2): "Interaction in which a system condition alters an agent's disposition or response, or the agent worsens the condition."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relational entity between an agent and a state of the system receiving it (drug-disease interaction). Parent Interaction fits. [authoring judgment]

## 3. Scope and distinctions
Three kinds of instance fall under the definition: the condition alters disposition (shock lowers hepatic and renal perfusion and so the clearance of high-extraction and renally cleared drugs [S2, moderate]; renal failure lowers vancomycin clearance [S3, high]); the condition alters response (acidosis and sepsis are associated with reduced vascular responsiveness to catecholamines [S4, low]); and the agent worsens the condition (a beta-blocker or a negative inotrope in cardiogenic shock; a nephrotoxin in acute kidney injury) [S4, high].
- Pharmacokinetic interaction BCSO:0408 and Pharmacodynamic interaction BCSO:0407: between agents. Test: is the modifier another agent or a state of the system?
- Contraindication BCSO:0145: the rule that may follow from a severe agent-condition interaction; the interaction is the relation, the contraindication the decision consequence.
- Kinetic covariate BCSO:0601: the variable (creatinine clearance, weight) through which a condition's effect on disposition is modelled.
- Adverse effect BCSO:0149: a harm; an agent worsening a condition is an adverse effect specific to that condition.

## 4. Necessary conditions
- An agent present at an effective level.
- A declared condition of the system over an overlapping interval.
- A change in the agent's disposition or response attributable to the condition, or a worsening of the condition attributable to the agent, under a stated mechanism.

## 5. Required attributes
- `agent_ref`, `condition_ref`, `direction` (condition on agent disposition, condition on agent response, agent on condition), `mechanism` (organ flow, clearance, receptor responsiveness, physiological opposition), `magnitude`, `masked_observables[]`, `management` (dose adjustment, avoid, monitor), `time_course` linked to the condition's course.

## 6. Connections
- is_a Interaction BCSO:0146 (release parent, M09).
- moderated by (BCSOR:027) BCSO:0188 Clinical condition: shock, renal or hepatic failure.
- coupled to (BCSOR:097) BCSO:0577 Clearance: the main disposition parameter a condition changes.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: masked or altered signs.
- has hazard (BCSOR:098) BCSO:0289 Hazardous state: an agent pushing a fragile condition further.
- Incoming: Interaction perpetrator BCSO:0416 can be borne by the condition.

## 7. Domain profile bindings
Not warranted: drug-disease interactions are coded in medication knowledge bases as pairs of a drug product and a condition code, which belong in a medication profile.

## 8. Physiological exemplar
Haemorrhagic shock in a patient on chronic metoprolol: beta-blockade blunts the compensatory tachycardia, so heart rate and shock index understate blood loss [S5, moderate]. This is an agent altering how the condition presents, which the definition does not name explicitly (field 24). In the same patient, shock lowers hepatic blood flow, which lowers the clearance of high-extraction drugs given during resuscitation [S2, moderate].

## 9. Failure and pathophysiology
Failures: dosing as if organ function were normal (accumulation of renally cleared drugs in acute kidney injury) [S3, high]; reading a masked sign as reassurance (heart rate under beta-blockade) [S5, moderate]; giving an agent that worsens the limiting condition (negative inotropes in low-output states) [S4, high]; and failing to re-dose upward when the condition resolves and clearance recovers [authoring judgment].

## 10. Observables and measurement
Condition markers that predict the interaction (creatinine clearance, hepatic function, lactate and perfusion indices), drug exposure where measurable, and response observables with the masked ones flagged [S3, high] [authoring judgment].

## 11. Temporal behaviour
The interaction follows the condition's course: it intensifies as shock deepens or renal function falls, and reverses as they recover, often faster than doses are revised [S2, moderate].

## 12. Clinical reasoning use
Question: does this patient's condition change what this drug does or how it is handled, and could the drug worsen the condition or hide it? Ignoring the class leaves doses unadjusted for organ failure and lets a masked sign pass as normal; the why_needed draft (drug-disease interactions; renal, hepatic, cardiac failure effects) holds [S1, high].

## 13. Intervention and pharmacological evidence
Dose adjustment of renally cleared drugs to renal function, for vancomycin by AUC-guided dosing [Evidence: expert consensus] [S3, high]. Altered pharmacokinetics in critical illness, including reduced clearance with hypoperfusion and altered Vd [Evidence: observational] [S2, moderate]. Avoid negative inotropes in decompensated low-output states [Evidence: mechanistic] [S4, high].

## 14. Non-biological realization
A degraded host altering how a workload is processed: memory pressure slowing cache eviction so a job's working set stays resident longer, or a job that, by allocating more memory, pushes the host further into swapping. The release note gives memory pressure slowing eviction [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Disposition: CL(z) = CL_ref · g(z), with z the condition covariate (for renal clearance g = CrCl/CrCl_ref under proportional scaling; for high-extraction hepatic clearance CL_H ≈ Q_H(z)) [S6, high]. Response: E(C | z) = E_max(z)·C^n/(EC50(z)^n + C^n). Agent on condition: dz/dt = h(z) + k·u(t), with k the agent's effect on the condition's state [authoring judgment].

## 16. Parameters and ranges
- adult hepatic blood flow, resting | Q_H | about 1.5 | L/min | [S6, moderate]
- normal adult creatinine clearance | CrCl | about 90 to 130 | mL/min | [S6, moderate]
- condition scaling of clearance | g_z | condition- and agent-specific | dimensionless | [authoring judgment]

## 17. Computational realization
An `AgentConditionInteraction` relation between an active agent and an active condition. RT08 (planner) checks a proposed agent against active conditions and proposes dose adjustment; RT05 (semantic validator) marks observables masked by the interaction (heart rate under beta-blockade) and refuses to read them as normal (A03, A12); RT11 (monitor) re-evaluates when the condition marker moves. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names agent-condition interactions; a severe one becomes a contraindication input to P007 ActionAdmissible and a masked signal affects P002 and P003 through their observation channels.

## 19. Executable check
`agent_condition_check(agent, condition)` refuses to compute a dose from population clearance when a declared condition covariate (creatinine clearance, hepatic impairment) moves clearance beyond the profile threshold; refuses heart rate as a compensation signal while a beta-blocker interaction is active; and refuses an agent flagged as worsening an active limiting condition without an authorized exception.

## 20. Falsifier
If renally cleared drugs showed the same clearance in patients with severe renal impairment as in those with normal function, or if beta-blocked patients in haemorrhage showed the same heart-rate rise as unblocked ones, the interactions asserted here would be false.

## 21. Competency questions
- Does this patient's condition change this drug's clearance, volume or response?
- Could this drug worsen the condition that limits the patient?
- Which signs of the condition does this drug mask?

## 22. Axiom bindings
- A03 Observation-state separation: a masked sign is not the underlying state.
- A12 Uncertainty explicitness: a signal known to be masked is marked unreliable, not normal.
- A21 Adverse response monitoring: an agent that may worsen a condition requires monitoring of that condition.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0411.
- S2: Smith BS, Yogaratnam D, Levasseur-Franklin KE, Forni A and Fong J, 2012, Introduction to drug pharmacokinetics in the critically ill patient, Chest 141(5):1327 to 1336.
- S3: Rybak MJ, Le J, Lodise TP et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline and review, American Journal of Health-System Pharmacy 77(11):835 to 864.
- S4: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapters on adrenergic agonists and antagonists and on heart failure therapy; edition and page to confirm.
- S5: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, shock chapter (beta-blockers and the tachycardic response); edition and page to confirm.
- S6: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the definition covers "condition alters agent" and "agent worsens condition" but not "agent masks condition" (beta-blockade hiding compensatory tachycardia), which is the central case in the shock exemplar and the one the Tier 1 record BCSO:0407 handed to this class; the definition should add "or the agent alters how the condition manifests". The claim that acidosis reduces catecholamine responsiveness is graded low: it is widely taught but this record has no primary source for it. Relation wished for: "masks / masked by" from an agent to a manifestation or indicator (BCSOR:028 manifests as is used, which reads from the interaction to the altered sign). Wanted link outside scope: none.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
