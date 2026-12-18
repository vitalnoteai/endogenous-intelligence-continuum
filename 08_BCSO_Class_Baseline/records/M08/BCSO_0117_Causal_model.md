---
id: BCSO:0117
label: Causal model
module: M08
parent: Information content entity
constraints: A14, A15, A31, A39, A48, A50
predicates: none
links:
  - BCSOR:007 BCSO:0251 | has state variable: the causal variables the model relates
  - BCSOR:001 BCSO:0114 | has part: the mechanism hypotheses stated within the model
  - BCSOR:086 BCSO:0263 | depends on assumption: identification assumptions the model makes explicit
  - BCSOR:066 BCSO:0213 | has boundary condition: the conditions outside which the model is not claimed to hold
  - BCSOR:087 BCSO:0209 | transported to: the domain profile to which the model is proposed to apply
  - BCSOR:094 BCSO:0276 | valid at scale: the organizational scale of the variables
---
# BCSO:0117 Causal model

## 1. Identity
ID BCSO:0117, label Causal model, module M08 Diagnostic Reasoning, RC-3.0 parent Information content entity.
RC-3.0 definition: "A representation that makes explicit causal assumptions, variables, relations, interventions, and relevant boundary conditions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a representation (a graph, a set of structural equations, a compartment model) of causal structure. It is not the mechanism it represents. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is an explicit, inspectable representation with named variables, directed causal relations, the interventions it can evaluate, its assumptions and its validity limits: a directed acyclic graph of haemorrhage, haemoglobin, lactate and transfusion; a lumped compartment model of blood volume, cardiac output and baroreflex gain.
- Mechanism BCSO:0116: the causal organization in the world. The model represents it, possibly wrongly.
- Mechanism hypothesis BCSO:0114: a single proposition about a mechanism, often stated inside a causal model.
- A prediction model (for example, a risk score) is not a causal model unless it declares causal relations and interventions; a regression of mortality on lactate predicts but does not say what changing lactate would do (A15).
- Causal effect estimate BCSO:0262: a number produced by applying a causal model and estimator to data.

## 4. Necessary conditions
- Named variables.
- Explicit directed causal relations among them. Remove them and the representation is associational.
- Declared assumptions (for example, no unmeasured confounding of a named pair) (A14).
- Declared interventions the model can evaluate, and boundary conditions (A31).

## 5. Required attributes
- `variables[]` with units and causal roles relative to a stated question (A48), `edges[]` or structural equations, `assumptions[]`, `interventions[]`, `boundary_conditions[]`, `scale` (A53), `version`, `known_inadequacies[]` (A39), `transport_targets[]` with transport assumptions (A50).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has state variable (BCSOR:007) BCSO:0251 Causal variable: the model's variables.
- has part (BCSOR:001) BCSO:0114 Mechanism hypothesis: hypotheses stated in the model.
- depends on assumption (BCSOR:086) BCSO:0263 Identification assumption: exchangeability, positivity, consistency or their structural analogues.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.
- transported to (BCSOR:087) BCSO:0209 Domain profile: for example, from an adult trauma profile to a paediatric one, only with declared transport assumptions (A50).
- valid at scale (BCSOR:094) BCSO:0276 Scale.
- Incoming: existing M05 and M06 records refer to it as the place causal claims are anchored.

## 7. Domain profile bindings
Not warranted: causal models are representation artifacts with no clinical terminology code; their variables are coded, the model itself is not.

## 8. Physiological exemplar
A causal model for haemorrhage in the emergency department: bleeding reduces blood volume, which reduces venous return and cardiac output; reduced pressure activates the baroreflex (tachycardia, vasoconstriction); reduced oxygen delivery raises lactate; transfusion increases volume and oxygen-carrying capacity [S1, high]. The model must say that haemoglobin concentration is a poor early proxy for volume loss, because whole blood is lost and concentration changes only after haemodilution from refill or crystalloid [S2, high].

## 9. Failure and pathophysiology
Causal models fail by omitted variables (a confounder or a second bleeding site), by wrong direction, by assumptions that do not hold, and by use outside their boundary conditions. A standard error in observational data is conditioning on a collider or a mediator and reading the adjusted association as the causal effect [S3, high]. Using a model fitted in young adults on elderly or beta-blocked patients without a transport argument is another (A50). [authoring judgment]

## 10. Observables and measurement
A causal model is not measured directly. Its fit is checked against interventional or observational data: implied conditional independences, predicted responses to transfusion or decompression, and calibration of predicted versus observed trajectories [S3, high].

## 11. Temporal behaviour
Causal models carry time explicitly where it matters: the baroreflex acts in seconds, haemodilution and refill over hours, and lactate lags perfusion [S2, high]. A model is versioned; its assumptions are re-examined when new evidence contradicts a prediction. [authoring judgment]

## 12. Clinical reasoning use
Question: what would happen to this patient if we did this, and what has to be true for that answer to hold? The error from ignoring the class is acting on association: "lactate is high, so lower lactate", when lactate is a marker of the underlying oxygen-delivery deficit, not a target in itself [S4, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: the causal model is a representation that supports intervention choice; evidence for specific interventions belongs to the mechanism hypotheses and interventions it represents.

## 14. Non-biological realization
A service dependency graph used for causal fault analysis in a distributed system, with declared interventions (restart a service, shift traffic) and assumptions (no hidden shared dependency). Mapping kind: structural, with a causal/mechanistic aim; TM0. [authoring judgment]

## 15. Mathematical representation
A structural causal model M = ⟨U, V, F, P(U)⟩: exogenous variables U, endogenous variables V, structural functions F with V_j := f_j(pa(V_j), U_j), and a distribution over U; its graph G is the directed graph of the parent sets [S5, high]. Interventions are do(V_j = v), replacing f_j. Identification of P(Y | do(X)) from observational data requires assumptions such as exchangeability, positivity and consistency [S3, high].

## 16. Parameters and ranges
Not warranted: a causal model's parameters are specific to each model instance; the class itself has no characteristic numerical ranges.

## 17. Computational realization
A versioned `CausalModel` object (graph plus structural equations or conditional distributions, assumption list, intervention set, boundary conditions) held by RT03 (ontology and profile resolver). RT05 (semantic validator) refuses causal claims that do not cite a model; RT03 also resolves its transport assumptions when it is applied in another profile. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0117 in its source basis; P018 uses mechanism hypotheses, which a causal model contains.

## 19. Executable check
`validate_causal_model(M)` requires variables with units, directed relations, an assumption list, at least one evaluable intervention and boundary conditions. It refuses a model with no declared assumptions (A14), refuses causal roles asserted without a stated causal question (A48), and refuses application in another domain profile without declared transport assumptions (A50).

## 20. Falsifier
If a declared causal model's predicted response to an intervention inside its boundary conditions (for example, the rise in pressure after a stated volume of blood in a compensated haemorrhage model) were consistently contradicted by observation, the model would be wrong as declared.

## 21. Competency questions
- Which variables, relations and assumptions does this causal claim rest on?
- What does the model predict for each available intervention?
- Where does the model stop being valid, and has it been transported?

## 22. Axiom bindings
- A14 Causal-claim burden: the model is where causal assumptions are made explicit.
- A15 Association non-equivalence: a model must declare causal structure, not infer it from association alone.
- A31 Boundary-condition obligation: the model declares its validity limits.
- A39 Model-error allowance: known inadequacies are recorded.
- A48 Causal role contextuality: confounder and mediator roles are relative to the model's question.
- A50 Transportability burden: transport to another profile declares its assumptions.

## 23. Source register
- S1: Hall JE and Hall ME, 2021 (published June 2020), Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, chapter 24 (Circulatory Shock and Its Treatment) (pages not verified); verified 2026-12-18.
- S2: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, shock chapter (chapter numbers and pages not verified); verified 2026-12-18.
- S3: Hernán MA and Robins JM, 2020, Causal Inference: What If, Chapman and Hall/CRC, Boca Raton (authors' recommended citation; chapter/page not verified); verified 2026-12-18.
- S4: Vincent JL, Quintairos e Silva A, Couto L and Taccone FS, 2016, The value of blood lactate kinetics in critically ill patients: a systematic review, Critical Care 20:257.
- S5: Pearl J, 2009, Causality: Models, Reasoning, and Inference, 2nd edition, Cambridge University Press, ISBN 978-0-521-89560-6 (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
The release relation set has "has state variable" (BCSOR:007) for model variables but no relation for "represents" between a causal model and the Mechanism BCSO:0116 it describes. Causal model is placed in M08 while its variables and estimands live in M16; the boundary is a profile convention.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
