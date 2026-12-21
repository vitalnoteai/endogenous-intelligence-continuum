# Independent P11 verdict from reviewer Alpha

**Veto advancement.** The frozen local solver with the learned ordering and reuse completed 13 of 14 projects. Each direct model session and their panel completed all 14. EIC tied these entrants in 13 paired comparisons per rival and lost the remaining comparison. There was no area with an observed win.

| Area | Alpha EIC | Beta EIC | Each direct model and panel |
| --- | --- | --- | --- |
| Scientific inference | Pass | Pass | Both pass |
| Engineering design | Pass | Pass | Both pass |
| Planning | Pass | Pass | Both pass |
| Software construction | Pass | Pass | Both pass |
| Quantitative reasoning | Pass | Pass | Both pass |
| Learning unfamiliar systems | Capacity refusal | Pass | Both pass |
| Long-horizon research | Pass | Pass | Both pass |

The A06 task asked for rules governing an unfamiliar color machine. On both stages the local planner reported that no available elimination order fit its allocation. Its alternatives using minimum fill and the learned ordering without reuse also completed 13 projects. The listed order completed four. All recorded answers actually submitted were correct. Every missing answer counted as a failure. A later engineering change must retain this original result.

## What the records support

- I sealed the Alpha generators, inputs, changes, references and scoring logic after freeze 0d3e50df74904a4a9baaf1e9c13414ba6ee86901, before first release. The second release followed receipt of the first submission seal. Beta supplied its own inputs. The runner added one final line feed to each Beta prompt file. I checked the bytes and parsed content.
- Two exact computations agree on all 28 reference triples. The first aggregates tables over remaining choices. The second enumerates viable prefixes, combining those with identical future constraints and score increments. A separate scalar check verifies complete choices, including alternative optima.
- I signed the anonymous grades before comparing them with Beta or seeing arm identities. We agree on all 196 stage judgments and 98 project decisions. I audited file digests, raw model answers against parsed deliveries, slot mappings, timing, the panel's dependency on both drafts and recorded abstentions.
- All four bundles finished inside the common 360-second ceiling. From each common start, the reuse arm finished in 0.670 to 0.725 seconds including preceding local arms. The panel finished in 120.460 to 181.684 seconds including both direct sessions. This measures the recorded environment and includes model service latency.
- The learned ordering reduced recorded dense cell calculations from 31,452,941 to 31,068,952 across both stages on the same successful tasks. Reuse saved 1,512,768 further cells in 56 tables, leaving 29,556,184 calculations. These counts exclude planning, expressions and verification. Cell counts do not apply to the competing model sessions. The local comparisons show a computation saving without a higher completion count.

## Limits and decision rule

The 112 registered comparisons cover seven areas, two suites, four controls and two resource conditions. Only 42 elapsed comparisons against the available AI entrants have observations. Each has one lineage and the simultaneous interval is the full [-1, 1]. No lower endpoint clears the provisional +0.10 margin. Seventy comparisons lack a human team or matched total costs. Input and output token counts and elapsed times cannot establish full costs. Domain experts still need to calibrate useful margins. A combined success rate cannot replace any area.

Both reviewers were AI agents sharing a host and account. Signatures document local commitments without proving external custody or access isolation. The two direct requests used the recorded subscription models gpt-6.3-astra and gpt-6.2-astra. The panel reused both drafts. Underlying model identity, service isolation and complete competitive coverage are unverified. Human expert teams with their normal tools, suitably independent new lineages and fully matched costs remain necessary.

The tasks test finite constrained decisions in a written grammar. For example, the research projects describe years of observations but take no actual years to complete. The suites also share some subject matter and mathematical operations. These results leave broad scientific, software and long-horizon performance open.

## Reproduction

From this directory with the registered Python, NumPy and cryptography installed, run the following command. It reads the original run logs from the sibling runs directory under decisions. An optional final argument can instead point to that directory explicitly. The command makes no model calls.

~~~text
python -B replay.py f70c47d7ce38aa00e50ebe76d903ade17a5f408e155d1fbb4feb0977441e9927
~~~

The original signed case set is in commitment. Anonymous decisions are in blind and the two pre-disclosure grade records are in anonymous-lock and peer-lock. The measurements file carries each arm's delivery times and one entry for every prespecified comparison. Its model cell counters are unused placeholders.
