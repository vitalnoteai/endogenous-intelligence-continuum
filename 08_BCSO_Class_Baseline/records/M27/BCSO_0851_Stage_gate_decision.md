---
id: BCSO:0851
label: Stage-gate decision
module: M27
parent: BCSO:0184
constraints: A25, A26, A36, A57, A59
predicates: none
links:
  - BCSOR:001 BCSO:0824 | part of: each gate's decision record is a part of the innovation pipeline it advances or stops
  - BCSOR:103 BCSO:0825 | is about: the invention whose advancement is decided
  - BCSOR:101 BCSO:0849 | derived from: the readiness level reached, among the accumulated evidence
  - BCSOR:101 BCSO:0101 | derived from: the evidence set assembled for the gate (study results, safety, cost, market or need)
  - BCSOR:118 BCSO:0130 | has member: the prespecified go and kill criteria as decision thresholds
  - BCSOR:053 BCSO:0174 | authorized by: the gatekeeper body with authority to commit or withhold resources
  - BCSOR:044 BCSO:0817 | precedes: a go decision releases the next stage's studies
---
# BCSO:0851 Stage-gate decision

## 1. Identity
ID BCSO:0851, label Stage-gate decision, module M27 Knowledge Generation & Learning Systems, release parent BCSO:0184 Decision record (RC-3.0 draft, Tier 3).
Definition: "A decision record at a pipeline boundary determining go, kill, hold or recycle based on prespecified criteria and accumulated evidence."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a decision record, inheriting the parent's alternatives, evidence, rationale, authority and monitoring obligation. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a pharmaceutical end-of-phase-II go/no-go decision; a product development gate in Cooper's stage-gate system [S1, high]; a model promotion decision from shadow mode to live use.
- Decision record BCSO:0184: the parent; a stage-gate decision is one at a pipeline boundary with a four-way outcome.
- Innovation pipeline BCSO:0824: the whole process; this is one gate's record.
- Readiness level BCSO:0849: an input; the level does not decide.
- Futility assessment BCSO:0490: within a study; a stage gate is between stages and weighs more than efficacy (cost, strategy, safety).
- Permission gate BCSO:0183: a runtime control blocking an action; a stage-gate decision is the record that would open or keep shut such a gate.
- Regulatory approval is a gate decision taken by an external authority; the record covers it with authority = regulator. [authoring judgment]

## 4. Necessary conditions
- A boundary between declared stages of a pipeline.
- Criteria fixed before the evidence for that gate is assembled.
- An outcome among go, kill, hold or recycle, with rationale and authority. Remove prespecified criteria and it is an ad hoc decision.

## 5. Required attributes
- `pipeline_ref`, `gate_id` and `stage_from`, `stage_to`, `invention_ref`, `criteria[]` with date fixed, `evidence_set_ref`, `readiness_level_ref`, `outcome` (go, kill, hold, recycle), `rationale`, `authority`, `dissent` (if any), `conditions` attached to go, `date`, `next_review`.

## 6. Connections
- is_a BCSO:0184 Decision record (release parent).
- part of (BCSOR:001) BCSO:0824 Innovation pipeline.
- is about (BCSOR:103) BCSO:0825 Invention.
- derived from (BCSOR:101) BCSO:0849 Readiness level and BCSO:0101 Evidence set.
- has member (BCSOR:118) BCSO:0130 Decision threshold.
- authorized by (BCSOR:053) BCSO:0174 Authority.
- precedes (BCSOR:044) BCSO:0817 Study.

## 7. Domain profile bindings
Not warranted: gate decisions are internal or regulatory records; drug development phases are defined in regulation (21 CFR 312.21) but the decision record has no terminology code.

## 8. Physiological exemplar
Not a physiological entity. Clinical case: of drug development programmes entering phase I, an estimated 13.8 percent reached approval across 2000 to 2015, with much lower rates in oncology, so most go decisions are later reversed by kill decisions [S2, moderate]. A sepsis alert model promoted to live alerting without a prespecified external-validation criterion at the gate illustrates a missing kill criterion: independent evaluation later found AUROC 0.63 [S3, high]. [authoring judgment]

## 9. Failure and pathophysiology
Failures: criteria set after the evidence is seen; gates that never kill (sunk-cost escalation); go decisions on surrogate or proxy success; gatekeepers with a stake in the project; hold decisions without a review date; criteria that weigh efficacy but omit safety or need [S1, high] [S4, high].

## 10. Observables and measurement
Outcome distribution per gate (go, kill, hold, recycle), time at each gate, attrition by stage, and later reversal rate of go decisions [S2, moderate] [S4, high].

## 11. Temporal behaviour
Taken at stage boundaries, months to years apart in drug development; holds and recycles return the invention to a gate after a defined interval. [authoring judgment]

## 12. Clinical reasoning use
Question: does the evidence at this boundary meet the criteria set for advancing, and who decided? The error from ignoring it is advancing an invention by momentum, so that late-stage failure costs patients and resources [S4, high].

## 13. Intervention and pharmacological evidence
Phases of clinical investigation for drugs are defined in US regulation, and progression between them is a sponsor's gate decision subject to regulatory review [Evidence: guideline] [S5, high]. Earlier, more rigorous kill decisions are argued to be the main lever for R&D productivity [Evidence: expert consensus] [S4, high].

## 14. Non-biological realization
Release gate for model or capability promotion: evaluation results and risk review are compared with prespecified criteria before moving from offline evaluation to shadow mode to limited rollout to general availability, with rollback as the recycle option. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
At gate g: evidence E_g, criteria C_g = {c_j} fixed at τ_C < τ_E. Outcome o ∈ {go, kill, hold, recycle} = d_g(E_g, C_g) where go ⇔ ∀ must-meet c_j satisfied and weighted score ≥ θ_g; kill ⇔ some must-meet c_j failed decisively. Pipeline success probability = ∏_g P(go_g). [authoring judgment]

## 16. Parameters and ranges
- probability of approval from phase I, all indications, 2000 to 2015 | POS_phaseI | 0.138 | proportion | [S2, moderate]
- Epic Sepsis Model external AUROC | AUC_ext | 0.63 | dimensionless | [S3, high]

## 17. Computational realization
A `GateDecision` record (subtype of `DecisionRecord`) in RT06 (event-sourced state store). RT09 (assurance kernel) refuses to start the next stage's activities without a go record from the required authority (A25); RT05 (semantic validator) refuses criteria dated after the evidence; RT11 (monitor) raises an obligation when a hold passes its review date. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Stage-gate decision in its source basis; the action it licenses is checked by P007 through its authority and preconditions, not with the record as an argument.

## 19. Executable check
`validate_gate(d)` requires criteria, evidence, outcome, rationale and authority. It refuses criteria fixed after the evidence was assembled, refuses a go with a failed must-meet criterion, refuses a hold without a review date, and refuses a decision by an authority not designated for that gate.

## 20. Falsifier
If pipelines with prespecified gate criteria showed the same late-stage failure rates and costs as pipelines advancing without them, the claim that stage-gate decisions discipline advancement would be unsupported.

## 21. Competency questions
- What were the criteria at this gate, and were they fixed before the evidence?
- Who decided, and on what evidence?
- Which go decisions were later reversed?

## 22. Axiom bindings
- A25 Authority before mutation: advancement requires the designated gatekeeper's decision.
- A26 Audit reconstructability: each gate decision can be reconstructed with its evidence and rationale.
- A36 Reversibility awareness: gates before irreversible commitments (first-in-human, large trials, launch) need higher thresholds.
- A57 Hazard primacy: safety findings are must-meet criteria at each gate.
- A59 Maturity-gated use: the stage an invention may enter is bounded by its demonstrated maturity.

## 23. Source register
- S1: Cooper RG, 1990, Stage-gate systems: a new tool for managing new products, Business Horizons 33(3):44 to 54.
- S2: Wong CH, Siah KW, Lo AW, 2019, Estimation of clinical trial success rates and related parameters, Biostatistics 20(2):273 to 286.
- S3: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S4: Paul SM, Mytelka DS, Dunwiddie CT et al., 2010, How to improve R&D productivity: the pharmaceutical industry's grand challenge, Nature Reviews Drug Discovery 9(3):203 to 214.
- S5: US Code of Federal Regulations, 21 CFR 312.21, Phases of an investigation.

## 24. Known gaps and limitations
Release finding: definition and parent fit. The four outcomes (go, kill, hold, recycle) come from product management; regulatory approval decisions have different outcomes (approve, refuse, conditional) and the record treats them as profile variants. No relation says a decision record "licenses" or "gates" the next stage: BCSOR:115 gates is defined from checks and permission gates, not decision records, so BCSOR:044 precedes is used (wanted relation: "licenses / licensed by" from a decision record to an action or stage). The Epic Sepsis Model example in field 8 is an illustration of a missing criterion, not a documented gate decision. Sources cited from knowledge, not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
