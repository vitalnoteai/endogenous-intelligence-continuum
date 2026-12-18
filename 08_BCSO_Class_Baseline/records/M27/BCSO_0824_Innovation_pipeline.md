---
id: BCSO:0824
label: Innovation pipeline
module: M27
parent: Process aggregate
constraints: A25, A36, A57, A59
predicates: none
links:
  - BCSOR:001 BCSO:0817 | has part: the nonclinical and clinical studies that generate evidence at each stage
  - BCSOR:109 BCSO:0229 | has phase: discovery, development, staged evaluation, regulatory or governance review, adoption
  - BCSOR:115 BCSO:0183 | gated by: regulatory or governance gates that must pass before an invention advances
  - BCSOR:059 BCSO:0179 | governed by: the regulations and institutional policies that define the stages and gates
  - BCSOR:015 BCSO:0046 | consumes: capital, time, participants and expertise
  - BCSOR:044 BCSO:0834 | precedes: adoption is followed by post-deployment surveillance
---
# BCSO:0824 Innovation pipeline

## 1. Identity
ID BCSO:0824, label Innovation pipeline, module M27 Knowledge Generation & Learning Systems, release parent Process aggregate (RC-3.0 draft, Tier 2).
Definition: "A process aggregate carrying an invention through staged development, evaluation, regulatory or governance gates, and adoption."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process aggregate: many processes (studies, reviews, manufacturing, decisions) ordered into stages separated by gates. It has an invention as participant and ends in adoption or termination. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a drug's path from discovery through preclinical work, phase 1 to 3 trials, regulatory review and marketing; a medical device's path to clearance; an AI model's path from prototype through validation, a release gate and deployment.
- Study BCSO:0817: one part; the pipeline orders many.
- Invention (BCSO:0825, Tier 2): the thing carried; it participates in the pipeline.
- Learning cycle (BCSO:0828, Tier 2): a closed loop over practice; a pipeline is a directed, staged path from invention to adoption, though post-market evidence can feed a new cycle.
- Care episode BCSO:0185: a process aggregate of care for one patient; not inquiry.
- Stage-gate decision (BCSO:0851, Tier 3): one gate's decision record.

## 4. Necessary conditions
- An invention carried through the process.
- Ordered stages, each with evidence generation or development work.
- Gates between stages where a declared authority decides to advance, hold or stop. Without gates it is a project, not a pipeline in this sense; without an invention it is a programme of studies.

## 5. Required attributes
- `pipeline_id`, `invention_ref`, `stages[]` (name, entry and exit criteria), `gates[]` (authority, criteria, decision, date), `current_stage`, `evidence_refs[]` per stage, `regulatory_pathway`, `resources_committed`, `status` (active, held, terminated, adopted), `post_adoption_surveillance_ref`.

## 6. Connections
- is_a Process aggregate (release parent, upper level).
- has part (BCSOR:001) BCSO:0817 Study.
- has phase (BCSOR:109) BCSO:0229 Phase: the stages.
- gated by (BCSOR:115) BCSO:0183 Permission gate: regulatory or governance gates.
- governed by (BCSOR:059) BCSO:0179 Policy: regulation and institutional policy.
- consumes (BCSOR:015) BCSO:0046 Resource: capital, time, participants.
- precedes (BCSOR:044) BCSO:0834 Post-deployment surveillance.
- Incoming: BCSO:0825 Invention participates in it.

## 7. Domain profile bindings
In a US drug profile, the clinical stages bind to the investigational new drug regulations (21 CFR Part 312), which define phases 1 to 3 of clinical investigation [S4, high]. Other jurisdictions and device or software pathways need their own profile. [authoring judgment]

## 8. Physiological exemplar
Drotrecogin alfa (activated) passed phase 3 (PROWESS) and was licensed for severe sepsis; it was withdrawn in 2011 after a further trial in septic shock showed no benefit [S5, high]. The pipeline did not end at licensing: post-adoption evidence reversed adoption. Across drug development, the estimated probability that a drug entering phase 1 reaches approval was about 14 percent in one large analysis [S1, moderate], and the capitalized cost per approved new drug was estimated at about 2.6 billion US dollars (2013 dollars) [S2, moderate].

## 9. Failure and pathophysiology
Pipelines fail by attrition (most candidates stop, often for lack of efficacy or for toxicity), by gates passed on surrogate endpoints that do not predict outcomes, by gates set too loose or too tight, and by adoption without post-market surveillance, so that a reversal like drotrecogin alfa comes late [S1, moderate] [S5, high]. Stage-gate methods were introduced to make advancement decisions explicit and criteria-based [S3, high]. [authoring judgment] on gate calibration.

## 10. Observables and measurement
Stage transition probabilities, time per stage, cost per stage and per success, number of candidates at each gate, and post-adoption reversal rate [S1, moderate] [S2, moderate]. [authoring judgment] on reversal rate.

## 11. Temporal behaviour
Years to decades for drugs; months for software. Directed through stages, but with recycling (a hold sends work back) and reversal after adoption [S5, high]. [authoring judgment]

## 12. Clinical reasoning use
Question: how far through evaluation has this drug, device or model come, and what evidence did each gate rest on? The error from ignoring the class is treating a licensed or deployed product as settled, when the last gate may have rested on one trial or a surrogate. [authoring judgment]

## 13. Intervention and pharmacological evidence
Drotrecogin alfa was licensed after one phase 3 RCT and withdrawn after a second showed no benefit [Evidence: RCT] [S5, high]. The probability of approval from phase 1 varies widely by therapeutic area [Evidence: observational] [S1, moderate].

## 14. Non-biological realization
A research-to-deployment pipeline for AI-generated inventions or models: prototype, offline evaluation, safety review, staged rollout gated by release criteria, production monitoring. Mapping kind: structural; TM1. [authoring judgment]

## 15. Mathematical representation
A staged process: stages s_1..s_m, gates g_k between s_k and s_{k+1} with decision d_k ∈ {advance, hold, recycle, terminate} = rule_k(E_k, criteria_k). Probability of reaching adoption P = ∏ p_k (transition probabilities); expected cost = Σ c_k ∏_{j<k} p_j. [authoring judgment]

## 16. Parameters and ranges
- probability of approval for a drug entering phase 1, all therapeutic areas | p_approval_all | about 0.14 | proportion | [S1, moderate]
- capitalized research and development cost per approved new drug | C_RD_drug | about 2.6 | billion US dollars (2013) | [S2, moderate]
- number of gates in a pipeline | n_gates | profile-defined | count | [authoring judgment]

## 17. Computational realization
A `Pipeline` record in RT06 (event-sourced state store) with stage and gate events. RT09 (assurance kernel) enforces that an invention cannot be marked at stage k+1 without a recorded gate decision by the declared authority; RT05 (semantic validator) checks gate criteria references; RT11 (monitor) watches post-adoption surveillance and can reopen a gate. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0824 in its source basis; its gates are evaluated through P006 EvidenceSufficient and P007 ActionAdmissible on the gate decisions, not on the pipeline itself.

## 19. Executable check
`validate_pipeline(p)` requires invention, ordered stages, gates with authority and criteria, and current stage. It refuses advancement past a gate with no decision record, refuses a gate decision by an agent lacking the declared authority, and refuses status "adopted" with no post-adoption surveillance plan.

## 20. Falsifier
If inventions carried through explicit gated pipelines showed no lower rate of post-adoption reversal or harm than inventions adopted without staged gates, the gating this class requires would not be doing work.

## 21. Competency questions
- At which stage is this invention, and what evidence passed each gate?
- Who authorized each advancement?
- Is post-adoption surveillance in place, and has it reopened any gate?

## 22. Axiom bindings
- A25 Authority before mutation: advancing an invention is gated by the declared authority.
- A36 Reversibility awareness: gates before irreversible or wide exposure demand more evidence.
- A57 Hazard primacy: hazards are identified before deployment claims are accepted.
- A59 Maturity-gated use: permitted use rises with maturity and evidence, stage by stage.

## 23. Source register
- S1: Wong CH, Siah KW and Lo AW, 2019, Estimation of clinical trial success rates and related parameters, Biostatistics 20(2):273 to 286.
- S2: DiMasi JA, Grabowski HG and Hansen RW, 2016, Innovation in the pharmaceutical industry: new estimates of R&D costs, Journal of Health Economics 47:20 to 33.
- S3: Cooper RG, 1990, Stage-gate systems: a new tool for managing new products, Business Horizons 33(3):44 to 54.
- S4: US Code of Federal Regulations, Title 21, Part 312, Investigational New Drug Application; section 312.21 phases of an investigation.
- S5: Ranieri VM et al., 2012, Drotrecogin alfa (activated) in adults with septic shock, New England Journal of Medicine 366(22):2055 to 2064.

## 24. Known gaps and limitations
Release finding: the definition ends at "adoption", but the exemplar shows that post-adoption evidence can reverse adoption; post-deployment surveillance BCSO:0834 is linked as following, not as a part. No relation carries an invention through a process from the pipeline side; the link is written on BCSO:0825 as participates in (wanted relation: "carries" / "carried by"). Stage-gate decision BCSO:0851 and Readiness level BCSO:0849 are Tier 3 (wanted links: BCSOR:001 has part BCSO:0851; BCSOR:117-like grade via BCSO:0849, Tier 3). BCSOR:115 gated by is used with Permission gate BCSO:0183 as the gate type. The 14 percent figure is from the Wong analysis's phase 1 to approval estimate as I recall it; grade moderate until checked.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
