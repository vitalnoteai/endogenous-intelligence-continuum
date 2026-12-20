# RC-2.2 causal bindings for native probes

## Conditional effects with additional input observations

The [conditional replay](paired_scope.json) preserves the original BCSOR:024 judgments and adds a separate test under the recorded exogenous controls. Twelve additional cases qualify for the local contrast. Across 30 systems the selected scalar changed in 17, stayed within tolerance in seven and remained unidentified in six. D01, D06, D13, D21 and D29 changed the offered task, specification or load. D26 repeated an unchanged case. Terminal instrumentation reproduced the original scalars in all 30. These contrasts do not establish full mediation or field causality. Run `python -B paired_scope.py` to check them.

Thirty recorded probe pairs support a numerical test of two explicit response hypotheses per domain. Of the 30 primary hypotheses, 23 held and seven failed on their fixture. A failure on either selected endpoint reopened the stated alternative explanation in 17 domains. The seven primary failures came from D02, D08, D09, D14, D23, D27 and D30. These are retrospective engineering hypotheses. The original probe protocols fixed the interventions before their execution.

The [domain results](results.json) identify each intervention, units, reference and probe values, numerical tolerance, provenance, domain-specific falsifier and the next observation that would distinguish competing explanations. Each row also identifies the missing reserve, critical-obligation and safety evidence. The [canonical definitions](canonical_definitions.json) came from the exact registered D17 archive inside the owner bundle. Its canonical payload SHA-256 is `97a7d2e6c281f72383aee5110b48cb4c1f207703a03b1a3471217f84c1b465f1`.

**Observed response and causal attribution have different evidence requirements.** BCSOR:047 links an intervention to an observed response. Twenty-one changed the selected primary endpoint beyond its numerical tolerance, eight left it unchanged and D26 deliberately repeated the same setting. For the stricter BCSOR:024 claim, this adapter requires a changed setting, identical recorded exogenous workload hashes and a second execution reproducing the selected scalars. Nine pairs support a local effect, three falsify a detectable effect on that scalar and 18 leave attribution unknown. The inference applies to a deterministic model and its stated fixture. Unhashed inputs can still be matched by construction, but that route was not used to certify this narrower claim.

**Twelve additional tests examine competing explanations.** They use independently recomputed accounting identities, a factorial interaction, a finite candidate census, matched-order follow-up and a passive service series. A proposition and the canonical relation instantiated by its falsification have separate truth values in the receipt.

| Domain | Recomputed result | Mechanistic boundary |
|---|---|---|
| D02–D04 | Halving mobilization increased missed critical service by 0 requests, 7.257 MWh and 31.044 m³ respectively. | The shared kernel admits a counterexample to universal strict worsening. Queue semantics, profile parameters and demand changed across domains and cannot be disentangled here. |
| D05 | Storage capacity changed the extra spill associated with reduced evaporation by +6.532601 native volume units over 100 years. Both capacity-specific water partitions closed. | BCSOR:027 is witnessed on this trajectory. The P018 threshold applies to accepting this accounting explanation only. |
| D06 | Neither strength target supplied a different measured recipe that retained actual strength, cost no more and reduced at least one of cost and GWP without increasing the other. | This discriminates among already recorded recipes under source proxies. Supply, material chemistry and field quality remain open. |
| D07 and D12 | D07 net contribution changed by $24,296.73, within one cent of the difference between added recognized revenue and added expense. In D12, multiplying all costs by 1.1 would give $262,708.27, compared with $254,604.16 observed. | The aggregate evidence reconciles D07 and rules out whole-total proportional scaling in D12. Identifying individual cost pathways requires an itemized ledger. |
| D13, D15 and D18 | Both grid snapshots reconcile total generation, service and losses within 0.001 GW. In D15, 28.809610 kWh less delivery corresponded to 28.809610 kWh more unmet energy. In D18, 35 kg less initial water lowered the two-day minimum by 35 kg. | These are finite-horizon accounting and response checks. Reserve accessibility and safe operating headroom require separate evidence. |
| D17 | The 832 matched orders furnished two seed-level counterexamples to the inference that a cutoff shipment difference persists after clearance. | An unfinished order at the cutoff can subsequently complete. Delay and ultimate loss require distinct observations. |
| D21 and D22 | D21 delivered 437 of 503 trains and then 461 of 550. Completion fell from 86.88% to 83.82% as deliveries increased. D22 port operating cost reached 33.277 million USD, below the 40.63625 million implied by applying the electricity tariff increase to total operating cost. | Cohort size resolves the freight denominator question. The tariff result rejects uniform cost scaling and leaves the cost decomposition open. |
| D29 | Thirty-two of 80 passive hardware-service cases met the recovery window and still lacked evidence to establish holistic recovery. | The implication from service restoration alone to P009 is false. Holistic recovery in each of these 32 cases remains unknown. |

P006 applies narrowly to rechecking the named finite scalar values. P013 has a second-arm projection check for 28 domains. D28 and D30 have a historical reference comparison alone in this evidence set. P017 records reopening of a local differential, while P005, P008, whole-profile P009, external mapping entitlement and unique causal diagnosis retain explicit unknowns. The tests do not establish that each native system executed these ontology predicates.

## Evidence obtained after these bindings

The input observers now identify 33 specific streams in the 18 systems outside the original common-input hash set. These observations have narrower scopes than a complete workload identity. D23's original intervention failed to change demand in the first 18 days. A longer controlled replay found the first changed matrix on the 51st day. The subsequent pricing controls also isolate D12 fixed overhead and D22 electricity and labor expenditure. These findings preserve the original hypotheses and outcomes for audit. [Input traces](../input_matches/README.md) · [Additional witnesses](../input_matches/remaining/README.md) · [D23 horizon test](../input_matches/remaining/d23/README.md) · [Economic controls](../resource_accounting/README.md)

## Replay

Run from this directory using Python 3.11 or newer and the standard library.

```powershell
python -B evaluate.py
python -B check.py
python -B evaluate.py --owner 'PATH/Thirty_System_Source_Archives(2).zip'
```

The first command recomputes the 30 rows and 12 pathway assessments against the stored result. The second replays 17 [controlled falsifiers](controlled_falsifiers.json), including missing observations, a substituted kernel, mismatched workload hashes, an intervention-free replay, a nonconserving factorial and a three-cell factorial. The final command independently authenticates the raw canonical definitions inside the supplied owner bundle. Add `--write` to the relevant command to regenerate the staged receipt. No native simulation or external validation is performed by this adapter.
