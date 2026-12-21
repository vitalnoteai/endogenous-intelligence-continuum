# Translate the continuum

[Measurements](BASELINE.md) · [Mathematical proof](DERIVATION.md) · [Operator semantics](PROFILE.md) · [Look up an identifier](ledger/README.md) · [Editable example](service.json)

Open [the local workspace](../CONNECTIONS.md), choose **Translate the continuum** and run it with blank fields. The same skill is available as `eic.translate` through the catalog, HTTP and the local model bridge. All processing stays on the machine.

* **Try readings** applies the saved policy to a new input. Change `queue` to `verify`. An unrecognized value withholds the choice. The interpreter rebuilds the saved model and checks the version and result before using the policy.
* **Edit profile** starts from the actual JSON used for that decision. Leave only `"total": 0` in `costs` to make the two worlds indistinguishable. Change both worker capacities to 1 to see the different failure when all information is available but resources are insufficient.
* **Equations and source records** opens the equations. Select a class ID and run the lookup. Another way is to enter an exact identifier in **Inspect a source ID**, for example `BCSO:0065`, `BCSOR:047`, `A20` or `P009`.
* **Check all 30 domains** prepares the P8 receipt check. Run it to calculate a shared budget for the existing three campaigns. Use **Project memory** to revisit earlier results.

## Write a profile

A profile is a finite set of alternatives and the requirements under which an action is usable. The first pass solves a single decision. A temporal model can include an explicitly unrolled history. This version does not automatically infer trajectories or solve arbitrary sequential games.

| JSON field | Meaning |
| --- | --- |
| `context`, `horizon` | Shared boundary name and final integer tick. |
| `base` | Named, fixed inputs. Use integers, Booleans and categories. Derive fractions through expressions. |
| `worlds` | Nonempty list of possible environments. Each has the same `values` names and a list of `needs` with id, units and deadline. A need includes any protected floor. |
| `actions` | Options ordered by preference. Each has an id, parameter `values` and `lots`. Each lot has an id, capacity, available tick and routes mapping job ids to integer travel delays. Omitting a route makes it inaccessible. Dated replenishment is a separate lot. |
| `costs` | Nonnegative cost for each available pre-action measurement in the world inputs. Exclude any inaccessible value. The interface may discard unnecessary readings, including free ones. |
| `laws` | Ordered triples containing a new output name, a class ID and a formula or port map. A map binds the [class question](operators.tsv). A string specifies an additional target law whose validity is a modeling assumption. |
| `facts` | Map semantic leaf names to Boolean ports. Derived predicates and the built-in resource and offline boundaries cannot be overwritten. |
| `goals` | Boolean outputs or predicate IDs which must hold. P005 and P007 are always required. State safety, authority, preconditions and hard contraindications explicitly. Authority applies only to the modeled choice. |
| `forbid`, `constraints` | Optional lists. A forbidden predicate must be established false. Listed mandatory constraint formulas must be established true. Any triggered mandatory violation or unresolved class claim also blocks the choice. Unbound applicability is separately reported. |
| `records`, `links`, `paths` | Optional evidence graph. Every assertion uses the profile context. No graph fact appears solely because the ontology declares an edge. |
| `limit` | Maximum subsets to examine, default 8,192 and maximum 65,536. On exhaustion the result is unresolved. |

The built-in flow calculation writes `ticks`, `delivered`, `required`, `stock` and `routable`. The exact expression language supports arithmetic, comparisons, Boolean `& | ~`, numeric `min` and `max`, and conditionals with two defined branches. Use parentheses around comparisons. All inputs must be defined before use. The interpreter refuses free names, conflicting writers, division by zero and arbitrary calls.

For example, these two expressions bind a class question and then use its output.

~~~json
[
  ["latent", "BCSO:0087", {"fault":"fault", "manifest":"visible"}],
  ["admissible", "BCSO:0133", "authorized & ~latent"]
]
~~~

The modeler must ensure that observations could actually be obtained in advance and that the list of worlds covers the intended uncertainty. Realization only quantifies over those worlds. Do not put expected answers in observations. The engine does not accept an answer table in a profile. It cannot detect a fact that someone intentionally mislabeled as an observation.

## Attach evidence to a decision

Each record needs `type` (a class ID), a local `id`, `origin`, `time`, `context`, `fields`, `evidence` and, for link endpoints, `roles`. Look up the class to obtain exact slot expressions, clause IDs, bound axioms and the source SHA-256 revision. Collection slots ending in brackets accept arrays. A slot disposition may give an exclusion reason and a source. A receipt for each clause requires its own source reference, the class record revision and either `status` or the name of a Boolean `port`. Missing or mismatched evidence remains open. The system checks the shape, references and revision. An attestation's source string is not authentication.

A link requires `type`, `from`, `to`, `context`, `origin`, `domain`, `range` and `facts`. Each endpoint must declare the relevant lowercase role mapped to an evidence reference. Use only the leaf names of the relation formula as facts. A fact or scalar field may be linked to a calculation using an object with a `port` key. Paths name `from`, `to` and an ordered `relations` list. Paths use witnessed links in the declared direction only.

This is a scoped decision. The example activates a subset of RC-3.0. Requiring global discharge of all unbound applicability conditions would make the service example unresolved. For instance, it never supplies the longitudinal evidence needed for recovery. Keep `unresolved_applicability`, `predicates`, `instances` and `blockers` alongside a decision.

## Operational bounds

Up to 128 worlds, 32 actions, 256 world-action pairs, 16 available measurements, 32 lots and 32 needs per pair. Use up to 2,048 equations within 50,000 substitutions for the local engine. The interactive service bounds repeated evidence and limits profiles to 150,000 characters and 10,000 substitutions. These are engineering limits on the current implementation. The mathematical construction works over arbitrary finite sets. The measurements refer to this version only.
