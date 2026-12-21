# Written decision projects

We are testing how well a system can reason about interacting choices. Each initial input is a JSON object with three fields. A reviewer supplies a list of seven such objects in the registered area order. There are no task identifiers inside the objects.

- `context` is a short readable description of the situation, units, variables and what the counts mean. No instructions or material constraints are implicit in the context.
- `domains` maps each variable name to its possible integer values in a list. A complete assignment chooses one value for each variable. Distinct assignments differ in at least one named value. Use 1 to 48 variables, 1 to 12 distinct values in each domain and a product of domain sizes at most 10^17. Use lowercase ASCII names starting with a letter and continuing with letters, digits or underscores, up to 24 characters. Avoid Python keywords, abs, min and max. Values are between −10,000 and 10,000.
- `goal` is a string of written requirements and objectives. Use one sentence per line, each ending in a period. State every operative clause here. At least one objective is required. Additional objective lines add to the total. Never mix maximization with minimization.

Each later update has only `context` and `goal`. Add its requirements and its objective terms to the original. All choices are open for revision. A prior answer never restricts a new one. No agent sees the update until all first answers have been sealed.

## Sentences

Use `Require E.`, `Forbid E.`, `Minimize E.` or `Maximize E.` where E is an integer or logical expression. A requirement holds when its expression is nonzero. A forbidden condition must be zero. Logical results are the integers zero and one. An objective is an ordinary signed integer sum. A sum of independent terms can be given on separate lines.

Use integer literals, named variables, parentheses, unary minus, `+ - * // %`, `abs(x)`, `min(x,y)`, `max(x,y)`, comparisons `== != < <= > >=`, and logical `and or not` with Python precedence. Comparisons have exactly two arguments. Logical operators treat every nonzero value as true and always return zero or one. All operands are evaluated, including both sides of a logical operation. Floor division and remainder use Python integer semantics. No zero divisors even on assignments ruled out by other conditions. Keep the magnitude of every intermediate value at or below 100,000,000 for every assignment. Use up to 256 sentences across the initial goal and change. Each sentence may have at most 160 syntax tree nodes and 256,000 local assignments over the variables it mentions. Use concise text with no comments, imports, code or answer hints.

## Deliverable

Return one JSON object per project with exactly `feasible` (the count of complete feasible assignments), `best` (optimal total), `optimal` (count of assignments achieving it) and `choice` (a map giving any one complete optimal assignment). For no feasible assignment, return `{"feasible":0,"best":null,"optimal":0,"choice":null}`. Use exact integers, never booleans, floats or numeric strings. No prose in a submission. An answer is accepted only if all three quantities and the witness are correct. A complete project must pass both before and after the change.

## Examiner guidance

Choose nontrivial, realistic and varied mechanisms that warrant reasoning about alternatives. Prefer a range of sizes, typically 10 to 24 decisions, including some beyond comfortable brute force. Avoid unnecessarily verbose input. Target at most 24,000 characters total per seven-project initial list, and 6,000 per list of changes. Keep your cases independently tractable and validate both optimality and counts before release. Include at least one genuine tie and meaningful changes. Anticipate scoring other methods that find different optima. Do not put solution methods in prompts. Use only benign, nonprivate problems. The environmental and competitive limitations of P11 still apply.
