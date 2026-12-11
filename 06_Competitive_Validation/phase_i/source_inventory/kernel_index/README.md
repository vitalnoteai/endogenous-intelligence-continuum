# Structural index of registered primary kernels

The owner bundle contains **28 distinct registered Python kernels for 30 domain bindings**. D02, D03 and D04 bind the same archive and source digest, so their shared kernel is indexed once. Across 687,066 source bytes, the index records 57,218 structural occurrences and 15,814 scoped symbol hashes. A second parse of each original kernel reproduced the complete multiset of syntax kinds and source spans, including repeated occurrences. [Summary and counts by syntax kind](receipt/summary.json) · [Compressed index](receipt/index.json.gz)

| Group | Observed count |
| --- | ---: |
| Named functions / lambdas / classes | 319 / 97 / 40 |
| Variable names / formal parameters / attributes | 35,242 / 917 / 5,731 |
| Calls | 7,947 |
| Import statements / imported aliases / name bindings | 190 / 381 / 381 |
| If tests / conditional-expression tests / assertions | 1,046 / 451 / 108 |
| While tests / for iterables | 23 / 613 |
| Comprehension iterables / filters | 811 / 175 |
| Short-circuit Boolean operands / intermediate chained-comparison tests | 601 / 121 |
| Comparison expressions / exception handler selectors | 2,009 / 15 |

## Reading the receipt

Each kernel record identifies its domain bindings, archive and kernel SHA-256, source byte count and total parsed AST nodes. Its rows use three kernel-local tables.

- **Occurrences** use `[kind, context_index, symbol_index, line, column, end_line, end_column]`. A symbol index of −1 denotes a structural occurrence without a recorded spelling. Lines are one-based. Columns are zero-based UTF-8 byte offsets, and the end is exclusive. Spans follow the parser's AST nodes. For example, an argument span may cover its annotation. A call span covers the call expression.
- **Contexts** use `[parent_index, syntax_kind, SHA256, line, column, end_line, end_column]`. The root has parent −1 and a zero span. Each function, lambda, class or comprehension introduces a syntactic enclosure. A definition itself belongs to its outer context. Its child nodes, including defaults and decorators, belong to its syntactic context here. Python can evaluate some of these children in a different runtime scope.
- **Symbols** use `[context_index, SHA256, occurrence_count]`. Hash inputs bind the kernel digest, context digest and source spelling. Dot-import module references and imported members have scoped hashes, as do their bound names. The symbol for a direct name or attribute call is the terminal spelling. Dynamic callee expressions use their AST kind and span. Counts may include separate roles at the same location, such as an imported member and its binding.

The extractor covers `Name`, `arg` and `Attribute` nodes, including their parser-supplied load, store or delete contexts where applicable. It also covers named and anonymous declarations, `Import`/`ImportFrom` and their aliases, and every `Call`. Guard rows include explicit statement and expression tests, loop iterables, comprehension filters, short-circuit operands governing evaluation of the next operand, chained comparison links and exception-handler selectors. The index supports asynchronous loops, asynchronous comprehensions and match subjects, patterns and case guards. There were no matching asynchronous or match constructs in the 28 kernels.

The public output contains hashed identifiers, source spans, syntax labels and counts. Original source bytes remain in memory during extraction. The 163,657 total AST nodes are a count of the complete parsed trees. The 57,218 reported occurrences cover only the roles defined here. They do not enumerate dependency modules, other archive files, configuration data or strings containing code.

## Reproduction and limits

Run from this directory with the Python standard library. The recorded run used CPython 3.14.3. The first command validates receipt bytes, scoped symbol and syntax counts, domain deduplication and a synthetic control with an omitted occurrence. The second verifies the owner ZIP, each inner archive and kernel by digest, reparses each kernel twice and compares the regenerated payload to the public receipt. Neither command imports or executes an owner module. Regeneration uses in-memory ZIP reads and writes no extracted source to disk.

```text
python -B check.py
python -B index.py PATH_TO_OWNER_BUNDLE
```

The uncompressed JSON SHA-256 is `25d755f0574d95cb2ad76bac217456ebd8119a6b00ad0a812858ded4fe417aaf`. Structural coverage alone cannot establish semantic materiality, causal effects, executed paths, runtime-bound call targets, installed dependency versions, physical resource use or economic cost. Those require product-specific evidence and measurements.
