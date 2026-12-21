# A translator for the RC-3.0 continuum

## Statement to prove before integration

Fix a profile, a horizon, a set of evidence states, and finite domains for observations and allowed interventions. Require the source contract in **every** state the observations leave possible. The aim is to construct an observation interface and a single executable decision procedure that satisfies the contract. Inconsistent contracts, missing mechanisms, and insufficient observations must remain identifiable. The program may not observe a hidden world identifier.

There are two different claims. Preservation of a supplied functional relation admits an exact proof. Identifying the correct physical or cognitive relation from its name does not. The second claim requires grounding. In particular the two laws y=x and y=x² agree at both endpoints of [0,1] and on monotonicity but give opposite decisions at x=1/2 with threshold 2/5. An ontology that supplies only those facts entails neither decision. A sound translation can retain both laws and derive the need for a distinguishing measurement.

The source is [RC-3.0](../../08_BCSO_Class_Baseline/release/RC-3.0/RELEASE_NOTES.md). Ontology tables control meanings. Development records supply additional contracts, proposed tests and falsifiers. Their examples and constants have no automatic target-domain authority. No biological procedure is executed. The target here is software.

## 1. A mathematical object for each source row

Let D be the 880 class identifiers. Each class i has a separate carrier X_i of assertions indexed by instance, boundary, time and release. Give each assertion a partial product of named slots from record §5. Let F_i be the set of declared field expressions, preserving the original qualifiers. Bracketed terms denote collections. Alternative fields remain disjunctions where the source specifies alternatives. An explicit absent or inapplicable slot must have a reason. A code token in prose is only a candidate slot. Use a profile binding to establish its interpretation. Do not manufacture a required value from an example.

For each class compile this family of judgements, with row-local identifiers, actual field names, source text and links in the accompanying ledger.

$$
X_i = \{(s,t,v,p) \mid s\in System,\ t\in Time,\ v\in\prod_{f\in F_i}(D_f\cup\{\bot\}),\ p\in Provenance\}.
$$

$$
J_i(x) = Context(x)\land Time(x)\land Origin(x)\land
Slots_i(x)\land Necessary_i(x)\land Check_i(x)
\land\bigwedge_{j\in B_i} A_j(x).
$$

Here B_i is the set of bound mandatory constraints. A field disposition never proves a clinical claim. Necessary_i and Check_i are **open obligations** bound to record §§4,19. Split required statements by their source bullets. A binding must identify its evidence and the exact obligation revision. A failed obligation refutes the conjunction. Unbound, stale and conflicting evidence cannot authorize a claim. §§14–18 give the proposed target mapping, source law, parameters, computer interpretation and predicate roles. §20 gives the condition under which to challenge the translation. These texts must travel with the row. Only a separately specified executable operation or evidence can settle an obligation. Treating prose as an already successful test would make the proof circular.

Each r of the 126 registry relations denotes a distinct directed subset

$$
E_r\subseteq X_{D_r}\times X_{R_r}\times Context\times Evidence.
$$

D_r and R_r are unions of source and target roles stated in its registry row. A fact needs endpoint roles, the declared direction, its own relation id, context and evidence. Neither exchanging endpoints nor choosing an identically typed relation preserves a fact. Domain and range are checked on declared roles. Inferring an instance's real type from its label is forbidden. Role declarations and relations require their own supporting observations. A type link in the development graph is evidence of an authored connection only. An absent type link is an open question. Inheritance closes over declared parents with unresolved upper categories kept external. No causal closure over paths is assumed.

For a fact set W let M_r[i,j] = 1 iff a witnessed, admitted fact of type r connects i to j. Relational composition follows Boolean matrix product, (M_r M_s)[i,k] = OR_j (M_r[i,j] AND M_s[j,k]). Every path keeps the ordered relation sequence. It never silently becomes a direct causal claim. Shared variables at endpoints, in resource pools, at handoffs, and across times have one identity throughout the product.

## 2. Compile norms and predicates

The companion formulas give all 60 axiom circuits and 18 predicate circuits. A term denotes a profile assertion with a traceable origin. Conditions guard obligations. The modal force of SHOULD remains advisory. MAY permits a construction without requiring it. An unknown applicable SHALL cannot certify a claim. A branch whose trigger is established false is vacuously satisfied. A conservative operational policy may impose additional checks but must label them separately.

Use two evidence bits (positive, negative). The four states are (1,0), (0,1), (0,0) and (1,1), respectively true, false, unknown and conflict. Define

$$
\neg(p,n)=(n,p),\quad
(p,n)\land(q,m)=(pq,n+m-nm),\quad
(p,n)\lor(q,m)=(p+q-pq,nm).
$$

Discharge requires (1,0). Retain the conflicts and missing leaves even if a disjunction succeeds on other evidence. Define K(x) as the ordinary Boolean test x=(1,0). In particular apparent recovery is Normalized AND NOT K(Recovered). Replacing NOT K with ordinary negation would lose the unknown case. P016 similarly tests what is established. An exception is effective only when positively established. No clinical or deployment permission follows from this proof.

**Derivation.** A conjunction has positive support only with support for both inputs. One negative witness refutes it. Boolean intersection is multiplication and union is a+b−ab. Exchanging the two roles gives disjunction. Negation exchanges the support sets. Substitution from the leaves upwards thus gives an executable formula by induction on the expression tree. Any ground assertion reused across circuits denotes the same fact. This evidence semantics is conservative under missing inputs. For exact reasoning about correlated alternatives use the worlds below, since evaluating unknown leaves independently can lose correlations.

## 3. Join the continuum before eliminating information

The common state is S=(G,z,K,L,R,B,E,C,A) from the architecture. Use a single time-indexed relation Φ for each admissible trajectory. For each step conjoin the applicable class and edge judgements, norms, evidence, transition and goal obligations across every affected function. A business rule, an observation and a physical effect are distinct constraints. A prescription, delivery, target engagement, benefit, recovery and independent learning can all disagree. Preserve each result.

For shared variable h, eliminating it independently is unsound. With f=h and g=NOT h, (∃h f) AND (∃h g) is true whereas ∃h (f AND g) is false. Therefore collect all factors mentioning h before eliminating it. This applies equally to shared worker capacity, an exposure between two times, a data source shared by reviewers, or a revision of the learner.

For retained variables z, hidden coordinates h and proposed output u, use

$$
Possible(z,u) = \exists h\ [W(z,h)\land\Phi(z,h,u)],
$$
$$
Guaranteed(z,u) = (\exists h\ W(z,h))\land
\neg\exists h\ [W(z,h)\land\neg\Phi(z,h,u)] .
$$

W is the declared set of compatible source worlds. Its presence in the first conjunct prevents certification on an empty set. Eliminate any finite variable by disjunction of all its substitutions. By distribution, factors independent of that variable commute with this elimination. Iterating proves the formulas for arbitrarily many finite coordinates. In particular ∀h ∃u Φ cannot be used to select an executable action when h is inaccessible.

### Shared reserve as an exact elimination

For each divisible resource lot j make a source arc of capacity c_j. For each function i make a sink arc of capacity d_i, its demand including the required floor. Connect j to i only when boundary, dependency, accessibility, release time and deadline permit. Treat replenishment as a new dated lot. A unit may be assigned once over the horizon. Flow conservation is exactly the conjunction of 0≤f_ji, Σ_i f_ji≤c_j, Σ_j f_ji=d_i and f_ji=0 on forbidden paths. A saturating flow witnesses P005 for this declared profile.

Every augmentation increases integer delivered units. When no residual path remains, summing conservation over the reachable side proves the cut capacity equals total delivery. The cut is a certificate of infeasibility if delivery is below demand. A profile needing other transport losses, non-divisible bundles, concurrent replenishment or unverified routes must provide its own model. No global scalar reserve score is inferred.

## 4. Derive the least costly sufficient observation interface

Let W be finite and nonempty. For world w compute A_w, the set of actions satisfying every active requirement in the same world. Operators may supply base observations and a finite collection of accessible candidate measurements j with nonnegative costs c_j. Give inaccessible measurements no place in the search. A measurement must be available before the action. Include every outcome a noisy measurement can return as separate compatible alternatives.

For subset J, partition W by equality of the retained observations. In each cell U the executable choices are

$$
D(U)=\bigcap_{w\in U} A_w.
$$

A sufficient interface has no empty D(U). Necessity follows from the fact that a deterministic procedure must give identical outputs for identical inputs. Sufficiency follows by selecting any member of each intersection. Pairwise tests alone fail for {x,y}, {y,z}, {x,z}.

The exact abstraction is a minimum of (Σ c_j, |J|, ordered names) over sufficient subsets. At a failing cell U every completion must add a measurement that varies on U. Branch on each such measurement, merging repeated subsets and pruning only dominated costs. If all measurements together fail, the remaining indistinguishable cell supplies a counterexample. A world with A_w empty requires a different action or structure. No observation can repair it. Exhausting a search allowance yields an unresolved result. This constructs the interface without supplying a correct decision to the constructor.

## 5. Derive the executable realization

Encode each permitted output by a fixed-width binary tuple. For the relation D built above let F_0 denote membership of an output in D(U). To derive bit i, substitute earlier choices and test

$$
b_i(U)=\neg\bigvee_{v\in\{0,1\}^{m-i}}
F_0(U,b_1,\ldots,b_{i-1},0,v).
$$

Avoid codes outside the declared output set. The invariant is that a completion exists after every selected bit. If a zero completion exists the rule keeps one. Otherwise feasibility guarantees a one completion. At the last bit the code must be admissible. Ordering codes by declared decision priority implements that priority. Equivalently take the least permitted index of a nonempty intersection.

Compile these decisions to a graph of tests over the derived measurement coordinates. Paths for undeclared inputs must withhold. Proof by induction on the remaining coordinates shows evaluation reaches exactly the intersection for the observed cell. The code has no world id, expected-output field or access to hidden alternatives. A separate replay must project every world through the observation interface and check the emitted decision against its original joint contract.

For sequential use include the remaining deadline and pending obligations in the world. The final acceptable set equals fulfilled goals with protected constraints satisfied. Working backwards one step, admit an action only if it is permitted in every world in the cell and every reachable next observation has an acceptable continuation. Induction on remaining time gives a finite-horizon policy. A one-step baseline is not evidence for unbounded future development.

## 6. Effect and limits

A required distinction has a witness when two globally possible cases differ in a consequence, allowed action, evidence demand, resource commitment, delayed obligation or identity that the contract protects. A counterexample to realization is any projected program execution outside the source relation. For a constraint redundant in a particular case use a separate distinguishing case or identify its redundancy. Unsupported bindings cannot be counted as demonstrated causal effects.

Suppose both reasoning and verification succeed visibly. Their hidden needs are (1,0) or (0,1), a single reserve unit can reach either, and success requires both protected functions. The two worlds have disjoint feasible commitments. Recording only the common total of one fails. A measurement revealing the location of need separates them. In a third world (1,1) no allocation exists. If capacity rose to two the third world would instead be feasible. These are deductions from conservation and distinguishability. They are development examples, never branches in the compiler.

The proof authorizes a finite, offline translator with explicit unresolved outputs. It cannot authorize self-modification of the release, invent biological laws, treat class names as measurements, or establish open-ended intelligence. An exhaustive digital grounding of all mechanisms requires evidence beyond records and a case-independent compiler.

## Pre-integration acceptance

* Bind the exact four RC-3.0 tables. Account for every class record, every field in its 25 sections, every directed graph edge and every parent. Abort on mismatched identifiers, ambiguous direction, missing sections or source drift.
* Publish a readable per-id derivation with the source mathematical and computational clauses, typed obligations, missing evidence and falsifier. Keep the 28 modules in one index and one shared evaluation.
* Check both acceptance and a counterexample for every class contract, every relationship signature, each axiom and each predicate. Distinguish witnessed metadata from external evidence and target execution.
* Compare synthesis with independent exhaustive subset search on small cases and reserve with independent enumeration. Reject inconsistent evidence, unknown inputs, hidden state leaks and unverifiable authorizations. Record the cost and counterexample when useful.
* Keep all earlier engineering baselines available. Report separate numbers for coverage, active checks, causal validation and autonomous improvement. Success at the first two cannot satisfy the latter two.
