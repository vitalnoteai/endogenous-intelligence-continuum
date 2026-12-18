# Exhaustive finite construction with exact coupled dynamics

The engineering change batches independent candidates and four development
streams through the existing48-step nonlinear plant. It evaluates every154
permitted six-gene configuration under the unchanged capital limit8. The prior
32- and64-query search methods and a complete scalar enumeration are retained
as comparators. Every candidate rollout is counted; proposal budgets differ.

The four-node flow network uses its existing exact cut expression. The
two-state nonnegative feedback matrix uses its analytic eigenvalue. The chain
reachability calculation uses the same necessary repair-step bound as the
original engine. These substitutions do not enlarge the claim of the original
model or change its equations, objectives, thresholds or physical parameters.

Before final evaluation, compare every configuration and all four development
streams against the original LP/eigenvalue/BFS/scalar-rollout implementation for
eight development profiles, using seeds881011–881012 and all four profile
families. All discrete results and selected configurations must match. Numeric
aggregate and terminal-state errors must be at most1e-9.

Freeze source after parity, then evaluate32 fresh seed clusters882001–882032,
four families each. Selection uses streams101–104. Write the selected
configuration to disk before generating test stream202. Rotate arm execution
order. Report CPU, wall time and physical trajectory counts separately.

Selection retains the original lexicographic rank: safety, scenario feasibility
failures, worst constraint violation, total violation, utility, capital and
stable gene order. Complete enumeration certifies the minimum of this rank
within the finite grammar and declared development scenarios. It does not
certify generalization to unseen forcing or global optimality outside that
grammar. Final evaluation uses the original scalar engine for every arm.

Report paired held-out utility and functional results with95% seed-cluster
bootstrap intervals, averaging the four families within each seed. Report
all losses and ties. The existing meaningful utility threshold0.02 is retained
for any claimed performance advantage; a higher training rank alone is not
treated as improved held-out capability.

Stress each already selected design using test arrivals at1.0,1.25,1.5 and2.0
times the original rate with the same shock stream and fixed assets. These are
finite model load sweeps, not an industrial deployment or a measured commercial
product comparison. No public commercial-agent benchmark score is compared
numerically with this model's utility.
