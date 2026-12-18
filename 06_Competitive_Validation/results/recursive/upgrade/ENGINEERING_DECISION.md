# Engineering decision after fresh evaluation

The reusable proposal engine is implemented and executable. Its fresh performance does not support replacing the existing generator unconditionally.

On the original simulator from the reference design, the new integration improved mean utility over the existing generator by 0.9176 points, with a descriptive 95% interval of 0.6419 to 1.2966. All four new development lineages favored it.

From the retained starting design, the same integration reduced mean utility by 0.3882 points, with an interval of −0.5479 to −0.2407. All four new lineages favored the existing generator. Under the alternative detection model, the retained-start difference was also negative: −0.4842, interval −0.6117 to −0.3055.

The new integration and the unchanged SciPy DE control produced exactly the same outcomes in the fresh block. No capital repair was needed, so their executable search trajectories were identical. The portable state API and feasibility repair are implemented engineering capabilities; this experiment does not establish an additional performance gain from those features.

These results differ from the first experiment, where DE performed better than the original generator from the retained start. That reversal is recorded rather than averaged away. It makes the dependency on search initialization and environmental evaluation explicit.

**Decision:** preserve both generators as selectable, versioned components. Retain the original generator as the existing implementation. Treat the new engine as a tested optional component, with its favorable reference-start result and unfavorable retained-start result both attached. Do not make a claim that it universally supersedes the original generator or exceeds commercial agricultural systems.

The next meaningful algorithmic experiment would evaluate a budget-sharing or context-conditioned portfolio using a further disjoint task block and a predeclared selection rule. That work is not represented as completed here.
