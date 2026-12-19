---
id: BCSO:0251
label: Causal variable
module: M16
parent: State variable
constraints: A02, A14, A34, A48, A53
predicates: none
links:
  - BCSOR:001 BCSO:0117 | part of: a causal variable is a node of a declared causal model and has no causal standing outside it
  - BCSOR:094 BCSO:0276 | a causal variable is defined at a declared scale (patient, unit, hospital, cohort)
  - BCSOR:079 BCSO:0242 | a quantitative causal variable carries a unit so that contrasts and thresholds are computable
---
# BCSO:0251 Causal variable

## 1. Identity
ID BCSO:0251, label Causal variable, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent State variable.
RC-3.0 definition: "A variable represented as a node or quantity in a declared causal model."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information-bearing entity: a variable as it is represented inside a model, not the physical quantity it denotes. The release parent State variable fits variables that characterize system state (blood volume, MAP, lactate). It fits less well for variables that characterize a decision, an assignment or a selection indicator (randomized arm, "arrived alive"), which are causal variables but not aspects of system state (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is any variable that appears as a node (or a structural quantity) in a declared causal model BCSO:0117: in a haemorrhage model, blood loss, transfusion ratio, oxygen delivery, lactate, injury severity and 24-hour death are all causal variables.
- State variable BCSO:0017 (parent): any variable characterizing state. Test: is there a declared causal model in which it is a node? If not, it is a state variable only.
- Exposure, outcome, confounder, mediator, collider and effect modifier (BCSO:0252 to BCSO:0257): roles a causal variable bears relative to a causal question (A48), not kinds of variable. Test: does the assertion name the question? The same variable (lactate) can be an outcome in one model and a mediator in another.
- Causal model BCSO:0117: the whole structure; a causal variable is one node of it.
- Observation record BCSO:0096 and measurement record BCSO:0097: a measured value is evidence about a causal variable, not the variable (A03).
- Counterfactual outcome BCSO:0260: the value a variable would take under an intervention, not the variable itself.

## 4. Necessary conditions
- A declared causal model that contains it. Without one, the variable has no parents, children or causal role.
- A declared value domain (binary, categorical, ordinal, continuous with unit). Without it, no contrast can be defined.
- A time index or interval (A02). Without it, temporal order, and so the direction of possible influence, is undefined.
- A declared scale or unit of analysis (A53). Without it, an individual-level and a cohort-level variable are silently conflated.

## 5. Required attributes
- `model_ref` (BCSO:0117), `name`, `value_domain`, `unit` (or declared unitless) and `quantity_kind` for quantitative variables, `time_index` (A02), `scale` (A53), `measured: true|false|partially`, `parents[]` and `children[]` in the model.

## 6. Connections
- is_a State variable BCSO:0017 (release parent).
- part of (BCSOR:001) BCSO:0117 Causal model: the variable is a node of the model and has causal standing only inside it.
- valid at scale (BCSOR:094) BCSO:0276 Scale: blood loss per patient and hospital transfusion policy are variables at different scales.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: oxygen delivery in mL/min, lactate in mmol/L.
- Incoming: the six role classes Exposure variable BCSO:0252, Outcome variable BCSO:0253, Confounder BCSO:0254, Mediator BCSO:0255, Collider BCSO:0256 and Effect modifier BCSO:0257 are roles this class bears, each attached by bears role (BCSOR:110) rather than by subsumption (RC-3.0 C031); Counterfactual state BCSO:0259 has it as a state variable.

## 7. Domain profile bindings
Not warranted: causal variable is a model-relative role-bearing construct, and no external clinical terminology codes variables by their membership in a causal model.

## 8. Physiological exemplar
A haemorrhage causal model for an adult trauma patient might contain: blood volume lost (percent of estimated 70 mL/kg blood volume), sympathetic tone, heart rate, systemic vascular resistance, cardiac output, oxygen delivery, serum lactate and death within 24 hours [S2, high]. Each is a causal variable because the model asserts directed influences among them, for example volume loss lowering venous return and cardiac output, and falling oxygen delivery raising lactate [S2, high]. Heart rate is a node whose relation to blood loss is non-monotone: it typically rises in early loss and can fall at the phase II sympathoinhibitory switch near 30 percent loss [S3, moderate].

## 9. Failure and pathophysiology
Reasoning about causal variables fails in three ways. A variable defined after the outcome (or at an undefined time) is entered as a cause, reversing direction. A coarse variable ("shock: yes or no") hides different versions of exposure, breaking the consistency assumption [S1, high]. A variable is assumed monotone when it is not: treating a falling heart rate as evidence of less volume loss is wrong after the phase II switch [S3, moderate] [authoring judgment].

## 10. Observables and measurement
A causal variable is observed through measurement records with procedure, unit and time (A42); some (sympathetic tone, true blood volume lost) are latent and estimated. Measurement error in a causal variable is itself a node in a fully specified model and can bias effect estimates [S1, high].

## 11. Temporal behaviour
Every causal variable carries a time index; in time-varying models the same quantity at different times is different nodes (lactate at 0 h and lactate at 6 h) [S1, high]. The ordering of time indices constrains which edges are admissible. [authoring judgment]

## 12. Clinical reasoning use
Question: which quantities does this causal claim actually range over, at what time and scale? Ignoring the class leads to claims such as "lactate causes death" with no model, no time index and no stated scale, which cannot be checked or acted on. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: causal variable is a structural modelling class, and interventions act on particular variables recorded under Exposure variable BCSO:0252 rather than on variable-hood.

## 14. Non-biological realization
A node in a structural causal model of a data-centre cooling loop (inlet temperature, fan speed, server load, outlet temperature) used to estimate the effect of a fan-control policy. Mapping kind: identity/reuse, because the causal-variable construct is domain-neutral and used unchanged; a TM ceiling applies to transported claims, not to the class. [authoring judgment]

## 15. Mathematical representation
In a structural causal model M = (U, V, F, P(U)), a causal variable is an element V_i ∈ V with value domain D_i, structural equation V_i := f_i(pa(V_i), U_i), and position in the induced directed graph G [S4, high]. In the potential-outcomes framing it is a random variable defined on units, with potential values indexed by interventions on other variables [S1, high].

## 16. Parameters and ranges
Not warranted: causal variable has no class-level numeric parameter; ranges belong to the specific variable and its domain profile.

## 17. Computational realization
A `CausalVariable` node: `{id, model_ref, name, value_domain, unit, quantity_kind, time_index, scale, measured, parents[], children[], role_assertions[]}`. RT03 resolves it to a domain-profile variable; RT05 validates that every causal edge, role assertion or effect estimate references variables that exist in the same declared model, are time indexed and have compatible units; RT06 versions the model so that adding or removing a node creates a new model version. Role assertions (exposure, confounder and so on) are stored as edges from the variable to a causal question, never as fixed types of the variable (A48). [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0251 in its source basis, and no UBSRL predicate takes a causal variable as a direct argument. Causal variables reach the runtime only indirectly, as components of Z_t that the state-level predicates read. [authoring judgment]

## 19. Executable check
`validate_causal_variable(v)` refuses a variable with no `model_ref`, no `value_domain`, no `time_index`, or a quantitative domain with no unit and no declared unitless status. It refuses a role assertion stored as an intrinsic type rather than relative to a causal question. It returns UNKNOWN, not "unmeasured", when measurement status is missing (A12).

## 20. Falsifier
If a causal model could be specified, estimated and audited using quantities that carry no time index, no value domain and no model membership without loss of checkability, the record's necessary conditions would be shown to be over-strict.

## 21. Competency questions
- Which variables are nodes of this causal model, at which time and scale?
- Is this variable measured, latent or partially observed?
- In which causal questions does this variable take which role?

## 22. Axiom bindings
- A02 State-time binding: a causal variable is time indexed; the same quantity at two times is two nodes.
- A14 Causal-claim burden: a causal variable exists only within a declared model that carries the assumptions.
- A34 Semantic determinacy: value domain, unit and cardinality must be declared for deterministic validation.
- A48 Causal role contextuality: roles attach to the variable relative to a question, not as intrinsic types.
- A53 Scale binding: the scale at which the variable is defined must be declared when projection could change meaning.

## 23. Source register
- S1: Hernán MA and Robins JM, 2020, Causal Inference: What If, Boca Raton: Chapman and Hall/CRC (citation form recommended by the authors; book available online), chapters 1 to 3 and 9; page not verified. Verified 2026-12-18.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, circulatory shock and cardiac output chapters; chapter/page not verified. Verified 2026-12-18.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2), H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305. Verified 2026-12-18.
- S4: Pearl J, 2009, Causality: Models, Reasoning, and Inference, 2nd edition, Cambridge University Press, chapter 1 (starts p. 1). Verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C031 moved the six M16 role classes (BCSO:0252 to BCSO:0257) from subclasses of this class to subclasses of Role BCSO:0173, which this class bears relative to a declared causal question. That retires the conflict with A48, which forbids asserting a role as a timeless intrinsic type; collider status is path-relative and effect modification is estimand-relative, so neither could be a subclass of a variable type. Release finding: the parent State variable does not cleanly cover decision, assignment or selection-indicator variables. A relation such as "node of" or "conditions on" would be clearer than BCSOR:001 part of for model membership.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
