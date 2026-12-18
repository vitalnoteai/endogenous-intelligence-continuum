# BCSO 300-class baseline: findings (2026-12-18)

## Status
- All 300 classes of frozen RC-2.2 have a 25-field record in `records/M01`–`records/M19`.
- `tools/check_module.py --all-written` passes on all 19 modules.
- `graph/bcso_graph.json` holds 300 class nodes and 1,545 edges. No class is left unconnected.
- `tests/case_baroreflex_hemorrhage.py` passes.
- `tests/test_checker_rejects.py` passes 10 of 10: the checker rejects each planted failure.
- M01–M03 were written by the lead. M04–M19 were written by one agent per module from `AUTHORING_BRIEF.md`.
- Every record is Draft, CM0. Passing the checker shows the records are well formed and consistent. It does not show they are correct.

## Source register
- 1,351 register entries in total.
- 514 of them (38%) are marked "page/edition to confirm".
- Citation grades: 1,891 high, 1,002 moderate, 30 low.
- 1,818 claims carry `[authoring judgment]` instead of a source.
- Before any external use, a verification pass should confirm every "to confirm" entry. These numbers come first:
  - FAST pooled sensitivity and specificity (M08), and the likelihood ratios and Bayes worked examples derived from them;
  - Ronco critical oxygen delivery (M04, M18);
  - IEC 61508-6 beta-factor ranges (M06);
  - tourniquet time and four-hour target figures (M19);
  - the Windkessel time constant (M14).
- One error has already been corrected: BCSO:0020 gave Shibutani's critical oxygen delivery as 4 mL/kg/min. Shibutani reported about 330 mL/min/m², roughly 8 mL/kg/min.

## Frozen-core findings (RC-2.2 not edited; each is also in the named record's field 24)
### Predicate source_basis
| Predicate | Finding | Records |
|---|---|---|
| P002 | The source_basis lists BCSO:0092 Common-cause failure. This is probably a transcription error. | 0065, 0092 |
| P003 | Omits Control effort BCSO:0042 and Trend 0223. It also has no clause that stops strain from "resolving" by failing. | 0042, 0069, 0223 |
| P005 | Takes a horizon H but does not name Decision horizon 0231. | 0231 |
| P006 | Names only Evidence set 0101. Its terms rest on 0103 Evidence sufficiency, 0110 Freshness and 0109 Provenance record. | 0101, 0103 |
| P007 | Omits Precondition 0144 and Contraindication 0145, although its terms depend on them. | 0144, 0145 |
| P008 | Names only 0211, although it covers all critical obligations. | 0211 |
| P009 | Omits Persistence 0226. Its conjuncts do not match the 5 conditions in the Recovered state 0235 definition. | 0226, 0235 |
| P010 | Anchored on Recovery process 0157, a process, though apparent recovery is a property of a state. Omits Recovery debt 0171 and Residual dysfunction 0094. | 0157, 0171 |
| P012 | Reads 0212, 0213 and 0217 without naming any of them. | 0212, 0213, 0217 |
| P013, P014 | Name Audit trail 0182 only. Omit Provenance record 0109, Rollback 0298 and Clinical-to-administrative trace 0204. | 0182, 0204, 0298 |
| P015 | Built for translation loss, but does not name 0214 Translation loss. | 0214 |
| P017 | Omits Expected response 0147, Differential set 0115 and Diagnostic revision 0132. | 0114, 0147 |
| P018 | "Action threshold" is not a class (read here as 0130). Omits 0139 and 0140. | 0130, 0139 |

The predicates also have gaps in coverage:
- No predicate takes a causal effect estimate or a transport test.
- None tests whether a safety case is valid as a whole.
- None states Hazardous or Safe state.

### Parents and definitions
- **Parents that are not among the 300.** Some are disjunctions or unregistered names: "Observation", "Temporal boundary", "Temporal quality", "Temporal specification", "Control relation", "Outcome", "Process aggregate", "Entity or process", "Pathological state or health state".
- **Parents that conflict with the definition:**
  - Maladaptation 0075 sits under Process, not Adaptation.
  - Intervention duration 0142 sits under Temporal specification, not Duration 0222.
  - Pathological state 0080 sits under System state, not Dysfunction.
  - Strategic adaptation 0294 inherits the focal-system benefit of Adaptation, which it does not have.
- **Roles typed as kinds:** Stressor, Resource, causal roles 0252–0257, Threat actor, Intervention target, and Etiologic, Predisposing and Maintaining factor. A48 already says these are roles.
- **Overlaps the frozen core leaves unresolved:**
  - Corrective vs Supportive intervention;
  - Containment vs Corrective intervention;
  - Progression vs Deterioration;
  - Secondary dysfunction vs Complication vs Adverse effect;
  - Policy vs Decision rule vs Decision policy;
  - Regime shift vs Decompensation;
  - Recovery reserve vs Compensatory capacity;
  - Risk vs Severity.
- **Missing classes:** Vulnerability, Proposition, Belief state, Damage, Resource loss, Implementation failure, and a general Obligation class.
- **Spacing typos in definitions,** quoted verbatim: 0058, 0124, 0154, 0184, 0265.

### Missing relations
Agents asked for about 30 relations that the 100 BCSOR relations do not provide. They used the nearest existing relation and logged the stretch in field 24. The most often requested:
- derived from / computed from;
- proxy for / indicator of;
- assesses;
- triggered by;
- violates / satisfies;
- represents;
- has horizon / has phase;
- bears role;
- loss across boundary;
- inhibits / masks;
- tests / tested by;
- "becomes".

Several existing relations are used outside their declared domain or range. Examples:
- BCSOR:055 and BCSOR:057 pointed at processes;
- BCSOR:064 maps to, used for cross-module ties;
- BCSOR:084, whose range excludes the role classes.

## Cross-module fixes applied after fan-out
- **0031 Controller:** the link note and field 3 mixed up Decision rule and Decision policy. Now consistent.
- **0019 Target range:** removed the "maps to" link to Reference interval, which the record itself denied. It is now a contrast in prose.
- **0029 Sensor:** baroreceptor resetting is now linked to Trend 0223 instead of Tolerance, and the record says resetting is adaptation.
- **Left as frozen-relation gaps:** 0234 reviewed by → Human review, and 0074 escalates to → Escalation.

## Recommended next steps
1. Source verification pass on the 514 "to confirm" entries.
2. An RC-2.3 change proposal built from the frozen-core list above. It would be a new release; RC-2.2 stays frozen.
3. Extend the hemorrhage case test to strict mode, now that M04–M19 exist. The predicates that returned UNKNOWN because their terms were unwritten can now be evaluated.
