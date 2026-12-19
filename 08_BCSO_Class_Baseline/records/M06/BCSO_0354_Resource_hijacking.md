---
id: BCSO:0354
label: Resource hijacking
module: M06
parent: BCSO:0081
constraints: A06, A38, A55, A58
predicates: none
links:
  - BCSOR:026 BCSO:0321 | hijacking is mediated by subverting the system's resource allocation, for example by inducing new vessel growth toward a tumour
  - BCSOR:015 BCSO:0046 | consumes the redirected resource (blood flow, glucose, amino acids, iron)
  - BCSOR:023 BCSO:0047 | depletes the shared resource pool on which other functions draw
  - BCSOR:025 BCSO:0057 | contributes to resource deficits in the functions that lose supply
  - BCSOR:025 BCSO:0345 | the redirected supply contributes to sustaining autonomous proliferation
  - BCSOR:126 BCSO:0524 | counteracted by: a mechanism of action that blocks the inducing signal, such as VEGF neutralization by bevacizumab
---
# BCSO:0354 Resource hijacking

## 1. Identity
ID BCSO:0354, label Resource hijacking, module M06 Dysfunction & Pathology, release parent BCSO:0081 Pathological process, tier 2.
Release definition (RC-3.0 draft): "Process by which a component or invader induces the system to redirect resource supply to itself at the expense of other functions."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process with an inducing step (the hijacker signals) and an allocation step (the system redirects supply). Parent Pathological process fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the hijacker (component or invader), the inducing signal, the resource redirected, the beneficiary, and the functions that lose supply. Tumour angiogenesis, tumour-driven cachexia and parasitic nutrient capture are instances.
- Resource allocation BCSO:0321: the system's own distribution by declared criteria. Test: who sets the criterion? In shock, vasoconstriction redistributing flow to heart and brain is the system's own allocation, not hijacking.
- Consumption BCSO:0055: use of a resource by a process. Test: hijacking needs the system to be induced to redirect supply, not just a consumer taking what it is given.
- Autonomous proliferation BCSO:0345: often the beneficiary, but proliferation alone does not redirect supply.
- Invasive replicator BCSO:0761: a foreign agent that may hijack; hijacking is the process, the replicator the agent.

## 4. Necessary conditions
- A hijacker (system component or invader) that induces redirection, by signal or mechanism.
- Redirected resource supply toward the hijacker.
- A loss to other functions (the "at the expense of" clause).

## 5. Required attributes
- `hijacker_ref`, `inducing_mechanism`, `resource_ref`, `redirected_amount` or proxy with unit, `losing_functions[]`, `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0081 Pathological process (release parent).
- mediated by (BCSOR:026) BCSO:0321 Resource allocation: subverted.
- consumes (BCSOR:015) BCSO:0046 Resource.
- depletes (BCSOR:023) BCSO:0047 Resource pool.
- contributes to (BCSOR:025) BCSO:0057 Resource deficit.
- contributes to (BCSOR:025) BCSO:0345 Autonomous proliferation.
- counteracted by (BCSOR:126) BCSO:0524 Mechanism of action: anti-VEGF.

## 7. Domain profile bindings
Not warranted: resource hijacking is a domain-neutral process; specific realizations (cancer cachexia, parasitic infection) have codes that belong in oncology and infection profiles.

## 8. Physiological exemplar
Tumours beyond a few millimetres need new vessels; they secrete angiogenic factors such as VEGF that induce host vessel growth toward them [S1, high] [S4, high]. Many tumour cells take up glucose avidly and ferment it to lactate even with oxygen present (aerobic glycolysis), favouring biosynthesis [S2, high]. Cancer cachexia is ongoing loss of skeletal muscle mass, with or without fat loss, not fully reversed by nutrition; diagnostic criteria include weight loss above 5 percent over 6 months [S3, high].

## 9. Failure and pathophysiology
The hijacker exploits the system's own allocation controls (angiogenic signalling, inflammatory cytokines driving muscle catabolism) so the system works against itself [S3, high] [S4, high]. The reasoning failure is to treat the losing function's deficit (weight loss, anaemia) by replenishment alone while the hijacking continues; feeding does not reverse cachexia [S3, high].

## 10. Observables and measurement
Weight and muscle mass change (percent over a stated interval), body composition imaging [S3, high]; tumour perfusion on imaging; FDG-PET uptake as a proxy for glucose capture [S2, moderate].

## 11. Temporal behaviour
Persists while the hijacker is present; cachexia progresses over months and may become refractory late in disease [S3, high].

## 12. Clinical reasoning use
Question: is this resource deficit due to low supply or to diversion by a hijacker? Diversion calls for treating the hijacker or blocking its signal; supply calls for replenishment. Ignoring it leads to escalating replenishment that feeds the hijacker or does nothing. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Adding bevacizumab (anti-VEGF antibody) to irinotecan-based chemotherapy prolonged survival in metastatic colorectal cancer [Evidence: RCT] [S5, high].
- Nutritional support alone does not reverse cancer cachexia; multimodal management is recommended [Evidence: expert consensus] [S3, high].

## 14. Non-biological realization
Cryptojacking or a process that games the scheduler (spawning threads, inflating priority) so the system allocates it compute at the expense of other services [authoring judgment]. Mapping kind: control (subversion of an allocation controller); TM0.

## 15. Mathematical representation
Total supply R split by allocation weights w_i(s) that depend on demand signals s_i: R_i = R · w_i(s). Hijacking: the hijacker h raises its signal s_h (or mimics another's) so w_h rises and Σ_{i≠h} R_i falls below the demand of some function i, producing deficit D_i = max(0, L_i − R_i). The cost to the system is Σ_{i≠h} D_i weighted by function priority [authoring judgment].

## 16. Parameters and ranges
- weight loss over 6 months meeting cachexia criterion | WL_cachexia | above 5 | percent of body weight | [S3, high]
- hijacker allocation weight | w_h | 0 to 1 | dimensionless | [authoring judgment]

## 17. Computational realization
A `ResourceHijacking` process record linking a resource deficit to a diverting beneficiary. RT07 (reasoning engine) adds diversion to the differential for any unexplained resource deficit; RT08 (planner) prefers acting on the hijacker or its signal over replenishment when diversion is supported; RT11 (monitor) tracks share of supply to the beneficiary where measurable. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Resource hijacking in its source basis; it bears on P005 ReserveAdequate by reducing the reserve accessible to other functions.

## 19. Executable check
`check_hijacking(h)` refuses a hijacking record with no inducing mechanism (that is consumption), refuses one with no losing function, and refuses to classify the system's own redistribution (shock vasoconstriction) as hijacking.

## 20. Falsifier
If removing or blocking the presumed hijacker did not restore supply to the losing functions, the deficit was not caused by diversion to it.

## 21. Competency questions
- Is this deficit caused by low supply or by diversion to a beneficiary?
- What signal does the hijacker use to redirect allocation?
- Will replenishment reach the losing function or the hijacker?

## 22. Axiom bindings
- A06 Reserve contextuality: reserve available to a function depends on what a hijacker diverts.
- A38 Goal plurality: the system's allocation objectives are being overridden by one component's.
- A55 Network reserve semantics: hijacking changes routing and accessibility of reserve in the supply network.
- A58 Adversarial distinction: an invader or rogue component that signals for supply is modelled as strategic, not as random demand.

## 23. Source register
- S1: Folkman J, 1971, Tumor angiogenesis: therapeutic implications, New England Journal of Medicine 285(21):1182 to 1186.
- S2: Vander Heiden MG, Cantley LC and Thompson CB, 2009, Understanding the Warburg effect: the metabolic requirements of cell proliferation, Science 324(5930):1029 to 1033.
- S3: Fearon K, Strasser F, Anker SD et al., 2011, Definition and classification of cancer cachexia: an international consensus, Lancet Oncology 12(5):489 to 495.
- S4: Hanahan D and Weinberg RA, 2011, Hallmarks of cancer: the next generation, Cell 144(5):646 to 674.
- S5: Hurwitz H, Fehrenbacher L, Novotny W et al., 2004, Bevacizumab plus irinotecan, fluorouracil, and leucovorin for metastatic colorectal cancer, New England Journal of Medicine 350(23):2335 to 2342.

## 24. Known gaps and limitations
Release finding: the definition requires that the system be "induced" to redirect, which excludes direct theft without signalling (a parasite feeding on host blood); profiles must decide whether that counts. Wanted relation: "has participant" or "performed by" for a non-agent participant, to link the hijacker (Invasive replicator BCSO:0761) to the process; BCSOR:054 performed by expects an agent. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
