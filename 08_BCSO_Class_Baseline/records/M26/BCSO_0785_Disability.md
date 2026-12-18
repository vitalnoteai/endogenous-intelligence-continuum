---
id: BCSO:0785
label: Disability
module: M26
parent: BCSO:0026
constraints: A07, A37, A45, A53, A54
predicates: none
links:
  - BCSOR:001 BCSO:0775 | has part: impairments are one component of disability
  - BCSOR:001 BCSO:0774 | has part: activity limitations are one component of disability
  - BCSOR:001 BCSO:0776 | has part: participation restrictions are one component of disability
  - BCSOR:027 BCSO:0783 | moderated by: contextual factors change how much disability a given health condition produces
  - BCSOR:117 BCSO:0172 | quality of: disability inheres in the agent in its context, not in a component
  - BCSOR:037 BCSO:0126 | disability has a severity, for example a WHODAS 2.0 summary score
  - BCSOR:094 BCSO:0276 | the claim holds at the scale of the whole agent in its environment
---
# BCSO:0785 Disability

## 1. Identity
ID BCSO:0785, label Disability, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0026 Functional loss. Tier 2.
Definition (RC-3.0 additions): "The outcome of an interaction between a health condition and contextual factors, comprising impairments, activity limitations and participation restrictions."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A composite quality of an agent in its context. The ICF uses disability as an umbrella term for impairments, activity limitations and participation restrictions, arising from the interaction between a person's health condition and contextual factors [S1, high]; the UN CRPD states that disability results from the interaction between persons with impairments and attitudinal and environmental barriers [S2, high]. Parent Functional loss fits the loss aspect, but the definition makes disability relational (condition × context), which a quality of the agent alone does not capture; field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the health condition, the components present (impairments, limitations, restrictions) and the contextual factors involved. Example: after below-knee amputation, impaired lower-limb structure, difficulty walking long distances, and inability to return to a job requiring standing, in a setting with no modified duties.
- Impairment BCSO:0775, Activity limitation BCSO:0774, Participation restriction BCSO:0776: the parts. Test: disability is asserted of the whole configuration; any one part alone is that part.
- Functional loss BCSO:0026 (parent): reduction of a specified function. Test: disability requires the interaction with context; a functional loss of a component in a test environment is not yet disability.
- Clinical condition BCSO:0188: the health condition. Test: the same condition gives different disability in different contexts.
- Residual deficit BCSO:0161: a deficit persisting after recovery. Test: a residual deficit is one input; disability depends also on context.

## 4. Necessary conditions
- A health condition (disease, injury or disorder).
- At least one component present: impairment, activity limitation or participation restriction.
- A context in which it is assessed. Remove the context and only impairment can be asserted.

## 5. Required attributes
- `agent_ref`, `condition_ref`, `impairments[]`, `activity_limitations[]`, `participation_restrictions[]`, `contextual_factors[]`, `instrument` and `score` (for example WHODAS 2.0), `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0026 Functional loss (RC-3.0 parent).
- has part (BCSOR:001) BCSO:0775 Impairment: absent lower limb.
- has part (BCSOR:001) BCSO:0774 Activity limitation: difficulty walking.
- has part (BCSOR:001) BCSO:0776 Participation restriction: not back at work.
- moderated by (BCSOR:027) BCSO:0783 Contextual factor: prosthesis provision, step-free housing, employer flexibility.
- quality of (BCSOR:117) BCSO:0172 Agent: the person.
- has severity (BCSOR:037) BCSO:0126 Severity: WHODAS 2.0 score.
- valid at scale (BCSOR:094) BCSO:0276 Scale: agent in environment.
- Incoming: Barrier BCSO:0782 and Contextual factor BCSO:0783 contribute to it; Accommodation BCSO:0780 aims to reduce it.

## 7. Domain profile bindings
ICF profile: disability is described by the set of b, s, d and e codes with qualifiers, not by a single code [S1, high]. WHODAS 2.0 provides a summary disability score across six domains [S3, high].

## 8. Physiological exemplar
A young adult survives haemorrhagic shock from a crush injury of the leg with below-knee amputation. Impairment: loss of limb structure (s750). Activity limitation: walking (d450) before prosthesis fitting. Participation restriction: remunerative employment (d850) as a warehouse worker. The disability shrinks over months as a prosthesis, rehabilitation and modified duties arrive, while the impairment is permanent [S1, high]. [authoring judgment]

## 9. Failure and pathophysiology
Disability grows when barriers accumulate (loss of job, inaccessible housing, depression after trauma) and shrinks when facilitators are added. Reasoning failures: locating disability only in the body (the medical model) or only in society (a strict social model); the ICF biopsychosocial model holds both [S1, high]; and inferring the size of disability from the size of the impairment [S4, high]. [authoring judgment]

## 10. Observables and measurement
WHODAS 2.0, 36 items over six domains (cognition, mobility, self-care, getting along, life activities, participation) [S3, high]; ICF qualifiers across components [S1, high]; population surveys estimate disability prevalence [S4, high].

## 11. Temporal behaviour
Disability after acute injury is greatest early and changes over months as impairment stabilizes and context adapts; it can rise again later with ageing, loss of facilitators or secondary conditions. [authoring judgment]

## 12. Clinical reasoning use
Question: how does this condition, in this person's context, affect their life, and what part of that is modifiable? Ignoring the class closes the episode when the wound has healed while the person is jobless and housebound [S4, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Disability is reduced by rehabilitation, assistive products, and removing barriers in the environment, as well as by treating the health condition [Evidence: expert consensus] [S4, high]. Reasonable accommodation is a legal obligation under the CRPD (Article 2, Article 5) [Evidence: guideline] [S2, high].

## 14. Non-biological realization
A capability gap of an AI agent that arises from a component fault combined with an unaccommodating deployment context: a model with weak table parsing deployed where all inputs are scanned tables, versus the same model given an OCR tool. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Dis(a, t) = ⟨I(a, t), L(a, t, E_t), R(a, t, E_t)⟩, a tuple of impairment, activity limitation and participation restriction profiles, where L and R depend on the current environment E_t. Summary scores (for example WHODAS) are declared aggregations agg(Dis) with a stated rule (A54). The contextual contribution is Dis(a, t, E_t) − Dis(a, t, E_0) [S1, high] [S3, high].

## 16. Parameters and ranges
- global proportion of people living with disability, 2011 estimate | P_dis | about 15 | percent | [S4, high]
- WHODAS 2.0 full version item count | n_WHODAS | 36 | items | [S3, high]
- WHODAS 2.0 number of domains | n_WHODAS_dom | 6 | domains | [S3, high]

## 17. Computational realization
A `Disability` composite referencing impairment, activity limitation, participation restriction and contextual factor records. RT05 (semantic validator) refuses a disability record with no health condition or no context; RT04 (type and unit checker) checks summary score scales; RT11 (monitor) tracks disability trajectory in rehabilitation. [authoring judgment]

## 18. Predicate roles
No predicate names Disability. A persisting disability is assessed under ResidualDeficitAcceptable and BurdenAcceptable within P009 Recovered; normal headline physiology with persisting disability is a case for P010 ApparentRecovery [S5, high]. [authoring judgment]

## 19. Executable check
`validate_disability(d)` refuses a disability record with no health condition, refuses one with no component (no impairment, limitation or restriction), refuses one with no declared context, and refuses a summary score without a named instrument.

## 20. Falsifier
If disability measured by WHODAS or ICF profiles were fully predicted by impairment alone, with no contribution from contextual factors, the interaction this class encodes would be wrong.

## 21. Competency questions
- Which components of disability does this person have, and how severe?
- Which contextual factors contribute, and which are modifiable?
- How has the disability changed since the acute episode?

## 22. Axiom bindings
- A07 Compensation distinction: a supportive context can reduce disability while impairment persists.
- A37 Multi-scale consistency: component impairment is not equated with agent-level disability.
- A45 Reference contextuality: disability is assessed in a declared context.
- A53 Scale binding: the claim holds at the agent-in-environment scale.
- A54 Aggregation transparency: a summary disability score names its aggregation rule.

## 23. Source register
- S1: World Health Organization, 2001, International Classification of Functioning, Disability and Health (ICF), Geneva: WHO; introduction, model of functioning and disability (page to confirm).
- S2: United Nations, 2006, Convention on the Rights of Persons with Disabilities, preamble (e), Articles 1, 2 and 5.
- S3: Üstün TB et al. (eds), 2010, Measuring Health and Disability: Manual for WHO Disability Assessment Schedule (WHODAS 2.0), Geneva: WHO.
- S4: World Health Organization and World Bank, 2011, World Report on Disability, Geneva: WHO.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P009, P010.

## 24. Known gaps and limitations
Release finding: the parent BCSO:0026 Functional loss is a quality of the bearer; the definition makes disability an outcome of an interaction between condition and context. A relational parent (or "Outcome realization" BCSO:0233) would fit the definition's "outcome of" better. No relation links disability to the health condition it arises from; wished relation "arises from" (outcome to condition); BCSOR:025 contributes to would have to run from the condition record (Clinical condition BCSO:0188), which this record cannot add. The has part links follow the Tier 1 wanted links in Impairment, Activity limitation and Participation restriction (those records may add the inverse part of).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
