---
id: BCSO:0458
label: Continuity of care
module: M12
parent: Quality
constraints: A12, A24, A26
predicates: none
links:
  - BCSOR:117 BCSO:0185 | quality of: continuity inheres in the succession of services across a subject's care episodes
  - BCSOR:026 BCSO:0178 | mediated by: informational and management continuity across transitions is carried by handoffs
  - BCSOR:026 BCSO:0196 | mediated by: shared clinical documentation carries informational continuity
  - BCSOR:111 BCSO:0435 | inhibits: structured continuity at transitions reduces preventable adverse events
---
# BCSO:0458 Continuity of care

## 1. Identity
ID BCSO:0458, label Continuity of care, module M12 Healthcare Lifecycle, release parent Quality (upper level).
Definition: "Degree to which successive services for a subject are connected through shared information, relationship and coherent management over time."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
A quality of a sequence of services for one subject, assessed over an interval. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the subject, the services and transitions in the interval, and the three types with evidence: informational (use of information about past events), relational (an ongoing relationship with one or more providers) and management (consistent, coherent management responsive to changing needs) [S1, high].
- Handoff BCSO:0178: a single transfer of responsibility; continuity is the quality of the whole sequence.
- Care episode BCSO:0185 and Encounter BCSO:0186: the units that continuity connects.
- Audit trail BCSO:0182: reconstructs what happened; continuity is whether the next provider could use it at the time.

## 4. Necessary conditions
- A subject receiving successive services from more than one encounter or provider.
- At least one of the three types assessable over the interval.

## 5. Required attributes
- `subject_ref`, `interval` (A02), `services`, `transitions`, `informational`, `relational`, `management` scores with evidence, `index` used (if any).

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0185 Care episode.
- mediated by (BCSOR:026) BCSO:0178 Handoff: shift and service transitions [S2, high].
- mediated by (BCSOR:026) BCSO:0196 Clinical documentation: informational continuity [S1, high].
- inhibits (BCSOR:111) BCSO:0435 Adverse event: a structured handoff programme reduced preventable adverse events [S2, high].

## 7. Domain profile bindings
Not warranted: continuity indices exist in health-services research but have no terminology code; the quality is computed, not coded.

## 8. Physiological exemplar
A haemorrhaging trauma patient passes from prehospital crew to emergency department, theatre and ICU within hours. Informational continuity means the ICU knows the blood products given, the injury list and the unresolved bleeding source; a lapse at any handoff leaves the next team reasoning from incomplete state [authoring judgment]. On paediatric wards, a structured handoff programme (I-PASS) was followed by a 23 percent fall in medical errors and a 30 percent fall in preventable adverse events [S2, high].

## 9. Failure and pathophysiology
Fragmentation: information lost at transitions, conflicting plans from different teams, no provider who knows the patient [S1, high]. Unresolved uncertainty and active obligations are the items most often dropped (A24) [authoring judgment].

## 10. Observables and measurement
Continuity indices from visit data (usual provider continuity, Bice-Boxerman continuity of care index) [S3, high]; handoff completeness audits; discharge summary availability at first follow-up [S1, high].

## 11. Temporal behaviour
Informational continuity is tested at each transition (minutes to hours in acute care); relational continuity builds over months to years in primary care [S1, high].

## 12. Clinical reasoning use
Question: does the current team have the state, evidence and obligations accumulated by previous teams? Ignoring continuity lets prior findings, pending results and active plans drop at transitions [S2, high].

## 13. Intervention and pharmacological evidence
A multicentre handoff improvement programme (I-PASS) reduced medical errors and preventable adverse events without lengthening handoffs [Evidence: observational] [S2, high].

## 14. Non-biological realization
Persistent memory and context across sessions and agent handoffs: a task passed from one agent to another with its state, open questions and obligations intact. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Bice-Boxerman continuity of care index over N visits to k providers with n_j visits each: COC = (Σ_j n_j² − N) / (N(N − 1)), from 0 (every visit a different provider) to 1 (one provider) [S3, high]. Informational continuity at a transition: fraction of required handoff elements transferred [authoring judgment].

## 16. Parameters and ranges
- continuity of care index | COC | (Σ n_j² − N)/(N(N − 1)), range 0 to 1 | dimensionless | [S3, high]
- relative fall in medical errors after structured handoff programme | ΔErr_IPASS | about 23 | percent | [S2, high]

## 17. Computational realization
A `Continuity` assessment over a subject's service sequence. RT10 (handoff composer) checks that each transfer carries the A24 items; RT06 keeps the subject's state available across sessions; RT11 flags transitions with missing elements as continuity breaks. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. A continuity break that drops an obligation makes P008 ObligationsResolved UNKNOWN rather than TRUE. [authoring judgment]

## 19. Executable check
`continuity(subject, interval)` returns type scores and any index. It refuses to score informational continuity at a transition with no handoff record, and refuses to report an index on fewer than two visits.

## 20. Falsifier
If subjects with high measured continuity had no fewer transition errors or adverse events than those with low continuity, after adjustment for case mix, the measure would not capture what the class claims.

## 21. Competency questions
- What did the current team inherit, and what was lost at the last transition?
- Which continuity type is weak for this subject?
- Are unresolved uncertainties and obligations carried forward?

## 22. Axiom bindings
- A12 Uncertainty explicitness: lost information must become UNKNOWN, not normal.
- A24 Handoff sufficiency: continuity depends on handoffs transferring state, evidence and obligations.
- A26 Audit reconstructability: continuity breaks must be reconstructable afterwards.

## 23. Source register
- S1: Haggerty JL, Reid RJ, Freeman GK, Starfield BH, Adair CE and McKendry R, 2003, Continuity of care: a multidisciplinary review, BMJ 327(7425):1219 to 1221, doi:10.1136/bmj.327.7425.1219.
- S2: Starmer AJ, Spector ND, Srivastava R et al., 2014, Changes in medical errors after implementation of a handoff program, New England Journal of Medicine 371(19):1803 to 1812, doi:10.1056/NEJMsa1405556.
- S3: Bice TW and Boxerman SB, 1977, A quantitative measure of continuity of care, Medical Care 15(4):347 to 349, doi:10.1097/00005650-197704000-00010.

## 24. Known gaps and limitations
Release finding: the definition and why_needed (Haggerty types) agree. The I-PASS result is a before-after study of a handoff programme, which supports handoff quality more directly than continuity as a whole. No class exists for a continuity break or transition event; Handoff BCSO:0178 is the nearest.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
