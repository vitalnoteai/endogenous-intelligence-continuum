# Dependencies of the terminal resource meters

## Direct observations at return

Two replays of both arms in all 30 systems gave the same [observation payload](observed/observations.json.gz). The monitor recorded 8,302,684 call events, checked typed projection paths for 194 domain–meter pairs and resolved eleven previously ambiguous return shapes. Six length and five summation checks reconstructed the reductions. Of 165 domain–meter pairs with calls indexed in the terminal function, all 165 had at least one matching call site in each arm. Only 62 had every such site witnessed in both. These counts include the three profiles sharing one implementation. A call site does not prove that its result affected the reading. Unseen branches, mutation and internals of called libraries remain open.

Run `python -B observed/check.py` for the [offline audit](observed/findings.json) or `python -B observed/observe.py $bundle` with the original archive and CPython 3.14.3. The second command runs the registered cases and compares the decompressed observations.

The [resource meter registry](../resource_accounting/meters.py) defines 194 domain–meter pairs across 30 systems. This index traces each published extractor backward from the registered function’s possible returns. D02, D03 and D04 share a kernel and five extraction paths. Their units and operating readings remain tied to each domain separately. The analysis produced 184 distinct function–meter slices across 28 kernel files.

| Meter root | Domain–meter pairs |
|---|---:|
| Function-local name | 113 |
| Formal input | 30 |
| Module global | 11 |
| Returned result | 40 |

Seventy-six meters project a nested field. Six take a length and five take a sum. All 194 reach a native definition frontier. Of those, 162 also reach an explicit native read frontier. Terminal inspection can read an input or global directly even when the function body has no equivalent read. The published graph contains 29,719 nodes, 86,768 data edges and 4,400 control edges.

## Source and interpretation

The builder authenticates the original bundle, each inner archive and its selected kernel using the [kernel inventory](../source_inventory/kernel_index/README.md). It parses source into an AST without importing or executing owner code. The input includes the existing two-arm terminal readings and registered extraction function for each domain. Every emitted location is checked against a second native parse. Of the published nodes, 18,683 also match an exact occurrence span in the prior syntax census. The other spans include expressions, literals, assignment targets and observation anchors outside that census’s event definitions.

The analysis follows assignments reaching each return. It joins alternative branches, carries assignments through loop back edges and includes a zero-iteration path. Loop iteration stopped at a fixed point in this run. Literal dict fields and keys use abstract allocation sites. A write through one known alias replaces the value of that field. A write through multiple possible objects or an unknown key adds alternatives. Direct literal dictionary updates and the first element of explicit tuple returns retain field identity. Unknown calls receiving objects can add possible mutations. Scope flags preserve uncertainty from alternate returns, exceptions and dynamic operations.

Each reported edge expresses a static possible dependency in the modeled source subset. A path can be present in this graph without having executed in either observed operating case. The index does not establish sensitivity, conservation, physical consumption, cost attribution or causal materiality. The [operating readings](../resource_accounting/readings/) carry the measured terminal values.

Per-meter flags identify an opaque or runtime-dependent element for 177 bindings. **Scope flags also apply to every binding in that scope**, including the 17 with no local flag. Unknown cross-function state, callbacks, API implementations, computed properties, ambiguous string/index keys and untracked aliases can introduce further dependencies. Module-level compound initialization, comprehension binding and exception dispatch have partial static treatment. Joins can combine mutually exclusive states, and repeated allocation at one source site can merge different objects. Reducers conservatively include possible element or container changes. That treatment can include value changes that preserve a container’s length. The index makes no exhaustive transitive claim across these boundaries.

## Execution evidence for the indexed functions

The [instruction observer](runtime/run.py) replayed the original 60 arms in CPython 3.14.3. Each arm reproduced its endpoint vector and terminal readings. It recorded the first visit to each bytecode offset in the metered function, mapped the offset to its source coordinates and opcode, and restarted observation for the second arm. The recorded positions cover the selected function body. Helper functions and separately compiled comprehensions have their own code objects. An instruction position denotes entry to that instruction, with no count or duration.

Of the 194 meter bindings, 149 have source spans indexed as reads of the corresponding projection. For 147 of those, at least one exact read span coincided with an instruction position in each arm. D02 `p.capacity` and D16 `score_start` lack that exact match. The other 45 bindings have no directly matching read span in the index. The broader static frontier count of 162 includes possible reads along a dependency path. Compiler fusion, unused branches and observation scope can each affect these counts. A matching position provides evidence of execution at that source location. Causal contribution and materiality require interventions.

The position sets differed between arms for D09, D10, D15, D28 and D30. Equal sets can occur with different values, execution order or repetition counts. The [per-meter comparison](runtime/summary.json) retains all exact differences within the indexed slices. The [compressed observation](runtime/positions.json.gz) retains distinct source locations and opcodes for each arm. The public checker rejects partial coordinate matches, missing observations, duplicate positions and malformed spans.

From this directory, run `python -B runtime/check.py` for the offline check. Run `python -B runtime/run.py $bundle` to remeasure with the authenticated original archive and the native execution environment.

## Receipt

[Summary](summary.json) records the counts and SHA-256 of the canonical uncompressed payload. [Compressed dependency index](dependencies.json.gz) contains the source-linked graph with public meter selectors and hashed private identifiers. The `domains` map binds each selector list to the domain’s captured reading and source. Each `kernels` entry contains the kernel and archive digest, the source span of the observed function and its graph.

A node is stored as `[scope, role, span, symbol_hash_or_null, exact_census_span, edges]`. Spans use Python AST coordinates, with one-based lines, zero-based UTF-8 byte columns and an exclusive end. An outgoing edge is `[upstream_node_index, "data" or "control"]` within the same kernel. A terminal node uses the native return span as an observation anchor. Opaque nodes use the best available reference span. The symbol digest varies by kernel and context. Raw private identifiers, source text and private filesystem locations are omitted.

For each meter, `terminals` identifies possible observation sites. `first_native_reads` and `first_native_definitions` give the first matching nodes on backward data paths. `matching_native_read_spans` lists literal path spellings appearing in the native function, independent of reachability, for cross-checking. `closure` includes all graph nodes reached through both data and control edges. Use `storage`, `nested`, `reducer`, `flags` and the enclosing `scope_flags` to interpret the results.

## Verification

Run the public checks from this directory with Python 3.14. They verify every closure and frontier, all mapped meter units through the original reading digests, graph edges and public census matches. The 15 toy-program tests exercise overwritten values, alternative branches and guards, early returns, literal and ambiguous dictionary aliases, rebinding, dynamic keys, unknown mutation, tuple projection, loop-carried values, globals and reducers.

```powershell
python -B check.py
python -B test_model.py
```

Set `$bundle` to an authorized copy of the original source ZIP for the offline source-level replay. This command checks the saved receipt byte for byte after decompression. No native kernel executes. The reference run used CPython 3.14.3 and only the standard library. A rebuild under a distinct Python hash seed matched the reference payload exactly.

```powershell
python -B build.py $bundle
```
