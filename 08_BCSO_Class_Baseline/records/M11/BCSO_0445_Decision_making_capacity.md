---
id: BCSO:0445
label: Decision-making capacity
module: M11
parent: Disposition
constraints: A02, A12, A25
predicates: none
links:
  - BCSOR:066 BCSO:0213 | capacity holds only for a specified decision at a specified time, not globally
  - BCSOR:111 BCSO:0078 | inhibited by: delirium, cerebral hypoperfusion, intoxication or severe pain can impede the abilities that make up capacity
  - BCSOR:112 BCSO:0187 | tested by: capacity is established by a structured assessment of the four abilities
  - BCSOR:115 BCSO:0444 | gates: a consent counts only if the principal had capacity when it was given
---
# BCSO:0445 Decision-making capacity

## 1. Identity
ID BCSO:0445, label Decision-making capacity, module M11 Governance & Workflow, RC-3.0 parent Disposition (upper level). Tier 1.
Definition (RC-3.0 additions): "The ability of an agent, for a specific decision at a specific time, to understand relevant information, appreciate consequences, reason, and express a choice."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A disposition of an agent, realized when the agent decides. Parent Disposition fits: capacity exists whether or not it is exercised, and it is lost or regained as the bearer's state changes. It is decision-specific, so one agent bears many capacities at once. [authoring judgment]

## 3. Scope and distinctions
An instance is one agent, one decision, one time, and a finding on each of the four abilities. Example: a patient in class II haemorrhage, alert and oriented, can understand and weigh the risks of transfusion; the same patient in class III, confused and agitated, may not.
- Competence: a legal status declared by a court. Capacity is a clinical determination for one decision [S1, high].
- Consent BCSO:0444: the permission capacity makes valid.
- Authority BCSO:0174: an institutional grant; capacity is a property of the person.
- Agent BCSO:0172: the bearer. Test: an agent remains an agent when capacity for a decision is lost.
- Dysfunction BCSO:0078: may impede capacity; a diagnosis alone does not establish incapacity [S2, high].

## 4. Necessary conditions
- Understanding of the relevant information.
- Appreciation of how it applies to oneself and of the consequences.
- Reasoning: comparing options and weighing them.
- Expressing a choice [S1, high]. The England and Wales statute frames these as understand, retain, use or weigh, and communicate [S2, high]. Loss of any one defeats capacity for that decision.

## 5. Required attributes
- `agent_ref`, `decision_ref`, `assessed_at` (A02), `assessor_ref`, `understanding`, `appreciation`, `reasoning`, `choice` (each met, not met or unknown), `instrument` (if any), `impeding_condition_ref`, `review_due`.

## 6. Connections
- is_a Disposition (RC-3.0 parent, upper level).
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: decision-specific and time-specific.
- inhibited by (BCSOR:111) BCSO:0078 Dysfunction: cerebral hypoperfusion in shock, delirium, intoxication.
- tested by (BCSOR:112) BCSO:0187 Assessment: a bedside capacity assessment, optionally with a structured instrument.
- gates (BCSOR:115) BCSO:0444 Consent: no capacity, no valid consent.

## 7. Domain profile bindings
Not warranted: decision-specific capacity has no single clean terminology code; the clinical profile records the assessment and its four findings rather than a concept code.

## 8. Physiological exemplar
In haemorrhage, mental status deteriorates with blood loss: anxious in class II, anxious and confused in class III, confused and lethargic in class IV [S3, moderate]. Cerebral hypoperfusion thus removes understanding and reasoning at the time decisions about transfusion and surgery are being made, and it can return with resuscitation. [authoring judgment]

## 9. Failure and pathophysiology
Capacity is lost by delirium, hypoperfusion, hypoxia, intoxication, sedation, severe pain, dementia or psychosis; fluctuating causes give fluctuating capacity [S1, high]. Reasoning failures: presuming incapacity from a diagnosis or an unwise choice, which the statute forbids [S2, high]; presuming capacity because the patient agrees; and missing incapacity, which in one study clinicians often did not recognize [S4, moderate].

## 10. Observables and measurement
Bedside interview against the four abilities; a structured instrument such as the MacCAT-T scores understanding, appreciation, reasoning and expression of choice separately [S5, moderate]. There is no universal cut-off; the instrument informs a clinical judgment. [authoring judgment]

## 11. Temporal behaviour
Capacity can change within minutes (resuscitation reversing hypoperfusion) or hours (delirium fluctuating); a determination is valid only for the decision and time assessed, and should be reviewed if the decision can wait until capacity may return [S2, high].

## 12. Clinical reasoning use
Question: can this person make this decision now, and if not, can it wait? Ignoring the class leads either to treating a confused patient's agreement or refusal as binding, or to overriding a capacitous refusal of transfusion [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Practicable steps to support the person to decide (information in accessible form, treating reversible causes, choosing the time) must be taken before concluding incapacity [Evidence: guideline] [S2, high]. Treating the impeding condition, here restoring perfusion, may restore capacity; this is reasoning from physiology, not a tested intervention [Evidence: expert consensus] [S3, moderate].

## 14. Non-biological realization
A competence check before an agent's or operator's instruction is accepted as authoritative: is the requesting agent in a state (authenticated, not degraded, within its model's validated input range) to issue this instruction now? Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Cap(agent, d, t) = U(agent, d, t) ∧ A(agent, d, t) ∧ R(agent, d, t) ∧ C(agent, d, t), each three-valued; Cap is UNKNOWN if any ability is unknown and none is FALSE. The statutory presumption sets the default prior to assessment to TRUE for adults, but a runtime that must gate a high-consequence decision on it records the default as presumed, not assessed.

## 16. Parameters and ranges
- MacCAT-T understanding subscale range | U_score | 0 to 6 | points | [S5, moderate]
- MacCAT-T appreciation subscale range | A_score | 0 to 4 | points | [S5, moderate]
- MacCAT-T reasoning subscale range | R_score | 0 to 8 | points | [S5, moderate]
- MacCAT-T expressing a choice subscale range | C_score | 0 to 2 | points | [S5, moderate]
- proportion of medical inpatients lacking capacity in one cross-sectional study | p_incap | about 40 | percent | [S4, moderate]

## 17. Computational realization
A `CapacityDetermination` attached to an agent and a decision, with time and assessor. RT05 (semantic validator) refuses a consent whose principal has no capacity determination valid at the time given; RT11 (monitor) raises a review obligation when the impeding condition is expected to resolve; RT09 (assurance kernel) routes the decision to a surrogate or best-interests pathway when capacity is FALSE. [authoring judgment]

## 18. Predicate roles
No predicate names Decision-making capacity. It enters P007 ActionAdmissible through Consent, which feeds the Authority conjunct, and P016 SafeAbstentionRequired when capacity is UNKNOWN for a consequence-bearing decision [S6, high]. [authoring judgment]

## 19. Executable check
`capacity(agent, decision, t)` refuses a determination with no named decision, refuses to carry a determination across decisions or past its review time, refuses to infer incapacity from a diagnosis alone, and returns UNKNOWN when any ability is unassessed (A12).

## 20. Falsifier
If independent assessors applying the four abilities to the same patient, decision and time agreed no better than chance, the class as defined would not be identifying a reproducible disposition.

## 21. Competency questions
- Does this patient have capacity for this decision now, and which ability fails if not?
- Is the cause reversible, and can the decision wait?
- Was capacity assessed when the recorded consent was given?

## 22. Axiom bindings
- A02 State-time binding: capacity is indexed to a time and lapses when the state changes.
- A12 Uncertainty explicitness: unassessed capacity is not collapsed into present or absent.
- A25 Authority before mutation: capacity is required for the principal's consent to count as authority.

## 23. Source register
- S1: Appelbaum PS, 2007, Assessment of patients' competence to consent to treatment, New England Journal of Medicine 357(18):1834 to 1840.
- S2: Mental Capacity Act 2005 (England and Wales), sections 1 to 3 (principles, presumption of capacity, functional test).
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, chapter 3 Shock, classes of haemorrhage table (page to confirm).
- S4: Raymont V et al., 2004, Prevalence of mental incapacity in medical inpatients and associated risk factors: cross-sectional study, Lancet 364(9443):1421 to 1427.
- S5: Grisso T and Appelbaum PS, 1998, Assessing Competence to Consent to Treatment: A Guide for Physicians and Other Health Professionals, Oxford University Press (MacCAT-T scoring, page to confirm).
- S6: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P016.

## 24. Known gaps and limitations
The four-ability model (Appelbaum) and the statutory test (understand, retain, weigh, communicate) differ slightly; the definition follows Appelbaum and omits "retain". No relation links capacity to its bearer agent directly; the bearer is held as an attribute. No relation expresses "decision passes to surrogate when capacity is lost"; wished relation: "substituted by". Wanted link: BCSOR:115 BCSO:0448 Advance directive, Tier 2 (gates: loss of capacity activates a directive made while capable).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only.
