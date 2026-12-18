---
id: BCSO:0449
label: Change control plan
module: M11
parent: Plan specification
constraints: A29, A33, A35, A57, A59
predicates: none
links:
  - BCSOR:115 BCSO:0831 | gates: only modifications described in the plan, validated by its protocol, may be deployed without a new authorization
  - BCSOR:103 BCSO:0376 | is about: the learning system (typically a machine-learning prediction or classification model) it governs
  - BCSOR:118 BCSO:0814 | has member: the validation procedures and acceptance criteria of the modification protocol
  - BCSOR:118 BCSO:0834 | has member: the post-deployment monitoring that detects performance loss after a modification
  - BCSOR:053 BCSO:0174 | authorized by: the plan is reviewed and authorized by a regulator or governance authority before use
  - BCSOR:066 BCSO:0213 | has boundary condition: modifications outside the described envelope require a new submission or review
---
# BCSO:0449 Change control plan

## 1. Identity
ID BCSO:0449, label Change control plan, module M11 Governance & Workflow, RC-3.0 parent Plan specification. Tier 2.
Definition (RC-3.0 additions): "A plan specification prespecifying which modifications to a learning system are permitted, how they are validated, and how they are deployed and monitored (FDA PCCP)."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A plan specification (directive information content entity). Parent Plan specification fits. [authoring judgment]

## 3. Scope and distinctions
Instances: an FDA predetermined change control plan for an AI-enabled device software function, with a description of modifications, a modification protocol and an impact assessment [S1, high]; an internal governance plan for retraining a sepsis prediction model.
- Model updating BCSO:0831: the process; the plan governs which updates are allowed.
- Policy BCSO:0179: general rules; the plan is system-specific and prespecified.
- Monitoring plan BCSO:0406: monitors an intervention's response; the change control plan includes monitoring but also scope and validation of modifications.
- Rollback BCSO:0298: a recovery action the plan should specify if a modification fails.

## 4. Necessary conditions
- A named learning system.
- Prespecified permitted modifications.
- A validation method with acceptance criteria.
- Deployment and monitoring procedures. Without prespecification it is post hoc change review.

## 5. Required attributes
- `system_ref`, `version`, `permitted_modifications[]`, `data_management`, `retraining_procedure`, `validation_protocol` (metrics, acceptance criteria, test data), `update_procedure`, `monitoring_plan`, `rollback_procedure`, `impact_assessment`, `authority_ref`, `authorization_date`.

## 6. Connections
- is_a Plan specification (RC-3.0 parent).
- gates (BCSOR:115) BCSO:0831 Model updating.
- is about (BCSOR:103) BCSO:0376 Prediction model.
- has member (BCSOR:118) BCSO:0814 Model validation and BCSO:0834 Post-deployment surveillance.
- authorized by (BCSOR:053) BCSO:0174 Authority.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.

## 7. Domain profile bindings
US regulatory profile: section 515C of the Federal Food, Drug, and Cosmetic Act, added by the Food and Drug Omnibus Reform Act of 2022, and FDA's final guidance on predetermined change control plans for AI-enabled device software functions [S1, high] [S2, high].

## 8. Physiological exemplar
Not a physiological class. Clinical example: a deployed model that predicts deterioration (including haemorrhage after surgery) loses calibration as the case mix changes; its plan allows periodic retraining on new site data, requires validation against prespecified discrimination and calibration criteria on held-out data, staged deployment, and monitoring with rollback if performance falls [S1, high]. [authoring judgment]

## 9. Failure and pathophysiology
Failures: modifications outside the envelope deployed as if covered; validation on data not representative of the target population; monitoring without action thresholds; silent drift between authorized and deployed versions. [authoring judgment]

## 10. Observables and measurement
Version history, validation reports against acceptance criteria, monitored performance metrics after each modification, deviations from plan. [authoring judgment]

## 11. Temporal behaviour
Authorized once, then applied at each modification over the product lifecycle; revised by a new authorization. [authoring judgment]

## 12. Clinical reasoning use
Question: was this version of the model allowed, validated and monitored? Ignoring the class lets a model change underneath clinicians with no record of whether its performance claims still hold. [authoring judgment]

## 13. Intervention and pharmacological evidence
FDA recommends that a PCCP contain a description of modifications, a modification protocol (data management, retraining, performance evaluation, update procedures) and an impact assessment [Evidence: guideline] [S1, high]. FDA, Health Canada and the UK MHRA published shared guiding principles for PCCPs in machine-learning devices [Evidence: expert consensus] [S3, moderate].

## 14. Non-biological realization
A governed self-improvement envelope for an AI agent: which self-modifications (weights, prompts, tools) are allowed, the evaluation suite each must pass, staged rollout and rollback. Mapping kind: identity (the plan is already a software artefact); TM0. [authoring judgment]

## 15. Mathematical representation
Plan P = (M_allowed, V, D, Mon, Rb). Modification m is deployable ⇔ m ∈ M_allowed ∧ V(m) passes all acceptance criteria c_k(m) ≥ θ_k on prespecified data ∧ D followed; after deployment, Mon emits alarm when metric drops below θ_mon, triggering Rb.

## 16. Parameters and ranges
Not warranted: acceptance thresholds are product-specific and set in each plan; no general numeric range exists.

## 17. Computational realization
A versioned `ChangeControlPlan` held in RT06; RT09 (assurance kernel) blocks deployment of a model version that is not a permitted, validated modification; RT11 (monitor) runs post-deployment monitoring and triggers rollback; RT12 replays which plan version authorized each model version; RT03 resolves the regulatory profile. [authoring judgment]

## 18. Predicate roles
No predicate names this class. It supplies the profile contract for P006 EvidenceSufficient (validation evidence for a modification) and P014 VersionClosed (model and plan versions resolvable); P007 ActionAdmissible is FALSE for deployment outside the plan. [authoring judgment]

## 19. Executable check
`deploy_allowed(model_version, plan)` refuses a modification not in the plan, refuses deployment without a passing validation report against the prespecified criteria, and refuses a plan without monitoring or rollback procedures.

## 20. Falsifier
If modifications deployed under a plan showed post-deployment failure rates no lower than unplanned modifications, the plan would not be controlling the risk it claims to.

## 21. Competency questions
- Is this model version a permitted modification, and did it pass the prespecified validation?
- What monitoring and rollback apply after deployment?

## 22. Axiom bindings
- A29 Target-domain validation: each modification is validated before reliance.
- A33 No hidden semantic mutation: the model does not change without the governed process.
- A35 Version provenance: model and plan versions are identifiable.
- A57 Hazard primacy: impact assessment and rollback precede optimization claims.
- A59 Maturity-gated use: permitted consequence is bounded by validation status.

## 23. Source register
- S1: US Food and Drug Administration, 2024, Marketing Submission Recommendations for a Predetermined Change Control Plan for Artificial Intelligence-Enabled Device Software Functions, final guidance, December 2024.
- S2: United States Congress, Food and Drug Omnibus Reform Act of 2022, section 3308, adding section 515C to the Federal Food, Drug, and Cosmetic Act.
- S3: US FDA, Health Canada and UK MHRA, 2023, Predetermined Change Control Plans for Machine Learning-Enabled Medical Devices: Guiding Principles.

## 24. Known gaps and limitations
The definition names an FDA instrument; non-regulated learning systems need the same structure, so the label should be read generically. Wanted link: BCSOR:118 to a rollback procedure; Rollback BCSO:0298 is an action, not a plan part, so it is named in field 3 only.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
