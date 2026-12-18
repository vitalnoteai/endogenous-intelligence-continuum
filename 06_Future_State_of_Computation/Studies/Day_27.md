[Series index](../README.md) / The Emergence of Superior Intelligence / 27 of 30

# Can Computation Invent Better Computation?

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

I tested a method library on twelve shuffled sequences of changing operations. It reused 227 plans in 324 requests and reduced search attempts by 70.18%. Verification and extraction made the initial implementation slower overall. I added a separate route for exact repeats. On a new workload with changed prices that route preserved execution cost and reduced measured time from 336.17 to 187.99 milliseconds. Removing prices from a pooled cache key yielded 84 unnecessarily costly plans and 860 units of avoidable cost.

## Additional test

I replayed the 1,080 memoization requests from the repeat study through two persistent caches spanning the full sequence. In one cache I removed action prices from the identity of the problem. In the other I retained every price. Each recovered plan was executed again and compared with the current minimum charge computed from the available paths.

Ignoring prices produced 1,062 hits, including 84 plans that cost more than the current optimum. They consumed 860 avoidable units. Including prices produced 821 hits and no excess cost. The original ten separate caches registered 810 hits. Pooling explains the eleven additional matches. A reusable procedure has two contracts here. It must still deliver the requested result, and the reason it was chosen must still hold.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

The original reuse procedure saved 3,992 search attempts and spent 35 additional milliseconds overall. That result changed how I would organize a method library. A request identical to an earlier one should take a short route to a checked answer. A changed request has to earn the cost of retrieving, adapting and verifying a procedure.

The machine can preserve three distinct assets. It can retain a solution for an identical request, a certified procedure for a changed one and a search process for an unfamiliar one. The measured advantage depends on recognizing which asset is worth consulting before the cost of recognition exceeds its value.

## Comparison scope

The initial reuse method was slower despite fewer search attempts. The faster exact-repeat route is a narrower demonstrated advantage.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) can represent a method as a sequence with parent operations, net effects, peak inventory requirements and a cost. The peak matters. An operation that returns a borrowed resource can still require possession of that resource halfway through execution. A summary containing only the final balance loses that fact. [4, 5]

Universal Bioclinical Systems Reasoning Language (UBSRL) checks the current goal against the recorded conditions. In my experiment the engine extracted a repeated sequence, calculated its requirements and checked its cost against a lower bound. When a change invalidated the cost argument, the engine searched again. When the cheaper operation later became unavailable, an older method could qualify again. [5]

## Table 1. Initial comparison across twelve orders of 27 requests. Execution cost prices the chosen operations. Milliseconds include the work needed to produce and verify them. [6]

| Policy | Requests | Reused | Attempts | Plan cost | Total ms |
| --- | --- | --- | --- | --- | --- |
| fresh | 324 | 0 | 5688 | 1512 | 114.6 |
| transfer | 324 | 227 | 1696 | 1512 | 149.6 |

## Table 2. Seven sequential goals under changing conditions. Search attempts measure new exploration. The action cost measures execution of the chosen plans. [5, 7]

| Policy | Action cost | New search attempts |
| --- | --- | --- |
| First method retained | 134 | Unreported |
| Fresh search | 96 | 230 |
| Adaptive reuse | 96 | 32 |

## Table 3. Net differences in agricultural utility after applying a hypothetical extra cost. The final column uses strict positivity of both displayed means.

| Cost in points | Original net | Alternative net | Both positive? |
| --- | --- | --- | --- |
| 0 | 0.6835 | 0.1222 | Yes |
| 0.05 | 0.6335 | 0.0722 | Yes |
| 0.1 | 0.5835 | 0.0222 | Yes |
| 0.1222 | 0.5613 | 0.0 | No |
| 0.15 | 0.5335 | -0.0278 | No |
| 0.3 | 0.3835 | -0.1778 | No |
| 0.7 | -0.0165 | -0.5778 | No |

## Sources

[1] Ellis et al. (2023). DreamCoder: growing generalizable, interpretable knowledge with wake-sleep Bayesian program learning. PMID 37271169. https://pubmed.ncbi.nlm.nih.gov/37271169/

[2] Romera-Paredes et al. (2024). Mathematical discoveries from program search with large language models. PMID 38096900. https://pubmed.ncbi.nlm.nih.gov/38096900/

[3] Real et al. (2019). Regularized Evolution for Image Classifier Architecture Search. https://research.google/pubs/regularized-evolution-for-image-classifier-architecture-search/

[4] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[5] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[6] The Future State of Computation (2026). Experimental Edition, study 27. Methods, paired observations and analysis in Experiments, records/27* and outputs/27.csv.

[7] The Future State of Computation (2026). Architecture comparison 27. Data and calculations in Series_Data/Research, bench.py and Comparisons/27.csv.

[8] C. B. Burgamy. The Recursive Intelligence Agent, experimental research manuscript.

[9] Lipton & Steinhardt (2018). Troubling Trends in Machine Learning Scholarship. https://arxiv.org/abs/1807.03341

[10] Saltelli et al. (2020). Five ways to ensure that models serve society. https://www.nature.com/articles/d41586-020-01812-9

[11] The Future State of Computation (2026). Reproducibility supplement, Study 27. Analysis code in studies.py, Tables/27.csv.

[12] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[13] Henderson et al. (2020). Towards the Systematic Reporting of the Energy and Carbon Footprints of Machine Learning. https://www.jmlr.org/papers/volume21/20-312/20-312.pdf#page=1

Companion experiment on identifying and compiling a missing balance law
https://github.com/vitalnoteai/endogenous-intelligence-continuum/tree/main/06_Future_State_of_Computation/Discovery

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
